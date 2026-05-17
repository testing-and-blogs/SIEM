# ADR 0006: Target Single-Host Docker First

## Status

Accepted

## Decision

Target a hardened single Docker host for the first production-ready deployment.

## Rationale

Single-host Docker is faster to operate initially and matches the first deployment goal while still allowing later migration to split hosts or Kubernetes.

## Consequences

- Resource sizing and retention must be controlled carefully.
- Only Nginx should be exposed externally.
- The design must avoid assumptions that block later multi-host deployment.

