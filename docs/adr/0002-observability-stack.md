# ADR 0002: Use Grafana, Loki, Prometheus, And Alloy

## Status

Accepted

## Decision

Use Grafana for dashboards, Loki for logs, Prometheus for metrics, and Alloy for collection.

## Rationale

This stack separates application logs, metrics, dashboards, and collection while keeping the deployment Docker-friendly and widely supported.

## Consequences

- Grafana permissions are the primary application visibility mechanism.
- Loki labels must be designed carefully for tenancy and query performance.
- Prometheus target generation must be validated before reload.

