---
name: react-data
description: Use for React data and state: TanStack Query, forms (React Hook Form + schema), client stores, URL state, caching, optimistic updates, error/loading UX.
---

# React data and state

- **Server state ≠ client state.** Server data: TanStack Query (query keys as arrays incl. all inputs, `staleTime` set deliberately, `invalidateQueries` after mutations, `placeholderData`/optimistic updates with rollback, `retry` only for idempotent/transient errors). Don't copy query data into `useState`.
- **Client state:** `useState`/`useReducer` first; a small store (Zustand/Redux Toolkit/Jotai) only for truly shared UI state; selectors to avoid re-renders.
- **URL is state:** filters, pagination, tabs, selected id belong in the URL (search params) so reload/share/back work.
- **Forms:** schema-first (Zod/Valibot) shared by client and server; React Hook Form or native Actions; show field errors, disable double submit, preserve input on failure; server re-validates.
- **UX states:** every async view has loading (skeleton), empty, error with retry, and stale/offline indicators; use error boundaries per route.
- **Frameworks with loaders** (Next.js, React Router, TanStack Start): prefer loader/server data + invalidation over ad-hoc `useEffect` fetches.
- Check each library's current major version and migration notes before pinning (`npm view <pkg> version`); don't assume APIs from older tutorials.
