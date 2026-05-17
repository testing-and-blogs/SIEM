# ADR 0005: Use Hybrid Database Durability

## Status

Accepted

## Decision

Support local Docker PostgreSQL and external PostgreSQL/RDS-compatible databases for Management and Keycloak data.

## Rationale

Local mode keeps deployment self-contained. External mode provides stronger production durability and operational separation.

## Consequences

- Database configuration must be environment-driven.
- Migrations must work in both modes.
- Backup workflows must handle both local and external databases.

