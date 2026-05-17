from __future__ import annotations

import hashlib
import json
import uuid
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.application import Application
from app.models.environment import Environment
from app.models.log_source import LogSource
from app.models.metric_target import MetricTarget
from app.models.provisioning_task import ProvisioningTask
from app.models.role_binding import RoleBinding
from app.models.runtime_setting import RuntimeSetting
from app.services.backup_restore_provisioner import BackupRestoreProvisioner
from app.services.grafana_provisioner import GrafanaProvisioner
from app.services.hardening_provisioner import ProductionHardeningProvisioner
from app.services.observability_provisioner import ObservabilityProvisioner
from app.services.release_candidate_provisioner import ReleaseCandidateProvisioner
from app.services.wazuh_provisioner import WazuhProvisioner

_ACTIVE_STATUSES = {"pending", "running", "succeeded"}
_OBSERVABILITY_RUNTIME_KEYS = {"loki_retention", "prometheus_retention"}
_WAZUH_RUNTIME_KEYS = {"wazuh_index_retention"}
_BACKUP_RUNTIME_KEYS = {"backup_retention", "backup_schedule", "backup_encryption_mode"}
_HARDENING_RUNTIME_KEYS = {"access_mode", "tls_mode", "resource_profile", "readiness_profile"}
_RELEASE_RUNTIME_KEYS = {"release_candidate_tag", "release_gate_profile"}


def _canonical_json(payload: dict[str, Any]) -> str:
    return json.dumps(payload, sort_keys=True, separators=(",", ":"), default=str)


def compute_idempotency_key(
    *,
    task_type: str,
    target_system: str,
    payload: dict[str, Any],
) -> str:
    canonical = f"{task_type}|{target_system}|{_canonical_json(payload)}"
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def enqueue_task(
    db: Session,
    *,
    task_type: str,
    target_system: str,
    payload: dict[str, Any],
    force: bool = False,
) -> tuple[ProvisioningTask, bool]:
    request_payload = dict(payload)
    if force:
        request_payload["force_nonce"] = str(uuid.uuid4())

    idempotency_key = compute_idempotency_key(
        task_type=task_type,
        target_system=target_system,
        payload=request_payload,
    )

    existing = db.execute(
        select(ProvisioningTask).where(
            ProvisioningTask.idempotency_key == idempotency_key,
            ProvisioningTask.status.in_(list(_ACTIVE_STATUSES)),
        )
    ).scalar_one_or_none()
    if existing is not None:
        return existing, False

    task = ProvisioningTask(
        task_type=task_type,
        target_system=target_system,
        idempotency_key=idempotency_key,
        status="pending",
        payload=request_payload,
        attempt_count=0,
    )
    db.add(task)
    db.flush()
    return task, True


def execute_task(db: Session, task: ProvisioningTask) -> ProvisioningTask:
    task.status = "running"
    task.attempt_count += 1
    db.flush()

    try:
        if task.target_system == "grafana":
            result = GrafanaProvisioner().run(task.payload or {})
        elif task.target_system == "observability":
            result = ObservabilityProvisioner().run(task.payload or {})
        elif task.target_system == "wazuh":
            result = WazuhProvisioner().run(task.payload or {})
        elif task.target_system == "backup":
            result = BackupRestoreProvisioner().run(task.payload or {})
        elif task.target_system == "hardening":
            result = ProductionHardeningProvisioner().run(task.payload or {})
        elif task.target_system == "release":
            result = ReleaseCandidateProvisioner().run(task.payload or {})
        else:
            raise ValueError(f"Unsupported target_system={task.target_system}")

        current_payload = dict(task.payload or {})
        current_payload["result"] = result
        task.payload = current_payload
        task.status = "succeeded"
        task.last_error = None
    except Exception as exc:
        task.status = "failed"
        task.last_error = str(exc)
    db.flush()
    return task


def _runtime_settings_map(db: Session) -> dict[str, Any]:
    items = (
        db.execute(
            select(RuntimeSetting).where(
                RuntimeSetting.key.in_(
                    list(
                        _OBSERVABILITY_RUNTIME_KEYS
                        | _WAZUH_RUNTIME_KEYS
                        | _BACKUP_RUNTIME_KEYS
                        | _HARDENING_RUNTIME_KEYS
                        | _RELEASE_RUNTIME_KEYS
                    )
                )
            )
        )
        .scalars()
        .all()
    )
    return {item.key: item.value for item in items}


