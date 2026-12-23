---
name: firebase
description: Use for Firebase: Auth, Firestore, Security Rules, Cloud Functions, Storage, App Check, Data Connect (SQL Connect), Hosting/App Hosting, emulators, SDK setup.
---

# Firebase

- **Versions (checked 2026-12-22):** Firebase JS SDK 13.x (13.4.0, 2026-11-16), Admin Node.js SDK 14.x (needs Node ≥22), Firebase CLI 15.x, FlutterFire 5.x (5.1.0, Oct 2026), Apple SDK 13.x. Data Connect is now branded **SQL Connect** (Cloud SQL for PostgreSQL backed). Use the modular JS API (`firebase/app`, `firebase/firestore`), not the compat API.
- **Security Rules are the real backend authorization.** Default deny; write per-collection rules using `request.auth`, ownership fields and data validation (`request.resource.data`); no `allow read, write: if true`. Test rules with the emulator (`@firebase/rules-unit-testing`) before deploying.
- **App Check** on all backends (Firestore, Storage, Functions, AI Logic) to block non-genuine clients; Firebase enforces App Check for Firebase AI Logic from 2026-11-02 unless delayed.
- **Auth:** use provider SDKs; verify ID tokens in Functions/servers with the Admin SDK; custom claims for roles (set server-side only); never trust client-sent role fields.
- **Firestore modeling:** query-driven design; denormalize for reads; avoid hot documents (≈1 write/s per doc) and unbounded arrays; composite indexes in `firestore.indexes.json`; paginate with cursors (`startAfter`, `limit`); batched writes/transactions for multi-doc consistency; counters via sharding/server increments.
- **Functions (2nd gen):** idempotent triggers, set region/memory/timeouts, secrets via Secret Manager (`defineSecret`), minimal IAM; keep cold-start light.
- **Client config:** Firebase web config keys are identifiers, not secrets: protect with Rules/App Check/API restrictions, never the Admin credentials or service-account JSON in a client or repo.
- **Dev loop:** `firebase emulators:start` (Auth, Firestore, Functions, Storage), `firebase deploy --only <target>`; separate projects for dev/staging/prod; ask before deploying to production.
- **Cost control:** budgets/alerts, avoid listeners on large collections, limit reads with queries/pagination.
