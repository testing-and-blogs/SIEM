# Management UI (Sprint 5 Bootstrap)

This package is the initial Next.js/React admin shell for the SIEM control plane.

## Included

- App Router setup with TypeScript.
- Shared application shell and navigation.
- API-connected pages:
  - `/applications`
  - `/applications/[id]`
  - `/settings`
  - `/audit`
- Token-based sign-in page (`/login`) and middleware route protection.
- Server actions for:
  - login/logout
  - create/delete applications
  - create/update/delete environments
  - patch runtime settings
- Production Dockerfile with standalone Next.js output.

## Local Run

```powershell
cd management-ui
npm install
npm run dev
```

## Environment Variables

- `MANAGEMENT_API_INTERNAL_URL` for server-side fetch calls (default: `http://management-api:8080/api`)
- `NEXT_PUBLIC_MANAGEMENT_API_BASE_URL` for browser/client calls (default: `/api`)
