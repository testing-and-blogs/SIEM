from __future__ import annotations

import json
import os
import re
from typing import Any

import httpx

from app.core.config import get_settings


_LABEL_KEY_PATTERN = re.compile(r"^[a-zA-Z_][a-zA-Z0-9_]*$")


def _safe_component_name(value: str) -> str:
    normalized = re.sub(r"[^a-zA-Z0-9_]", "_", value.strip().lower())
    normalized = re.sub(r"_+", "_", normalized).strip("_")
    return normalized or "source"


class ObservabilityProvisioner:
    """
    Sprint 7 starter provisioner.

    Generates deterministic Alloy and Prometheus configuration plans based on
    active log source and metric target records. In a later step this worker
    will write generated config files and trigger safe reload workflows.
    """

    def _base_labels(self, *, application_slug: str, environment_name: str) -> dict[str, str]:
        return {
            "application": application_slug,
            "environment": environment_name,
        }

    def _merge_labels(self, *, base: dict[str, str], extra: dict[str, Any] | None) -> dict[str, str]:
        merged = dict(base)
        for raw_key, raw_value in (extra or {}).items():
            key = str(raw_key).strip()
            if not key or not _LABEL_KEY_PATTERN.match(key):
                continue
            merged[key] = str(raw_value)
        return merged

    def _build_alloy_entries(
        self,
        *,
        log_sources: list[dict[str, Any]],
        application_slug: str,
        environment_name: str,
    ) -> list[dict[str, Any]]:
        base_labels = self._base_labels(application_slug=application_slug, environment_name=environment_name)
        entries: list[dict[str, Any]] = []

        sorted_sources = sorted(
            log_sources,
            key=lambda item: (
                str(item.get("source_type", "")),
                str(item.get("path_or_selector", "")),
                str(item.get("id", "")),
            ),
        )
        for index, source in enumerate(sorted_sources, start=1):
            path_or_selector = str(source.get("path_or_selector", "")).strip()
            if not path_or_selector:
                continue
            source_type = str(source.get("source_type", "")).strip() or "unknown"
            component_name = _safe_component_name(f"{source_type}_{index}")
            labels = self._merge_labels(
                base=base_labels,
                extra=source.get("labels"),
            )
            labels.setdefault("source", source_type)
            entries.append(
                {
                    "component_name": component_name,
                    "source_type": source_type,
                    "path_or_selector": path_or_selector,
                    "labels": labels,
                }
            )

        return entries

    def _build_prometheus_targets(
        self,
        *,
        metric_targets: list[dict[str, Any]],
        application_slug: str,
        environment_name: str,
    ) -> list[dict[str, Any]]:
        base_labels = self._base_labels(application_slug=application_slug, environment_name=environment_name)
        entries: list[dict[str, Any]] = []

        sorted_targets = sorted(
            metric_targets,
            key=lambda item: (
                str(item.get("job_name", "")),
                str(item.get("target", "")),
                str(item.get("id", "")),
            ),
        )
        for target in sorted_targets:
            endpoint = str(target.get("target", "")).strip()
            if not endpoint:
                continue
            job_name = str(target.get("job_name", "")).strip() or "app-metrics"
            labels = self._merge_labels(base=base_labels, extra=target.get("labels"))
            labels.setdefault("job", job_name)
            entries.append({"targets": [endpoint], "labels": labels})

        return entries

    def _render_alloy_preview(self, *, entries: list[dict[str, Any]]) -> str:
        lines = ["// generated preview: sprint 7 starter"]
        for entry in entries:
            lines.extend(
                [
                    "",
                    f'local.file_match "{entry["component_name"]}" {{',
                    "  path_targets = [",
                    "    {",
                    f'      __path__ = "{entry["path_or_selector"]}",',
                ]
            )
            for label_key in sorted(entry["labels"].keys()):
                label_value = entry["labels"][label_key].replace('"', '\\"')
                lines.append(f'      {label_key} = "{label_value}",')
            lines.extend(
                [
                    "    },",
                    "  ]",
                    "}",
                    "",
                    f'loki.source.file "{entry["component_name"]}" {{',
                    f'  targets    = local.file_match.{entry["component_name"]}.targets',
                    "  forward_to = [loki.write.default.receiver]",
                    "}",
                ]
            )
        return "\n".join(lines).strip() + "\n"

    def _validate(self, *, alloy_entries: list[dict[str, Any]], prometheus_targets: list[dict[str, Any]]) -> dict[str, Any]:
        errors: list[str] = []
        warnings: list[str] = []

        if not alloy_entries:
            warnings.append("No enabled log sources found; Alloy plan is empty.")
        if not prometheus_targets:
            warnings.append("No enabled metric targets found; Prometheus file_sd plan is empty.")

        for item in prometheus_targets:
            endpoint = item.get("targets", [""])[0]
            if ":" not in str(endpoint):
                errors.append(f"Prometheus target '{endpoint}' must include host:port.")

        return {
            "ok": not errors,
            "errors": errors,
            "warnings": warnings,
        }

    def run(self, payload: dict[str, Any]) -> dict[str, Any]:
        settings = get_settings()
        application_slug = str(payload.get("application_slug", "")).strip()
        environment_name = str(payload.get("environment_name", "")).strip()
        dry_run = bool(payload.get("dry_run", True))
        log_sources = list(payload.get("log_sources", []))
        metric_targets = list(payload.get("metric_targets", []))
        runtime_settings = dict(payload.get("runtime_settings", {}))

        if not application_slug or not environment_name:
            raise ValueError("application_slug and environment_name are required for observability provisioning")

        alloy_entries = self._build_alloy_entries(
            log_sources=log_sources,
            application_slug=application_slug,
            environment_name=environment_name,
        )
        prometheus_targets = self._build_prometheus_targets(
            metric_targets=metric_targets,
            application_slug=application_slug,
            environment_name=environment_name,
        )
        validation = self._validate(
            alloy_entries=alloy_entries,
            prometheus_targets=prometheus_targets,
        )

        generated_targets_file = f"{application_slug}-{environment_name}.targets.json"
        alloy_config_filename = f"{application_slug}-{environment_name}.alloy"

        plan = {
            "loki_labels": ["application", "environment", "service", "source", "host"],
            "alloy": {
                "filename": alloy_config_filename,
                "entries": alloy_entries,
                "preview": self._render_alloy_preview(entries=alloy_entries),
            },
            "prometheus": {
                "file_sd_filename": generated_targets_file,
                "targets": prometheus_targets,
                "preview": json.dumps(prometheus_targets, indent=2),
            },
            "runtime_settings": {
                "loki_retention": runtime_settings.get("loki_retention"),
                "prometheus_retention": runtime_settings.get("prometheus_retention"),
            },
        }

        if dry_run:
            return {
                "mode": "dry_run",
                "plan": plan,
                "validation": validation,
                "message": "Observability plan generated only",
            }

        if not validation["ok"]:
            return {
                "mode": "apply",
                "plan": plan,
                "validation": validation,
                "status": "failed",
                "message": "Observability validation failed; skipping apply",
            }

        try:
            # 1. Write Prometheus file_sd
            prom_path = os.path.join(settings.prometheus_file_sd_path, generated_targets_file)
            os.makedirs(os.path.dirname(prom_path), exist_ok=True)
            with open(prom_path, "w") as f:
                json.dump(prometheus_targets, f, indent=2)

            # 2. Write Alloy config
            alloy_path = os.path.join(settings.alloy_config_path, alloy_config_filename)
            os.makedirs(os.path.dirname(alloy_path), exist_ok=True)
            with open(alloy_path, "w") as f:
                f.write(plan["alloy"]["preview"])

            # 3. Reload services
            # Alloy reload (assuming default /-/reload)
            try:
                # We don't have a direct alloy_url in settings yet, let's assume it's reachable as 'alloy'
                httpx.post("http://alloy:12345/-/reload")
            except Exception as e:
                validation["warnings"].append(f"Alloy reload failed: {str(e)}")

            # Prometheus reload
            try:
                httpx.post(f"{settings.prometheus_url}/-/reload")
            except Exception as e:
                validation["warnings"].append(f"Prometheus reload failed: {str(e)}")

            return {
                "mode": "apply",
                "plan": plan,
                "validation": validation,
                "message": "Observability provisioning successfully applied",
            }
        except Exception as exc:
            return {
                "mode": "apply",
                "plan": plan,
                "validation": validation,
                "status": "failed",
                "error": str(exc),
                "message": f"Observability provisioning failed: {str(exc)}",
            }
