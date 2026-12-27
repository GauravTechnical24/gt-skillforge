# Runtime validation at boundaries (zod, valibot, ArkType) and type-safe APIs
Read when: validating HTTP input, env vars, JSON, forms, storage or third-party responses; sharing schemas client/server; designing typed API clients (tRPC/OpenAPI/Hono RPC).
Targets: zod 4.x, valibot 1.x, ArkType 2.x (verify versions with `npm view <pkg> version`); Standard Schema spec for interop. TypeScript 5.x-7.0.

## Principle
Everything crossing a trust boundary is `unknown` until parsed: HTTP body/query/headers, `JSON.parse`, `localStorage`, `process.env`, message queues, webhooks, DB rows from untyped drivers, LLM output. Parse once at the edge, then use inferred types inside.

## Library choice
| Library | Strength | Notes |
|---|---|---|
| zod | ecosystem (forms, tRPC, OpenAPI, ORMs), DX | larger bundle; use `zod/mini` for size (verify) |
| valibot | tiny, tree-shakeable, modular | pipe-based API |
| ArkType | TS-syntax strings, very fast | newer ecosystem |
| Ajv + JSON Schema | polyglot contracts, OpenAPI | types via `json-schema-to-ts`/`typebox` |
| TypeBox | JSON Schema + static types | great with Fastify |
Pick one per project. Libraries implementing Standard Schema (`~standard`) can be accepted generically by frameworks (verify per library).

## Schema-first types
```ts
import { z } from "zod";
export const CreateUser = z.object({
  email: z.string().trim().toLowerCase().pipe(z.email()),
  age: z.coerce.number().int().min(13).max(120).optional(),
  role: z.enum(["admin", "member"]).default("member"),
  tags: z.array(z.string().max(30)).max(10).default([]),
}).strict();                                  // reject unknown keys at trust boundaries
export type CreateUser = z.infer<typeof CreateUser>;       // output type
export type CreateUserInput = z.input<typeof CreateUser>;  // input type (before defaults/transforms)

const parsed = CreateUser.safeParse(await req.json());
if (!parsed.success) return problem(400, z.flattenError(parsed.error));   // API names differ by major: verify
const dto = parsed.data;
```
Distinguish input vs output types when using coercion/defaults/transforms. Zod 4 API differences from 3 (string formats `z.email()`, error formatting helpers, `z.treeifyError`/`z.flattenError`): check the zod 4 migration guide before copying older snippets.

## Env validation (fail fast)
```ts
const Env = z.object({
  NODE_ENV: z.enum(["development", "test", "production"]).default("development"),
  PORT: z.coerce.number().int().default(3000),
  DATABASE_URL: z.url(),
  SESSION_SECRET: z.string().min(32),
});
export const env = Env.parse(process.env);          // throws at startup with a readable error
```
Never log the parsed object. Separate client-exposed variables (public prefix) from server ones in different schemas.

## Branding and refinement
```ts
const UserId = z.string().regex(/^usr_[a-z0-9]{12}$/).brand<"UserId">();
type UserId = z.infer<typeof UserId>;
const Password = z.string().min(12).refine((p) => !isBreached(p), "Password found in breach list");
```
Async refinements need `parseAsync`. Keep business-rule checks (DB uniqueness) out of schemas; do them in services.

## Discriminated unions and recursion
```ts
const Event = z.discriminatedUnion("type", [
  z.object({ type: z.literal("click"), x: z.number(), y: z.number() }),
  z.object({ type: z.literal("key"), code: z.string() }),
]);
```
Recursive schemas use lazy getters/`z.lazy`; set depth limits for untrusted nested input.

## Sharing contracts
| Approach | When |
|---|---|
| Shared `packages/schemas` (zod) imported by client and server | monorepo, TS both sides |
| tRPC / Hono RPC / oRPC | TS full stack, no public API |
| OpenAPI first -> generate types and client (`openapi-typescript` + `openapi-fetch`, Orval) | public/multi-language API; validate responses in dev/tests |
| Zod -> OpenAPI (`zod-openapi`, `@asteasolutions/zod-to-openapi`) | schema-first with docs |
Don't import server-only schemas (DB models) into client bundles; share DTO schemas only.

## Typed fetch client
```ts
async function getJson<S extends z.ZodType>(url: string, schema: S, init?: RequestInit): Promise<z.infer<S>> {
  const res = await fetch(url, { ...init, signal: init?.signal ?? AbortSignal.timeout(10_000) });
  if (!res.ok) throw new HttpError(res.status, await res.text());
  return schema.parse(await res.json());          // validates third-party/own API drift at runtime
}
```
Validate responses from third parties always; from your own API in tests or with sampling in prod.

## Forms
Same schema in the browser (React Hook Form `zodResolver`, TanStack Form, native Actions) and on the server; map issues to field errors (`issue.path.join(".")`); never trust client validation.

## Error responses
Convert validation errors into a stable API shape (RFC 9457 problem details: `type`, `title`, `status`, `errors: [{ path, message }]`), without echoing sensitive input.

## Performance and security
Parse once; avoid re-parsing in hot loops (compile once, module-level schemas); limit body size before parsing; cap array/string lengths in schemas; `.strict()` or strip unknown keys deliberately; avoid regexes with catastrophic backtracking (`safe-regex`/RE2); don't use schemas to sanitize HTML.

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| Type says number, value is string | `as` cast on `req.body` | parse with schema |
| Defaults missing in input type | used `infer` instead of `input` | `z.input` for forms/clients |
| `NaN` passes `z.number()` | coercion of empty string | `z.coerce.number()` on non-empty or preprocess blanks to undefined |
| Extra fields persisted to DB | unknown keys allowed | `.strict()`/pick fields explicitly |
| Schema drift client vs server | duplicated definitions | one shared package |
| Huge bundle | importing all of zod in client | valibot or mini build; route-level splitting |

## Checklist
- [ ] All external input parsed with a schema; types inferred, not duplicated
- [ ] Env validated at startup; secrets never logged
- [ ] Unknown keys policy explicit; size limits set
- [ ] Input vs output types distinguished
- [ ] Third-party responses validated