def _build_observability_payload(
    db: Session,
    *,
    application: Application,
    environment: Environment,
    dry_run: bool,
) -> dict[str, Any]:
    log_sources = (
        db.execute(
            select(LogSource)
            .where(
                LogSource.application_id == application.id,
                LogSource.environment_id == environment.id,
                LogSource.enabled.is_(True),
            )
            .order_by(LogSource.source_type.asc(), LogSource.path_or_selector.asc(), LogSource.created_at.asc())
        )
        .scalars()
        .all()
    )
    metric_targets = (
        db.execute(
            select(MetricTarget)
            .where(
                MetricTarget.application_id == application.id,
                MetricTarget.environment_id == environment.id,
                MetricTarget.enabled.is_(True),
            )
            .order_by(MetricTarget.job_name.asc(), MetricTarget.target.asc(), MetricTarget.created_at.asc())
        )
        .scalars()
        .all()
    )
    return {
        "application_id": str(application.id),
        "environment_id": str(environment.id),
        "application_slug": application.slug,
        "environment_name": environment.name,
        "dry_run": dry_run,
        "log_sources": [
            {
                "id": str(source.id),
                "source_type": source.source_type,
                "path_or_selector": source.path_or_selector,
                "labels": source.labels,
                "enabled": source.enabled,
            }
            for source in log_sources
        ],
        "metric_targets": [
            {
                "id": str(target.id),
                "job_name": target.job_name,
                "target": target.target,
                "labels": target.labels,
                "enabled": target.enabled,
            }
            for target in metric_targets
        ],
        "runtime_settings": _runtime_settings_map(db),
    }


def enqueue_grafana_sync_for_environment(
    db: Session,
    *,
    application_id: uuid.UUID,
    environment_id: uuid.UUID,
    dry_run: bool = True,
    force: bool = False,
) -> tuple[ProvisioningTask, bool]:
    application = db.get(Application, application_id)
    environment = db.get(Environment, environment_id)
    if application is None or environment is None:
        raise ValueError("application/environment must exist to enqueue grafana sync")

    payload = {
        "application_id": str(application_id),
        "environment_id": str(environment_id),
        "application_slug": application.slug,
        "environment_name": environment.name,
        "dry_run": dry_run,
    }
    return enqueue_task(
        db,
        task_type="grafana_sync",
        target_system="grafana",
        payload=payload,
        force=force,
    )


def enqueue_observability_sync_for_environment(
    db: Session,
    *,
    application_id: uuid.UUID,
    environment_id: uuid.UUID,
    dry_run: bool = True,
    force: bool = False,
) -> tuple[ProvisioningTask, bool]:
    application = db.get(Application, application_id)
    environment = db.get(Environment, environment_id)
    if application is None or environment is None:
        raise ValueError("application/environment must exist to enqueue observability sync")

    payload = _build_observability_payload(
        db,
        application=application,
        environment=environment,
        dry_run=dry_run,
    )
    return enqueue_task(
        db,
        task_type="observability_sync",
        target_system="observability",
        payload=payload,
        force=force,
    )


def _build_wazuh_payload(
    db: Session,
    *,
    application: Application,
    environment: Environment,
    dry_run: bool,
) -> dict[str, Any]:
    role_bindings = (
        db.execute(
            select(RoleBinding)
            .where(
                RoleBinding.application_id == application.id,
                RoleBinding.environment_id == environment.id,
            )
            .order_by(RoleBinding.role.asc(), RoleBinding.principal_ref.asc(), RoleBinding.created_at.asc())
        )
        .scalars()
        .all()
    )
    return {
        "application_id": str(application.id),
        "environment_id": str(environment.id),
        "application_slug": application.slug,
        "environment_name": environment.name,
        "dry_run": dry_run,
        "role_bindings": [
            {
                "id": str(binding.id),
                "principal_type": binding.principal_type,
                "principal_ref": binding.principal_ref,
                "role": binding.role,
            }
            for binding in role_bindings
        ],
        "runtime_settings": _runtime_settings_map(db),
    }


def enqueue_wazuh_sync_for_environment(
    db: Session,
    *,
    application_id: uuid.UUID,
    environment_id: uuid.UUID,
    dry_run: bool = True,
    force: bool = False,
) -> tuple[ProvisioningTask, bool]:
    application = db.get(Application, application_id)
    environment = db.get(Environment, environment_id)
    if application is None or environment is None:
        raise ValueError("application/environment must exist to enqueue wazuh sync")

    payload = _build_wazuh_payload(
        db,
        application=application,
        environment=environment,
        dry_run=dry_run,
    )
    return enqueue_task(
        db,
        task_type="wazuh_sync",
        target_system="wazuh",
        payload=payload,
        force=force,
    )


def enqueue_backup_sync_for_environment(
    db: Session,
    *,
    application_id: uuid.UUID,
    environment_id: uuid.UUID,
    dry_run: bool = True,
    force: bool = False,
) -> tuple[ProvisioningTask, bool]:
    application = db.get(Application, application_id)
    environment = db.get(Environment, environment_id)
    if application is None or environment is None:
        raise ValueError("application/environment must exist to enqueue backup sync")

    payload = {
        "application_id": str(application.id),
        "environment_id": str(environment.id),
        "application_slug": application.slug,
        "environment_name": environment.name,
        "dry_run": dry_run,
        "runtime_settings": _runtime_settings_map(db),
    }
    return enqueue_task(
        db,
        task_type="backup_sync",
        target_system="backup",
        payload=payload,
        force=force,
    )


