# ADR 0004: Use FastAPI And Next.js For Management

## Status

Accepted

## Decision

Use FastAPI for the Management API and Next.js/React for the Management UI.

## Rationale

FastAPI is well suited for API-first service integrations and Python automation. Next.js/React provides a strong foundation for a modern admin portal.

## Consequences

- Backend and frontend are separate deployable services.
- The browser UI talks only to the Management API.
- API contracts must be documented and tested.