def enqueue_hardening_sync_for_environment(
    db: Session,
    *,
    application_id: uuid.UUID,
    environment_id: uuid.UUID,
    dry_run: bool = True,
    force: bool = False,
) -> tuple[ProvisioningTask, bool]:
    application = db.get(Application, application_id)
    environment = db.get(Environment, environment_id)
    if application is None or environment is None:
        raise ValueError("application/environment must exist to enqueue hardening sync")

    payload = {
        "application_id": str(application.id),
        "environment_id": str(environment.id),
        "application_slug": application.slug,
        "environment_name": environment.name,
        "dry_run": dry_run,
        "runtime_settings": _runtime_settings_map(db),
    }
    return enqueue_task(
        db,
        task_type="hardening_sync",
        target_system="hardening",
        payload=payload,
        force=force,
    )


def _build_release_candidate_payload(
    db: Session,
    *,
    application: Application,
    environment: Environment,
    dry_run: bool,
) -> dict[str, Any]:
    role_bindings_count = (
        db.scalar(
            select(func.count())
            .select_from(RoleBinding)
            .where(
                RoleBinding.application_id == application.id,
                RoleBinding.environment_id == environment.id,
            )
        )
        or 0
    )
    log_sources_count = (
        db.scalar(
            select(func.count())
            .select_from(LogSource)
            .where(
                LogSource.application_id == application.id,
                LogSource.environment_id == environment.id,
            )
        )
        or 0
    )
    metric_targets_count = (
        db.scalar(
            select(func.count())
            .select_from(MetricTarget)
            .where(
                MetricTarget.application_id == application.id,
                MetricTarget.environment_id == environment.id,
            )
        )
        or 0
    )
    target_systems = ["grafana", "observability", "wazuh", "backup", "hardening", "release"]
    candidate_tasks = (
        db.execute(
            select(ProvisioningTask)
            .where(ProvisioningTask.target_system.in_(target_systems))
            .order_by(ProvisioningTask.updated_at.desc(), ProvisioningTask.created_at.desc())
            .limit(500)
        )
        .scalars()
        .all()
    )
    status_snapshot: dict[str, dict[str, Any]] = {}
    for target in target_systems:
        matched_tasks: list[ProvisioningTask] = []
        for task in candidate_tasks:
            if task.target_system != target:
                continue
            task_payload = task.payload or {}
            if (
                str(task_payload.get("application_id")) == str(application.id)
                and str(task_payload.get("environment_id")) == str(environment.id)
            ):
                matched_tasks.append(task)
        if not matched_tasks:
            status_snapshot[target] = {
                "status": "missing",
                "task_id": None,
                "updated_at": None,
                "last_error": None,
                "succeeded_count": 0,
                "failed_count": 0,
                "pending_count": 0,
                "running_count": 0,
            }
            continue
        succeeded_count = sum(1 for task in matched_tasks if task.status == "succeeded")
        failed_count = sum(1 for task in matched_tasks if task.status == "failed")
        pending_count = sum(1 for task in matched_tasks if task.status == "pending")
        running_count = sum(1 for task in matched_tasks if task.status == "running")
        newest_task = matched_tasks[0]
        if failed_count > 0 and succeeded_count == 0:
            status = "failed"
        elif succeeded_count > 0 and failed_count > 0:
            status = "degraded"
        elif succeeded_count > 0 and (pending_count > 0 or running_count > 0):
            status = "succeeded_with_pending"
        elif succeeded_count > 0:
            status = "succeeded"
        elif running_count > 0:
            status = "running"
        else:
            status = "pending"

        status_snapshot[target] = {
            "status": status,
            "task_id": str(newest_task.id),
            "updated_at": newest_task.updated_at.isoformat() if newest_task.updated_at else None,
            "last_error": newest_task.last_error,
            "succeeded_count": succeeded_count,
            "failed_count": failed_count,
            "pending_count": pending_count,
            "running_count": running_count,
        }
    return {
        "application_id": str(application.id),
        "environment_id": str(environment.id),
        "application_slug": application.slug,
        "environment_name": environment.name,
        "dry_run": dry_run,
        "role_bindings_count": role_bindings_count,
        "log_sources_count": log_sources_count,
        "metric_targets_count": metric_targets_count,
        "provisioning_status_snapshot": status_snapshot,
        "runtime_settings": _runtime_settings_map(db),
    }


def enqueue_release_candidate_sync_for_environment(
    db: Session,
    *,
    application_id: uuid.UUID,
    environment_id: uuid.UUID,
    dry_run: bool = True,
    force: bool = False,
) -> tuple[ProvisioningTask, bool]:
    application = db.get(Application, application_id)
    environment = db.get(Environment, environment_id)
    if application is None or environment is None:
        raise ValueError("application/environment must exist to enqueue release candidate sync")

    payload = _build_release_candidate_payload(
        db,
        application=application,
        environment=environment,
        dry_run=dry_run,
    )
    return enqueue_task(
        db,
        task_type="release_candidate_sync",
        target_system="release",
        payload=payload,
        force=force,
    )
