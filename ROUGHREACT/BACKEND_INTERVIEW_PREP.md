# Backend Interview Prep - Node.js, TypeScript, PostgreSQL

One beginner-friendly document for **full-stack engineers preparing for backend
interviews**. Build a small owner-scoped task API, explain it aloud, break it
deliberately, and test the failures.

This is the backend companion to the [React guide](./react-nextjs.md).
It does not replace that guide or modify your learner apps. All implementation
paths in this document are inside a **new, separate practice directory**
called `backend-interview-lab/`. Code is introduced progressively, not copied
into the MiniTrack application.

## How to study

1. Read WHAT, WHY, and HOW.
2. Draw the diagram yourself and explain one request in plain English.
3. Attempt the exercise before opening its solution.
4. Run the success **and** failure checks.
5. Answer the questions aloud without reading. Rebuild the feature tomorrow.

**Estimated time:** 18-26 focused hours for a first pass, plus 8-12 hours of
rebuilds, debugging, and mocks. These are planning estimates, not a guarantee.
Use 45-minute sessions with short breaks. If SQL or promises are new, allow
more time. No document alone replaces building and explaining independently.

<a id="roadmap"></a>
## Roadmap and priorities

| Step | Topic | What you can demonstrate | Time |
|---|---|---|---|
| [1](#step-1) | Node runtime and TypeScript | Explain asynchronous I/O without claiming everything is parallel | 1-2 h |
| [2](#step-2) | HTTP, validation, errors | Run a bounded JSON endpoint with useful failure responses | 2-3 h |
| [3](#step-3) | PostgreSQL, schema, pooling | Persist constrained relational data | 2-3 h |
| [4](#step-4) | SQL, pagination, transactions, concurrency | Prevent injection and lost updates | 3-4 h |
| [5](#step-5) | Authentication and authorization | Resolve an opaque token and enforce ownership | 2-3 h |
| [6](#step-6) | Complete REST API | Create, list, read, update, and delete owned tasks | 2-3 h |
| [7](#step-7) | Automated tests and debugging | Prove validation, isolation, races, and rollback | 3-4 h |
| [8](#step-8) | Production basics and mock interviews | Explain deploy, observe, recover, and scale deliberately | 3-4 h |

This is a recommended study order, **not a measured ranking of interview
frequency**. The highest-value foundations are HTTP, async code, validation,
SQL, authentication versus authorization, error handling, and tests.

### Stack and scope

- **Node.js 24 LTS**, **TypeScript 5**, and npm.
- Node's built-in `http` server makes the request lifecycle visible. Express,
  Fastify, NestJS, and Next.js Route Handlers can host the same concepts; they
  do not replace validation, authorization, SQL correctness, or tests.
- **PostgreSQL 16+**, `pg` 8, parameterized SQL, and a small connection pool.
- Built-in `node:test`; `tsx` runs TypeScript during development and tests.
- Local opaque bearer credentials teach the session lookup boundary. This is
  **not** a production login/password system, OAuth provider, or browser session
  implementation. Step 8 explains the missing production identity pieces.

No ORM, Redis, queue, microservices, Docker, or Kubernetes is needed for the
core exercise. Learn their trade-offs after the single-service API is correct.
Existing course alternatives: [Node HTTP](../lessons/day-01.md),
[PostgreSQL in Next.js](../lessons/day-03.md),
[identity](../lessons/day-10.md), [ownership](../lessons/day-11.md), and
[negative authorization tests](../lessons/day-12.md).

### What we are building

> "A user presents a server-issued credential. My API resolves its identity,
> validates the request, scopes database operations to that user, and returns
> a predictable response. PostgreSQL owns persistent truth; the browser is
> never trusted to choose the owner."

```mermaid
flowchart LR
    C[Client] --> H[HTTP routing and body limits]
    H --> I[Verified identity]
    I --> V[Validated command]
    V --> D[Owner-scoped SQL]
    D --> P[(PostgreSQL)]
    P --> D
    D --> R[JSON response and request log]
```

### Final file map - do not create future files yet

```text
backend-interview-lab/
  package.json
  tsconfig.json
  .gitignore
  migrations/001-initial.sql
  scripts/event-loop.ts
  scripts/db-smoke.ts
  scripts/issue-session.ts
  src/http.ts
  src/input.ts
  src/db.ts
  src/tasks.ts
  src/auth.ts
  src/app.ts
  src/server.ts
  test/input.test.ts
  test/api.test.ts
```

The complete comparison implementation is the expandable code in this
document. Do not populate the active practice directory with future steps.
Your finished comparison copy can later live under `reference/`, separately
from a fresh rebuild.

<a id="step-1"></a>
## Step 1 - Understand Node before adding a framework

**Time:** 1-2 hours. **Starting point:** Node/npm installed.
**Goal:** run TypeScript and explain a deterministic async example.

[Roadmap](#roadmap) | [Next: HTTP](#step-2)

### 1. WHAT, WHY, HOW

**What:** Node executes JavaScript callbacks on an event loop; many I/O
operations wait outside that JavaScript execution.
**Why:** an API spends time waiting for sockets and databases. Non-blocking
I/O lets other requests make progress while one waits.
**How:** `await` suspends the surrounding async function until a promise
settles; it does not move arbitrary CPU work off the main JavaScript thread.

**Objectives:** distinguish concurrency from CPU parallelism, understand
promise continuation ordering, and compile TypeScript before shipping.

**Memory pattern:** "Start work, yield while waiting, resume later."

```mermaid
flowchart LR
    JS[Run synchronous JavaScript] --> IO[Start asynchronous work]
    IO --> Yield[Yield to event loop]
    Yield --> Other[Other callbacks can execute]
    Other --> Resume[Resume settled promise continuation]
```

### 2. Try first, then set up

Predict the output before running the program. Explain why adding `async` to
a function containing a large synchronous loop does not make the loop cheap.

Create a separate practice folder outside existing learner apps:

```bash
mkdir backend-interview-lab
cd backend-interview-lab
npm init -y
npm install pg@8
npm install -D typescript@5 tsx@4 @types/node@24 @types/pg@8
mkdir src scripts migrations test
```

Keep the dependency versions written by npm in `package.json` and commit the
generated lockfile. Add `"type": "module"` and merge these scripts into the
manifest's existing `scripts` object:

```json
{
  "dev": "tsx watch src/server.ts",
  "check": "tsc --noEmit",
  "build": "tsc",
  "start": "node dist/src/server.js",
  "test:unit": "tsx --test test/input.test.ts",
  "test:api": "tsx --test --test-concurrency=1 test/api.test.ts"
}
```

That block is the **scripts object**, not an entire replacement manifest.
Create `tsconfig.json`:

```json
{
  "compilerOptions": {
    "target": "ES2022",
    "module": "NodeNext",
    "moduleResolution": "NodeNext",
    "strict": true,
    "noUncheckedIndexedAccess": true,
    "esModuleInterop": true,
    "skipLibCheck": true,
    "rootDir": ".",
    "outDir": "dist",
    "types": ["node"]
  },
  "include": ["src/**/*.ts", "scripts/**/*.ts", "test/**/*.ts"]
}
```

With NodeNext, use `.js` in relative imports inside `.ts` source files.
TypeScript preserves those paths in emitted JavaScript.

Create `.gitignore`:

```gitignore
node_modules/
dist/
.env
.env.*
!.env.example
```

<details>
<summary>Solution: scripts/event-loop.ts</summary>

```ts
console.log("A: synchronous start");
const work = Promise.resolve().then(() => console.log("C: promise continuation"));
console.log("B: synchronous end");
await work;
console.log("D: after await");
```

</details>

```bash
npx tsx scripts/event-loop.ts
npm run check
```

Expect A, B, C, D, in that order. This example does not rely on environment-
dependent `setTimeout(0)` versus `setImmediate` ordering.

```mermaid
sequenceDiagram
    participant M as Main code
    participant Q as Promise microtask queue
    M->>M: Log A
    M->>Q: Queue continuation C
    M->>M: Log B and await work
    Q->>M: Run C and settle work
    M->>M: Resume and log D
```

### Debugging and interview answers

**Break it:** put `throw new Error("failed")` inside the continuation.
**Explain:** awaiting `work` propagates rejection. Unhandled failures are not
successful empty values. Restore the example after observing the failure.

1. **Is Node single-threaded?**
   **Interview-ready answer:** "JavaScript usually runs on one event-loop
   thread per process, but Node also uses operating-system facilities and
   worker threads/pools. Concurrent I/O is not the same as parallel JS."
   **Example:** two database requests can wait concurrently.
   **Senior follow-up:** CPU-heavy JavaScript may need a worker or separate job.
2. **Does `await` block the server?**
   **Interview-ready answer:** "It pauses that async function, not the whole
   process while non-blocking I/O waits."
   **Example:** another request can run while a query is in flight.
   **Senior follow-up:** the query driver and called code still determine
   whether actual work is blocking.
3. **Should all promises use `Promise.all`?**
   **Interview-ready answer:** "Only independent operations, with bounded
   concurrency and acceptable failure semantics."
   **Example:** don't issue 100,000 queries at once against a pool of five.
   **Senior follow-up:** `Promise.all` rejects early but does not cancel peers.
4. **Does TypeScript validate HTTP JSON?**
   **Interview-ready answer:** "No. Types help during development; runtime
   data needs runtime validation."
   **Example:** `as Task` cannot turn a number into a valid title.
   **Senior follow-up:** reuse schema validation where contracts grow.

**Cost:** synchronous work delays every request sharing the loop. Awaited
I/O still consumes downstream resources.
**Exit:** [ ] explain the output; [ ] compile; [ ] explain CPU versus I/O.
**Suggested commit:** `learn: set up backend runtime lab`.

<a id="step-2"></a>
## Step 2 - HTTP contracts, bounded bodies, and explicit errors

**Time:** 2-3 hours. **Starting point:** Step 1.
**Goal:** serve health and validation endpoints with bounded JSON input.

[Previous](#step-1) | [Roadmap](#roadmap) | [Next](#step-3)

### 1. WHAT, WHY, HOW

**What:** HTTP has methods, paths, headers, status codes, and bytes.
**Why:** a successful TCP connection is not the same as a successful operation.
**How:** define the API contract first, reject invalid input early, and map
expected errors to useful 4xx responses without exposing internal exceptions.

**Objectives:** distinguish 400/413/415/500, cap body memory, and keep parsing
separate from business validation.

**Memory pattern:** "Transport -> parse -> validate -> act -> respond."

```mermaid
flowchart TD
    R[Request] --> Media{JSON media type?}
    Media -->|no| M[415]
    Media -->|yes| Size{Within byte limit?}
    Size -->|no| Large[413 and close connection]
    Size -->|yes| Parse{Valid JSON and fields?}
    Parse -->|no| Bad[400]
    Parse -->|yes| OK[200 validation result]
```

### 2. Practice first

Define `POST /validate-title`: JSON `{ "title": "Learn SQL" }` returns a
trimmed title. Reject extra fields, arrays, blank titles, and malformed JSON.
Why should a missing task be 404 but a database outage not be 404?

<details>
<summary>Hint</summary>

Use `unknown` at the JSON boundary. Check the object shape before reading its
properties. Count bytes rather than trusting a client-supplied Content-Length.

</details>
<details>
<summary>Solution: src/http.ts</summary>

```ts
import type { IncomingMessage, ServerResponse } from "node:http";

export class HttpError extends Error {
  constructor(public status: number, public code: string, message: string) {
    super(message);
  }
}

export function send(res: ServerResponse, status: number, body: unknown) {
  res.writeHead(status, {
    "Content-Type": "application/json; charset=utf-8",
    "Cache-Control": "no-store",
    "X-Content-Type-Options": "nosniff",
  });
  res.end(JSON.stringify(body));
}

export function readJson(req: IncomingMessage): Promise<unknown> {
  const mediaType = req.headers["content-type"]?.split(";")[0]?.trim().toLowerCase();
  if (mediaType !== "application/json") {
    req.resume();
    throw new HttpError(415, "UNSUPPORTED_MEDIA", "Use application/json");
  }
  return new Promise((resolve, reject) => {
    const chunks: Buffer[] = [];
    let bytes = 0;
    let rejected = false;
    req.on("data", (chunk: Buffer) => {
      if (rejected) return;
      bytes += chunk.length;
      if (bytes > 16_384) {
        rejected = true;
        chunks.length = 0;
        reject(new HttpError(413, "BODY_TOO_LARGE", "Body exceeds 16 KiB"));
        return;
      }
      chunks.push(chunk);
    });
    req.on("end", () => {
      if (rejected) return;
      try {
        const value: unknown = JSON.parse(Buffer.concat(chunks).toString("utf8"));
        resolve(value);
      } catch {
        reject(new HttpError(400, "INVALID_JSON", "Body must be valid JSON"));
      }
    });
    req.on("aborted", () => reject(new HttpError(400, "ABORTED", "Request aborted")));
    req.on("error", reject);
  });
}

export function reportError(res: ServerResponse, error: unknown) {
  if (res.writableEnded || res.destroyed) return;
  const expected = error instanceof HttpError;
  if (!expected) {
    // Deliberately omit SQL parameters, bodies, credentials, and raw driver details.
    console.error(JSON.stringify({
      event: "request_failed", category: "unexpected",
      requestId: res.getHeader("X-Request-Id"),
    }));
  }
  if (expected && (error.status === 413 || error.status === 415)) {
    res.setHeader("Connection", "close");
  }
  if (res.headersSent) {
    res.destroy();
    return;
  }
  send(res, expected ? error.status : 500, {
    error: {
      code: expected ? error.code : "INTERNAL",
      message: expected ? error.message : "Internal server error",
    },
  });
}
```

</details>

The reader stops buffering immediately at the limit. The error response closes
an oversized/unsupported request connection; it does not keep accumulating an
unbounded body. Server request timeouts below bound slow request receipt too.
Production edge limits should enforce the same policy.

<details>
<summary>Solution: src/input.ts</summary>

```ts
import { HttpError } from "./http.js";

function object(value: unknown): Record<string, unknown> {
  if (typeof value !== "object" || value === null || Array.isArray(value)) {
    throw new HttpError(400, "INVALID_INPUT", "Expected a JSON object");
  }
  return value as Record<string, unknown>;
}

function keys(value: Record<string, unknown>, allowed: string[]) {
  if (Object.keys(value).some((key) => !allowed.includes(key))) {
    throw new HttpError(400, "INVALID_INPUT", "Unexpected field");
  }
}

function title(value: unknown): string {
  if (typeof value !== "string") {
    throw new HttpError(400, "INVALID_INPUT", "Title must be a string");
  }
  const trimmed = value.trim();
  if (trimmed.length < 1 || trimmed.length > 200) {
    throw new HttpError(400, "INVALID_INPUT", "Title must have 1-200 characters after trimming");
  }
  return trimmed;
}

export function createInput(value: unknown) {
  const body = object(value);
  keys(body, ["title"]);
  return { title: title(body.title) };
}

export function versionInput(value: unknown): number {
  if (typeof value !== "number" || !Number.isInteger(value) || value < 1 || value > 2_147_483_647) {
    throw new HttpError(400, "INVALID_INPUT", "Version must fit a positive PostgreSQL integer");
  }
  return value;
}

export function updateInput(value: unknown) {
  const body = object(value);
  keys(body, ["title", "done", "version"]);
  if (typeof body.done !== "boolean") {
    throw new HttpError(400, "INVALID_INPUT", "Done must be a boolean");
  }
  return { title: title(body.title), done: body.done, version: versionInput(body.version) };
}

export function taskId(value: string) {
  if (!/^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i.test(value)) {
    throw new HttpError(400, "INVALID_ID", "Expected a UUID");
  }
  return value;
}

export function pagination(params: URLSearchParams) {
  for (const key of params.keys()) {
    if (key !== "limit" && key !== "after") {
      throw new HttpError(400, "INVALID_QUERY", "Unexpected query parameter");
    }
    if (params.getAll(key).length !== 1) {
      throw new HttpError(400, "INVALID_QUERY", "Duplicate query parameter");
    }
  }
  const raw = params.get("limit") ?? "20";
  if (!/^[1-9]\d*$/.test(raw) || Number(raw) > 100) {
    throw new HttpError(400, "INVALID_QUERY", "Limit must be an integer from 1 to 100");
  }
  const cursor = params.get("after");
  return { limit: Number(raw), after: cursor === null ? null : taskId(cursor) };
}
```

</details>

The single cast follows an object guard and retains **unknown** property
values. It does not assert that incoming data already satisfies a domain type.
JavaScript `.length` counts UTF-16 code units; the database later checks
PostgreSQL character length too. This lesson uses ordinary short text; agree
on grapheme/code-point semantics if product requirements demand them.

<details>
<summary>Solution: src/server.ts - first milestone, replaced completely in Step 6</summary>

```ts
import { createServer } from "node:http";
import { HttpError, readJson, reportError, send } from "./http.js";
import { createInput } from "./input.js";

const server = createServer((req, res) => {
  void (async () => {
    const url = new URL(req.url ?? "/", "http://localhost");
    if (req.method === "GET" && url.pathname === "/healthz") {
      send(res, 200, { status: "alive" });
      return;
    }
    if (req.method === "POST" && url.pathname === "/validate-title") {
      send(res, 200, createInput(await readJson(req)));
      return;
    }
    throw new HttpError(404, "NOT_FOUND", "Route not found");
  })().catch((error: unknown) => reportError(res, error));
});
server.requestTimeout = 10_000;
server.headersTimeout = 5_000;
server.listen(3001, "127.0.0.1", () => console.log("Listening on 127.0.0.1:3001"));
```

</details>

```bash
npm run dev
# In another terminal:
curl -i http://127.0.0.1:3001/healthz
curl -i http://127.0.0.1:3001/validate-title \
  -H 'Content-Type: application/json' -d '{"title":"  Learn SQL  "}'
curl -i http://127.0.0.1:3001/validate-title \
  -H 'Content-Type: application/json' -d '{"title":3}'
```

Expect 200/alive, 200 with `"Learn SQL"`, then 400. Stop this server with
Ctrl+C before starting the completed API later.

```mermaid
sequenceDiagram
    participant C as Client
    participant H as HTTP boundary
    participant V as Validator
    C->>H: POST JSON bytes
    H->>H: Enforce media type and byte limit
    H->>V: Parsed unknown value
    V-->>H: Valid title or HttpError
    H-->>C: 200 or explicit 4xx JSON
```

### Debugging and interview answers

**Break it:** send `{ "title": "x", "ownerId": "someone" }`.
**Answer:** reject the extra property. An input schema should not silently
accept privilege-bearing fields it never intended to support.

1. **400 versus 500?**
   **Interview-ready answer:** "400 means the client input violates the
   contract; 500 means an unexpected server failure."
   **Example:** malformed JSON is 400, an unexpected SQL failure is 500.
   **Senior follow-up:** avoid leaking SQL or stack traces to clients.
2. **Why cap request bodies?**
   **Interview-ready answer:** "Memory and parse time are resources; a small
   endpoint should not buffer unlimited input."
   **Example:** reject more than 16 KiB even without Content-Length.
   **Senior follow-up:** also bound headers, receipt time, and upstream limits.
3. **PUT versus PATCH?**
   **Interview-ready answer:** "PUT generally replaces a resource representation;
   PATCH applies a defined change. I document exactly which fields are required."
   **Example:** our later PATCH requires title, done, and a concurrency version.
   **Senior follow-up:** PATCH isn't automatically idempotent.
4. **Why structured errors?**
   **Interview-ready answer:** "Clients need stable codes and meaningful
   messages without parsing English exception text."
   **Example:** `INVALID_INPUT` drives form feedback.
   **Senior follow-up:** correlate safe server diagnostics with a request ID.

**Cost:** body memory/parse work is bounded by the configured limit; JSON
parsing remains synchronous.
**Exit:** [ ] valid request; [ ] invalid shape/JSON; [ ] wrong media type;
[ ] explain limits. **Suggested commit:** `learn: validate HTTP boundaries`.

<a id="step-3"></a>
## Step 3 - Persistent data, constraints, migrations, and pools

**Time:** 2-3 hours. **Starting point:** Step 2 and a local PostgreSQL server.
**Goal:** create an isolated learning database and persist a task.

[Previous](#step-2) | [Roadmap](#roadmap) | [Next](#step-4)

### 1. WHAT, WHY, HOW

**What:** PostgreSQL stores relational data and enforces constraints.
**Why:** process memory disappears on restart; application validation alone
cannot protect writes from every client or concurrent operation.
**How:** a reviewed migration defines tables, foreign keys, and an index.
A pool reuses a bounded number of database connections.

**Objectives:** primary/foreign keys, unique/check constraints, schema changes,
query parameters, connection reuse, and explicit configuration failure.
**Memory pattern:** "Validate for feedback; constrain for truth."

```mermaid
flowchart LR
    App[Application] --> Pool[Pool max five]
    Pool --> DB[(PostgreSQL)]
    DB --> U[User identity]
    U --> S[Expiring credential hashes]
    U --> T[Owned tasks]
    T --> E[Creation event in same transaction]
```

### 2. Try designing the schema

Give each task an immutable UUID, required owner, title, completion flag,
version, and timestamp. What prevents a task referencing a nonexistent user?
What prevents a blank title written outside this API?

<details>
<summary>Solution: migrations/001-initial.sql</summary>

```sql
BEGIN;

CREATE TABLE app_users (
  id uuid PRIMARY KEY,
  label text NOT NULL CHECK (char_length(label) BETWEEN 1 AND 100)
);

CREATE TABLE app_sessions (
  token_hash text PRIMARY KEY CHECK (char_length(token_hash) = 64),
  user_id uuid NOT NULL REFERENCES app_users(id),
  expires_at timestamptz NOT NULL
);

CREATE TABLE tasks (
  id uuid PRIMARY KEY,
  owner_id uuid NOT NULL REFERENCES app_users(id),
  title text NOT NULL CHECK (
    char_length(btrim(title)) BETWEEN 1 AND 200 AND title = btrim(title)
  ),
  done boolean NOT NULL DEFAULT false,
  version integer NOT NULL DEFAULT 1 CHECK (version > 0),
  created_at timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX tasks_owner_id_id ON tasks (owner_id, id);

CREATE TABLE task_creation_events (
  task_id uuid PRIMARY KEY REFERENCES tasks(id) ON DELETE CASCADE,
  owner_id uuid NOT NULL REFERENCES app_users(id),
  created_at timestamptz NOT NULL DEFAULT now()
);

COMMIT;
```

</details>

The event table is a **transaction teaching example**, not a durable audit
log or a reliable queue. Its row is deleted with the task. Real audit retention
and outbox delivery have separate requirements.

Create a disposable database using a role you administer. Replace the
connection URL with **your local learning database**, never production:

```bash
createdb backend_interview_lab
export DATABASE_URL='postgresql://localhost/backend_interview_lab'
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f migrations/001-initial.sql
```

Some local installations require a username/password in the URL or PostgreSQL
tools on PATH. Use your installation's configuration; don't disable database
authentication to get a connection working. Keep secrets out of Git and logs.
The migration intentionally fails on a second application; maintain a reviewed
migration history rather than hiding drift with `IF NOT EXISTS` everywhere.

<details>
<summary>Solution: src/db.ts</summary>

```ts
import pg from "pg";

const connectionString = process.env.DATABASE_URL;
if (!connectionString) throw new Error("DATABASE_URL is required");

export const pool = new pg.Pool({
  connectionString,
  max: 5,
  connectionTimeoutMillis: 2_000,
  idleTimeoutMillis: 30_000,
  statement_timeout: 3_000,
});
pool.on("error", () => {
  console.error(JSON.stringify({ event: "db_pool_error" }));
});

export async function transaction<T>(
  work: (client: pg.PoolClient) => Promise<T>,
): Promise<T> {
  const client = await pool.connect();
  let discard = false;
  try {
    await client.query("BEGIN");
    const value = await work(client);
    await client.query("COMMIT");
    return value;
  } catch (error) {
    try {
      await client.query("ROLLBACK");
    } catch (rollbackError) {
      discard = true;
      throw new AggregateError([error, rollbackError], "Transaction and rollback failed");
    }
    throw error;
  } finally {
    client.release(discard);
  }
}
```

</details>

`statement_timeout` bounds individual database statements, not an entire HTTP
request or time waiting for a checked-out connection. No `rejectUnauthorized:
false` shortcut is added. Configure verified TLS/CA requirements explicitly
when using a managed database.

<details>
<summary>Solution: scripts/db-smoke.ts</summary>

```ts
import { randomUUID } from "node:crypto";
import { pool, transaction } from "../src/db.js";

try {
  const userId = randomUUID();
  const taskId = randomUUID();
  await transaction(async (client) => {
    await client.query("INSERT INTO app_users (id, label) VALUES ($1, $2)", [userId, "SQL practice"]);
    await client.query("INSERT INTO tasks (id, owner_id, title) VALUES ($1, $2, $3)",
      [taskId, userId, "Learn persistence"]);
  });
  const result = await pool.query<{ id: string; title: string }>(
    "SELECT id, title FROM tasks WHERE owner_id = $1 AND id = $2", [userId, taskId],
  );
  console.log(result.rows);
} finally {
  await pool.end();
}
```

</details>

```bash
npx tsx scripts/db-smoke.ts
```

Expect one persisted task. Reconnect with `psql` and confirm it remains after
the script exits. This script intentionally leaves local practice data.

```mermaid
sequenceDiagram
    participant S as Script
    participant P as Pool
    participant D as PostgreSQL
    S->>P: Acquire client
    P->>D: BEGIN, insert user, insert task
    P->>D: COMMIT
    P-->>S: Release client
    S->>P: Query owned task
    P->>D: Parameterized SELECT
    D-->>S: Persisted row
```

### Debugging and interview answers

**Break it:** insert a task with a nonexistent owner. Expect a foreign-key
failure and transaction rollback, not a partially successful user journey.

1. **Why a relational database?**
   **Interview-ready answer:** "The data has clear relationships and benefits
   from constraints, SQL queries, and transactions."
   **Example:** every task references an existing user.
   **Senior follow-up:** choose storage from access patterns, not popularity.
2. **Why a pool?**
   **Interview-ready answer:** "Connections are expensive; I reuse a bounded
   set instead of connecting per request."
   **Example:** five connections per process, not per request.
   **Senior follow-up:** ten replicas can consume fifty connections.
3. **What is a migration?**
   **Interview-ready answer:** "A versioned, reviewed schema change with a
   deliberate rollout and recovery plan."
   **Example:** add a nullable column, backfill, then enforce a constraint.
   **Senior follow-up:** DDL can lock tables; plan compatibility and timing.
4. **Why does a transaction use one client?**
   **Interview-ready answer:** "A transaction belongs to one database
   connection. Separate pool queries may use different connections."
   **Example:** insert a task and its creation event on the same client.
   **Senior follow-up:** always release it, including rollback failure.

**Cost:** connections consume database memory; transactions hold locks and
versions until completion. Keep them short.
**Exit:** [ ] persistence survives process exit; [ ] constraints reject bad
writes; [ ] pool closes in scripts. **Suggested commit:** `learn: persist constrained tasks`.

<a id="step-4"></a>
## Step 4 - Owner-scoped SQL, pagination, atomic writes, and lost updates

**Time:** 3-4 hours. **Starting point:** Step 3 schema and pool.
**Goal:** implement a typed data layer without exposing it through unauthenticated routes.

[Previous](#step-3) | [Roadmap](#roadmap) | [Next](#step-5)

### 1. WHAT, WHY, HOW

**What:** the data layer accepts a trusted owner ID and validated values.
**Why:** authorization belongs in the operation itself, not just a page that
hides another user's buttons.
**How:** every task query includes `owner_id`; values are SQL parameters.
Use a transaction for multi-statement atomicity and an expected version for
conflicting edits.

**Objectives:** parameterization, keyset pagination, composite indexes, ACID,
and optimistic concurrency.
**Memory pattern:** "Owner in WHERE, values in parameters, version in UPDATE."

```mermaid
flowchart TD
    Command[Trusted owner and validated command] --> Kind{Operation}
    Kind --> Create[BEGIN: task plus creation event]
    Create --> Commit[COMMIT both or ROLLBACK both]
    Kind --> Read[Read only owned rows]
    Kind --> Update[UPDATE with owner, ID, expected version]
    Update --> Changed{Row returned?}
    Changed -->|yes| New[New version]
    Changed -->|no| Conflict[409 conflict]
```

### 2. Try first

Write SQL for "rename this task only if it belongs to me and version is 3".
Then imagine two requests using version 3 at the same time. Why is reading the
version and doing an unconditional update afterward insufficient?

<details>
<summary>Hint</summary>

The version check must be in the **write predicate**. PostgreSQL rechecks the
row condition when a concurrent update wins. At most one edit using the same
version should succeed.

</details>
<details>
<summary>Solution: src/tasks.ts</summary>

```ts
import { randomUUID } from "node:crypto";
import { pool, transaction } from "./db.js";
import { HttpError } from "./http.js";

export type Task = {
  id: string;
  title: string;
  done: boolean;
  version: number;
  created_at: string;
};
type TaskRow = Omit<Task, "created_at"> & { created_at: Date };
const columns = "id, title, done, version, created_at";

function toTask(row: TaskRow): Task {
  return { ...row, created_at: row.created_at.toISOString() };
}

export async function listTasks(ownerId: string, limit: number, after: string | null) {
  const result = after === null
    ? await pool.query<TaskRow>(
      `SELECT ${columns} FROM tasks WHERE owner_id = $1 ORDER BY id LIMIT $2`,
      [ownerId, limit + 1],
    )
    : await pool.query<TaskRow>(
      `SELECT ${columns} FROM tasks WHERE owner_id = $1 AND id > $2::uuid ORDER BY id LIMIT $3`,
      [ownerId, after, limit + 1],
    );
  const items = result.rows.slice(0, limit).map(toTask);
  return {
    items,
    nextAfter: result.rows.length > limit ? items.at(-1)?.id ?? null : null,
  };
}

export async function getTask(ownerId: string, id: string): Promise<Task | undefined> {
  const result = await pool.query<TaskRow>(
    `SELECT ${columns} FROM tasks WHERE owner_id = $1 AND id = $2`, [ownerId, id],
  );
  const row = result.rows[0];
  return row ? toTask(row) : undefined;
}

export async function createTask(ownerId: string, title: string): Promise<Task> {
  return transaction(async (client) => {
    const id = randomUUID();
    const result = await client.query<TaskRow>(
      `INSERT INTO tasks (id, owner_id, title) VALUES ($1, $2, $3) RETURNING ${columns}`,
      [id, ownerId, title],
    );
    await client.query(
      "INSERT INTO task_creation_events (task_id, owner_id) VALUES ($1, $2)", [id, ownerId],
    );
    const row = result.rows[0];
    if (!row) throw new Error("Insert returned no task");
    return toTask(row);
  });
}

export async function updateTask(
  ownerId: string,
  id: string,
  input: { title: string; done: boolean; version: number },
): Promise<Task> {
  const current = await getTask(ownerId, id);
  if (!current) {
    throw new HttpError(404, "NOT_FOUND", "Task not found");
  }
  if (current.version === 2_147_483_647) {
    throw new HttpError(409, "VERSION_LIMIT", "Task version limit reached");
  }
  const result = await pool.query<TaskRow>(
    `UPDATE tasks SET title = $3, done = $4, version = version + 1
     WHERE owner_id = $1 AND id = $2 AND version = $5
     RETURNING ${columns}`,
    [ownerId, id, input.title, input.done, input.version],
  );
  const row = result.rows[0];
  if (!row) {
    throw new HttpError(409, "CONFLICT", "Task changed or was removed; refresh before retrying");
  }
  return toTask(row);
}

export async function deleteTask(ownerId: string, id: string) {
  const result = await pool.query(
    "DELETE FROM tasks WHERE owner_id = $1 AND id = $2 RETURNING id", [ownerId, id],
  );
  if (result.rowCount !== 1) throw new HttpError(404, "NOT_FOUND", "Task not found");
}
```

</details>

The interpolated `columns` constant is **server-owned SQL syntax**, never
user input. Parameters bind values, not table names or arbitrary ORDER BY
expressions. If sorting is user-selectable, map a small allowlist to fixed SQL.

**Pagination contract:** ascending UUID order, not creation-time order. UUID
identity is stable but random; pagination is not a snapshot. A concurrent new
row ordered before the cursor won't appear on later pages of that traversal.
For chronological feeds, use a compound `(created_at, id)` cursor and matching
index; define snapshot/freshness semantics explicitly.

Fetch one extra row to determine whether another page exists. Avoid an
unbounded result or an extra total-count query when the client doesn't need it.
The `(owner_id, id)` index matches owner equality and ordered cursor range.
Indexes consume storage and slow writes; verify with `EXPLAIN (ANALYZE, BUFFERS)`
on representative data. `ANALYZE` executes the statement: use a safe read here,
not an unreviewed production mutation.

**Concurrency contract:** PATCH requires an expected version. The preliminary
owned read distinguishes unavailable resources (404) from update conflicts
(409); the UPDATE predicate is what actually prevents lost edits. A deletion
between read and update also produces 409. DELETE is an unconditional
owner-scoped delete, not a version-protected operation in this exercise.
Validation matches PostgreSQL's integer bounds. Reaching the version maximum
returns an explicit conflict rather than attempting an overflowing increment.

```mermaid
sequenceDiagram
    participant A as Editor A
    participant B as Editor B
    participant D as PostgreSQL
    A->>D: Read task version 1
    B->>D: Read task version 1
    A->>D: UPDATE where version 1, set version 2
    D-->>A: Updated row version 2
    B->>D: UPDATE where version 1
    D-->>B: Zero rows
    B->>B: Return 409, do not overwrite A
```

### Check and debug

Run `npm run check`. Step 7 exercises these functions against a real isolated
database, including parallel edits and rollback. For SQL practice:

```sql
EXPLAIN (ANALYZE, BUFFERS)
SELECT id, title FROM tasks
WHERE owner_id = '00000000-0000-4000-8000-000000000001'
ORDER BY id LIMIT 21;
```

A sequential scan on a tiny table is not automatically wrong: the planner
estimates it may be cheaper. Don't claim an index improved performance without
representative data and before/after measurements.

**Break it:** remove `AND version = $5`. Predict two successful concurrent
updates and a lost edit. Restore it after the regression test in Step 7 fails.

1. **How do you prevent SQL injection?**
   **Interview-ready answer:** "Keep values separate from SQL using parameters,
   and allowlist any dynamic syntax."
   **Example:** a title containing `'` stays data in `$3`.
   **Senior follow-up:** validation and escaping alone are not parameterization.
2. **Why not OFFSET pagination forever?**
   **Interview-ready answer:** "Large offsets make the database walk skipped
   rows and can shift under concurrent changes. Keyset paging uses a stable
   ordered cursor."
   **Example:** ask for IDs greater than the last seen ID.
   **Senior follow-up:** keyset paging does not itself provide snapshot isolation
   or arbitrary page-number navigation.
3. **What does ACID mean here?**
   **Interview-ready answer:** "Atomicity commits both creation writes or
   neither; consistency enforces declared constraints; isolation governs
   concurrent visibility; durability preserves committed data under the
   configured database guarantees."
   **Example:** a creation-event failure rolls back the task insertion.
   **Senior follow-up:** a transaction does not make an external email atomic.
4. **Do transactions automatically prevent lost updates?**
   **Interview-ready answer:** "No. I need an appropriate write predicate,
   lock, or isolation strategy and retry policy."
   **Example:** this conditional version update lets one editor win.
   **Senior follow-up:** PostgreSQL's default Read Committed isn't Serializable;
   serialization failures need bounded, whole-transaction retries.

**Cost:** cursor reads can seek using the composite index and return a bounded
page, approximately `O(log n + k)` index traversal plus row I/O under suitable
plans. Actual latency depends on selectivity, cache, storage, and contention.
Creation is two inserts plus BEGIN/COMMIT; edit uses an owned read plus update.
**Exit:** [ ] explain parameters; [ ] cursor semantics; [ ] atomicity versus
isolation; [ ] conflict handling. **Suggested commit:** `learn: implement safe task SQL`.

<a id="step-5"></a>
## Step 5 - Identity, bearer credentials, and resource authorization

**Time:** 2-3 hours. **Starting point:** Step 4.
**Goal:** obtain a local practice credential and resolve it to a server-trusted user.

[Previous](#step-4) | [Roadmap](#roadmap) | [Next](#step-6)

### 1. WHAT, WHY, HOW

**What:** authentication answers "who are you?"; authorization answers "may
you do this to that resource?"
**Why:** a valid login doesn't grant access to every task.
**How:** hash an opaque high-entropy token, look up an unexpired record, and
pass only its database user ID to the owner-scoped data layer.

**Objectives:** credential secrecy, expiry/revocation, 401 versus 403/404,
and never trusting a body/header that simply asserts an owner ID.
**Memory pattern:** "Verify identity first; scope every resource operation."

```mermaid
flowchart TD
    Header[Authorization Bearer token] --> Shape{Expected token shape?}
    Shape -->|no| Reject[401]
    Shape -->|yes| Hash[SHA-256 token hash]
    Hash --> Lookup[Find unexpired session]
    Lookup --> Found{Found?}
    Found -->|no| Reject
    Found -->|yes| User[Trusted user ID]
    User --> Scope[SQL includes owner ID]
    Scope --> Missing[Other owner looks like missing resource]
```

### 2. Practice first

Describe how user A could attack `GET /tasks/B_TASK_ID` if the server queries
by task ID alone. Would UUIDs fix the authorization bug? Why not?

<details>
<summary>Hint</summary>

Unpredictable IDs reduce guessing, not permission requirements. Every path
that reads or writes a resource still needs a trusted identity and ownership
condition.

</details>
<details>
<summary>Solution: src/auth.ts</summary>

```ts
import { createHash } from "node:crypto";
import type { IncomingMessage } from "node:http";
import { pool } from "./db.js";
import { HttpError } from "./http.js";

export function tokenHash(token: string) {
  return createHash("sha256").update(token).digest("hex");
}

export async function authenticate(req: IncomingMessage): Promise<string> {
  const header = req.headers.authorization;
  const match = header?.match(/^Bearer ([0-9a-f]{64})$/i);
  const token = match?.[1];
  if (!token) throw new HttpError(401, "UNAUTHENTICATED", "Valid bearer credential required");
  const result = await pool.query<{ user_id: string }>(
    "SELECT user_id FROM app_sessions WHERE token_hash = $1 AND expires_at > now()",
    [tokenHash(token)],
  );
  const user = result.rows[0];
  if (!user) throw new HttpError(401, "UNAUTHENTICATED", "Valid bearer credential required");
  return user.user_id;
}
```

</details>
<details>
<summary>Solution: scripts/issue-session.ts</summary>

```ts
import { randomBytes, randomUUID } from "node:crypto";
import { tokenHash } from "../src/auth.js";
import { pool, transaction } from "../src/db.js";

try {
  if (process.env.NODE_ENV === "production") {
    throw new Error("Local practice credential issuer must not run in production");
  }
  const label = process.argv[2]?.trim();
  if (!label || label.length > 100) throw new Error("Provide a 1-100 character practice label");
  const id = randomUUID();
  const token = randomBytes(32).toString("hex");
  await transaction(async (client) => {
    await client.query("INSERT INTO app_users (id, label) VALUES ($1, $2)", [id, label]);
    await client.query(
      `INSERT INTO app_sessions (token_hash, user_id, expires_at)
       VALUES ($1, $2, now() + interval '1 hour')`,
      [tokenHash(token), id],
    );
  });
  process.stdout.write(`${token}\n`);
} finally {
  await pool.end();
}
```

</details>

This local administrative script is **not a login endpoint**. Each invocation
creates a new practice user. It assumes you already control the local database.
There is deliberately no unauthenticated HTTP endpoint that issues credentials.
Only the issuer intentionally outputs a raw token; treat stdout as a secret.

In the terminal you will use for curl:

```bash
export TOKEN="$(npx tsx scripts/issue-session.ts 'Practice user A')"
```

Do not echo it into a screenshot, log, document, Git commit, or shared chat.
The token expires after one hour. Revoke a session by deleting its hash record
through trusted administration; requests using it then return 401.

**Why hash tokens but not passwords this way?** A 256-bit random token has
high entropy. Passwords are human-chosen and need a purpose-built slow password
hash such as Argon2id with appropriate parameters, not a fast SHA-256 digest.
Use a maintained identity library/provider for production login and recovery.

```mermaid
sequenceDiagram
    participant A as Local administrator
    participant D as Database
    participant C as Client
    participant S as API
    A->>D: Insert user and expiring token hash
    A-->>C: Raw token through trusted local channel
    C->>S: Bearer token on request
    S->>D: Look up hash and expiry
    D-->>S: Trusted user ID
    S->>D: Query task with user ID AND task ID
    D-->>S: Owned row or no row
```

### Debugging and interview answers

**Break it:** use an expired token or try sending `{ "ownerId": "another-id" }`.
**Answer:** expiry returns 401; owner selection is not an allowed input field.
Step 7 proves cross-owner list/read/update/delete restrictions.

1. **401 versus 403?**
   **Interview-ready answer:** "401 means valid authentication is missing;
   403 means the authenticated principal isn't allowed."
   **Example:** missing bearer token is 401 with a bearer challenge.
   **Senior follow-up:** this API uses 404 for another owner's task so it does
   not disclose whether that resource exists.
2. **JWT or server-side sessions?**
   **Interview-ready answer:** "Opaque sessions are easy to revoke with a
   database lookup. Signed JWTs can be verified without a session lookup but
   require expiry, issuer/audience checks, key rotation, and a revocation plan."
   **Example:** deleting our session hash revokes it immediately for later lookups.
   **Senior follow-up:** JWT payload encoding is not encryption.
3. **Does CORS protect this API?**
   **Interview-ready answer:** "CORS is a browser cross-origin access policy,
   not authentication or resource authorization."
   **Example:** curl can still call the API.
   **Senior follow-up:** allow specific browser origins where needed; don't
   blindly reflect origins with credentialed requests.
4. **Where should a browser keep a credential?**
   **Interview-ready answer:** "It depends on the client and threat model.
   Browser sessions often use Secure, HttpOnly, SameSite cookies plus an
   explicit CSRF strategy; JavaScript-readable storage exposes tokens to XSS."
   **Example:** this curl-only bearer exercise is not a browser storage recipe.
   **Senior follow-up:** cookie sessions need secure login, rotation, logout,
   expiry, origin checks, and recovery flows.

**Cost:** one indexed credential lookup per authenticated request here.
Caching identity introduces revocation/freshness trade-offs.
**Exit:** [ ] no raw token in database/logs; [ ] expiry; [ ] explain why IDs
aren't permissions. **Suggested commit:** `learn: separate identity and ownership`.

<a id="step-6"></a>
## Step 6 - Wire the complete API and trace real requests

**Time:** 2-3 hours. **Starting point:** Steps 1-5, applied migration, local credential.
**Goal:** exercise the full owner-scoped CRUD journey over HTTP.

[Previous](#step-5) | [Roadmap](#roadmap) | [Next](#step-7)

### 1. WHAT, WHY, HOW

**What:** connect the previously introduced modules through a small router.
**Why:** isolated helpers don't prove the authorization boundary is actually
used by every route.
**How:** keep process startup separate from `createApp()` so tests can run a
real server on a temporary port without launching another process.

**Objectives:** REST contracts, HTTP integration, useful logs, liveness versus
readiness, and graceful shutdown.
**Memory pattern:** "Route -> authenticate -> validate -> owner-scoped operation."

| Route | Request | Success | Important failures |
|---|---|---|---|
| `GET /healthz` | none | 200, process alive | not a dependency check |
| `GET /readyz` | none | 200, DB reachable | 503 dependency unavailable |
| `GET /tasks?limit=20&after=UUID` | bearer | 200 `{items,nextAfter}` | 401, 400 |
| `GET /tasks/:id` | bearer | 200 task | 401, 400 invalid UUID, 404 |
| `POST /tasks` | bearer, `{title}` | 201 task + Location | 401, 400, 413, 415 |
| `PATCH /tasks/:id` | bearer, `{title,done,version}` | 200 new version | 401, 400, 404, 409 |
| `DELETE /tasks/:id` | bearer, no body | 204, no body | 401, 400, 404 |

`PATCH` here is a **defined edit command**, requiring all three fields, not a
generic JSON Merge Patch implementation. POST is not idempotent: a retry can
create a second task. DELETE is idempotent in final resource state even though
the second response is 404 instead of 204.

```mermaid
flowchart TD
    Entry[HTTP request and server-generated request ID] --> Route[Match known route and method]
    Route --> Public[Public health or readiness]
    Route --> Auth[Resolve bearer identity]
    Auth --> Input[Validate ID, query or body]
    Input --> Model[Call owner-scoped data layer]
    Model --> DB[(PostgreSQL)]
    DB --> Reply[JSON or no-content response]
    Reply --> Log[Log request ID, route, status, duration]
```

### 2. Try the wiring yourself

Before expanding the solution, list every route that must authenticate.
Design a response for a stale version and for an unknown route. Explain why
readiness failures should not automatically trigger a process restart loop.

<details>
<summary>Hint</summary>

Set a request ID before routing. Use route templates in logs rather than raw
URLs, which might contain sensitive query parameters. Don't import the
process-starting file in tests.

</details>
<details>
<summary>Solution: src/app.ts</summary>

```ts
import { randomUUID } from "node:crypto";
import { createServer } from "node:http";
import { performance } from "node:perf_hooks";
import { authenticate } from "./auth.js";
import { pool } from "./db.js";
import { HttpError, readJson, reportError, send } from "./http.js";
import { createInput, pagination, taskId, updateInput } from "./input.js";
import { createTask, deleteTask, getTask, listTasks, updateTask } from "./tasks.js";

export function createApp() {
  const server = createServer((req, res) => {
    const requestId = randomUUID();
    const started = performance.now();
    let route = "unmatched";
    res.setHeader("X-Request-Id", requestId);
    res.once("finish", () => {
      console.log(JSON.stringify({
        event: "request_completed", requestId, route,
        method: req.method, status: res.statusCode,
        durationMs: Math.round(performance.now() - started),
      }));
    });
    res.once("close", () => {
      if (!res.writableFinished) {
        console.warn(JSON.stringify({ event: "request_aborted", requestId, route }));
      }
    });
    void (async () => {
      const url = new URL(req.url ?? "/", "http://localhost");
      if (url.pathname === "/healthz" && req.method === "GET") {
        route = "/healthz";
        send(res, 200, { status: "alive" });
        return;
      }
      if (url.pathname === "/readyz" && req.method === "GET") {
        route = "/readyz";
        try {
          await pool.query("SELECT 1");
        } catch {
          console.warn(JSON.stringify({ event: "readiness_failed", requestId }));
          throw new HttpError(503, "UNAVAILABLE", "Database unavailable");
        }
        send(res, 200, { status: "ready" });
        return;
      }
      const match = url.pathname.match(/^\/tasks\/([^/]+)$/);
      const collection = url.pathname === "/tasks";
      if (!collection && !match) throw new HttpError(404, "NOT_FOUND", "Route not found");
      route = collection ? "/tasks" : "/tasks/:id";
      const allowed = collection ? ["GET", "POST"] : ["GET", "PATCH", "DELETE"];
      if (!allowed.includes(req.method ?? "")) {
        res.setHeader("Allow", allowed.join(", "));
        throw new HttpError(405, "METHOD_NOT_ALLOWED", "Method not allowed");
      }
      const ownerId = await authenticate(req);
      if (collection && req.method === "GET") {
        const page = pagination(url.searchParams);
        send(res, 200, await listTasks(ownerId, page.limit, page.after));
        return;
      }
      if (url.search) throw new HttpError(400, "INVALID_QUERY", "Query parameters not supported here");
      if (collection && req.method === "POST") {
        const input = createInput(await readJson(req));
        const task = await createTask(ownerId, input.title);
        res.setHeader("Location", `/tasks/${task.id}`);
        send(res, 201, task);
        return;
      }
      const id = taskId(match?.[1] ?? "");
      if (req.method === "GET") {
        const task = await getTask(ownerId, id);
        if (!task) throw new HttpError(404, "NOT_FOUND", "Task not found");
        send(res, 200, task);
      } else if (req.method === "PATCH") {
        const input = updateInput(await readJson(req));
        send(res, 200, await updateTask(ownerId, id, input));
      } else {
        await deleteTask(ownerId, id);
        res.writeHead(204, { "Cache-Control": "no-store" });
        res.end();
      }
    })().catch((error: unknown) => {
      if (error instanceof HttpError && error.status === 401) {
        res.setHeader("WWW-Authenticate", "Bearer");
      }
      reportError(res, error);
    });
  });
  server.requestTimeout = 10_000;
  server.headersTimeout = 5_000;
  server.keepAliveTimeout = 5_000;
  server.setTimeout(15_000, (socket) => socket.destroy());
  return server;
}
```

</details>

Expected 4xx responses appear in completion logs too. Unexpected errors are
logged generically by the error boundary and correlated through the response
request ID/completion log. This is intentionally minimal telemetry, not a full
diagnostic pipeline; Step 8 discusses safe error classification and traces.

<details>
<summary>Solution: src/server.ts - replace the complete Step 2 startup file</summary>

```ts
import { createApp } from "./app.js";
import { pool } from "./db.js";

const portText = process.env.PORT ?? "3001";
const port = Number(portText);
if (!/^[1-9]\d*$/.test(portText) || port > 65_535) {
  throw new Error("PORT must be an integer from 1 to 65535");
}
const host = process.env.HOST ?? "127.0.0.1";
const server = createApp();
server.listen(port, host, () => {
  console.log(JSON.stringify({ event: "listening", host, port }));
});

let stopping = false;
function shutdown() {
  if (stopping) return;
  stopping = true;
  console.log(JSON.stringify({ event: "shutdown_started" }));
  const deadline = setTimeout(() => {
    console.error(JSON.stringify({ event: "shutdown_deadline_exceeded" }));
    server.closeAllConnections();
    process.exit(1);
  }, 10_000);
  deadline.unref();
  server.close((error) => {
    void (async () => {
      if (error) throw error;
      await pool.end();
      clearTimeout(deadline);
      console.log(JSON.stringify({ event: "shutdown_complete" }));
    })().catch(() => {
      console.error(JSON.stringify({ event: "shutdown_failed" }));
      process.exitCode = 1;
    });
  });
}
process.on("SIGTERM", shutdown);
process.on("SIGINT", shutdown);
```

</details>

`requestTimeout` bounds receiving the request, not the whole operation.
The socket timeout handles inactivity; SQL has its own statement timeout.
These controls are not a complete end-to-end deadline/cancellation system.
An HTTP disconnect does not automatically cancel an already-running SQL query.

### 3. Run a complete journey

With DATABASE_URL still set, run `npm run check` and `npm run dev`. In your
curl terminal, set DATABASE_URL and issue TOKEN as in Step 5, then:

```bash
curl -i http://127.0.0.1:3001/healthz
curl -i http://127.0.0.1:3001/readyz
curl -i http://127.0.0.1:3001/tasks
curl -i http://127.0.0.1:3001/tasks \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' -d '{"title":"Practice backend"}'
```

Expect 200, 200, 401 with `WWW-Authenticate: Bearer`, and 201 with a Location
header and version 1. Copy the returned UUID into the variable below:

```bash
export TASK_ID='paste-the-returned-task-uuid'
curl -i "http://127.0.0.1:3001/tasks/$TASK_ID" \
  -H "Authorization: Bearer $TOKEN"
curl -i "http://127.0.0.1:3001/tasks/$TASK_ID" \
  -X PATCH -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"title":"Practice SQL too","done":true,"version":1}'
# Repeat that PATCH unchanged: expect 409, not an overwrite.
curl -i 'http://127.0.0.1:3001/tasks?limit=1' \
  -H "Authorization: Bearer $TOKEN"
curl -i "http://127.0.0.1:3001/tasks/$TASK_ID" \
  -X DELETE -H "Authorization: Bearer $TOKEN"
```

Expect read 200, first edit 200/version 2, repeated edit 409, bounded list 200,
delete 204 with no body. A second delete returns 404.

```mermaid
sequenceDiagram
    participant C as Client
    participant A as API
    participant D as Database
    C->>A: POST tasks with bearer and title
    A->>D: Resolve session hash
    D-->>A: Owner ID
    A->>A: Validate JSON
    A->>D: BEGIN, insert task, insert event, COMMIT
    D-->>A: New task
    A-->>C: 201, Location, request ID
    A->>A: Log safe route, status, duration
```

### Debugging and interview answers

**Break it:** stop your learning database, not someone else's server. Health
still answers; readiness fails. **Answer:** being alive and being ready to
serve a dependency-backed request are different conditions. Restore the
database before testing other routes.

1. **What makes an API REST-like?**
   **Interview-ready answer:** "Resource-oriented URLs, meaningful method and
   status semantics, and a documented representation/interaction contract."
   **Example:** POST collection creates a resource and returns Location.
   **Senior follow-up:** REST is not just 'JSON over HTTP'; be precise about
   any practical shortcuts in your API.
2. **Why separate app creation from startup?**
   **Interview-ready answer:** "Tests need the same request handler without
   claiming a fixed port or registering process signal listeners."
   **Example:** tests call `createApp().listen(0)` for an OS-assigned port.
   **Senior follow-up:** dependency injection can isolate external systems,
   but real integration tests still matter.
3. **What should a request log contain?**
   **Interview-ready answer:** "A server-generated ID, safe route template,
   status, and duration, without secrets or request bodies."
   **Example:** `/tasks/:id` rather than a raw URL with possible tokens.
   **Senior follow-up:** use error categories, trace/span IDs, retention, and
   access controls; logs aren't metrics.
4. **How do you stop the process safely?**
   **Interview-ready answer:** "Stop accepting requests, drain in-flight work,
   close the database pool, and enforce a bounded shutdown deadline."
   **Example:** SIGTERM invokes `server.close` and then `pool.end`.
   **Senior follow-up:** coordinate load-balancer draining and worker jobs too.

**Cost:** each private request has a credential lookup plus operation-specific
SQL. HTTP and query durations are different measurements.
**Exit:** [ ] entire CRUD journey; [ ] 401/404/409; [ ] body limits; [ ] health
versus readiness; [ ] Ctrl+C clean shutdown.
**Suggested commit:** `learn: wire owner-scoped backend API`.

<a id="step-7"></a>
## Step 7 - Test the real boundaries, not only the happy path

**Time:** 3-4 hours. **Starting point:** Step 6.
**Goal:** run deterministic validation tests and real HTTP/PostgreSQL integration tests.

[Previous](#step-6) | [Roadmap](#roadmap) | [Next](#step-8)

### 1. WHAT, WHY, HOW

**What:** test pure validation separately from API/database integration.
**Why:** a mocked SQL function cannot prove owner scoping, database
constraints, actual HTTP status, or transaction rollback.
**How:** create two users with independent credentials, start the real app
on port zero, and execute requests against a dedicated test database.

**Objectives:** test isolation, negative cases, deterministic concurrency,
rollback proof, and cleanup ownership.
**Memory pattern:** "Own user works; anonymous fails; another user cannot."

```mermaid
flowchart TD
    Pure[Unknown input] --> Unit[Pure validation tests]
    A[Owner A credential] --> API[Real HTTP server]
    B[Owner B credential] --> API
    API --> DB[(Dedicated test database)]
    DB --> Assertions[Ownership, versions, constraints, rollback]
    Assertions --> Cleanup[Remove only test-created records and close resources]
```

### 2. Practice first and prepare a test database

Write a matrix for anonymous, owner, and different-owner access to list/read/
create/update/delete. Add malformed JSON, unknown fields, oversized bodies,
expiry, and two edits using the same version.

```bash
createdb backend_interview_test
export TEST_DATABASE_URL='postgresql://localhost/backend_interview_test'
psql "$TEST_DATABASE_URL" -v ON_ERROR_STOP=1 -f migrations/001-initial.sql
```

This must be a **separate disposable database**. The test refuses to run
without TEST_DATABASE_URL and performs no TRUNCATE, DROP, or broad deletion.
Never point it at production. Tests identify every fixture by a random UUID.

<details>
<summary>Hint</summary>

For a concurrency test, send two writes with the same expected version and
assert the statuses are one 200 and one 409. Do not rely on arbitrary sleeps
to guess which request wins.

</details>
<details>
<summary>Solution: test/input.test.ts</summary>

```ts
import assert from "node:assert/strict";
import { test } from "node:test";
import { createInput, pagination, taskId, updateInput } from "../src/input.js";

test("create validates type, shape, length and trimmed title", () => {
  assert.deepEqual(createInput({ title: "  Learn SQL  " }), { title: "Learn SQL" });
  for (const bad of [null, [], {}, { title: 4 }, { title: " " },
    { title: "x".repeat(201) }, { title: "ok", ownerId: "other" }]) {
    assert.throws(() => createInput(bad));
  }
});

test("edit requires boolean done and an expected version within database bounds", () => {
  assert.deepEqual(updateInput({ title: "x", done: false, version: 1 }),
    { title: "x", done: false, version: 1 });
  assert.throws(() => updateInput({ title: "x", done: "false", version: 1 }));
  assert.throws(() => updateInput({ title: "x", done: false, version: 0 }));
  assert.throws(() => updateInput({ title: "x", done: false, version: 1.5 }));
  assert.throws(() => updateInput({ title: "x", done: false, version: 2_147_483_648 }));
});

test("pagination is bounded and rejects ambiguous or invalid parameters", () => {
  assert.deepEqual(pagination(new URLSearchParams()), { limit: 20, after: null });
  for (const query of ["limit=0", "limit=101", "limit=1.5", "limit=2&limit=3",
    "ownerId=other", "after=", "after=not-a-uuid"]) {
    assert.throws(() => pagination(new URLSearchParams(query)));
  }
  assert.throws(() => taskId("' OR true --"));
});
```

</details>
<details>
<summary>Solution: test/api.test.ts</summary>

```ts
import assert from "node:assert/strict";
import { randomBytes, randomUUID } from "node:crypto";
import { once } from "node:events";
import { after, before, test } from "node:test";

if (!process.env.TEST_DATABASE_URL) throw new Error("Dedicated TEST_DATABASE_URL is required");
process.env.DATABASE_URL = process.env.TEST_DATABASE_URL;
const { pool, transaction } = await import("../src/db.js");
const { createApp } = await import("../src/app.js");
const { tokenHash } = await import("../src/auth.js");

const server = createApp();
const ownerA = randomUUID();
const ownerB = randomUUID();
const tokenA = randomBytes(32).toString("hex");
const tokenB = randomBytes(32).toString("hex");
let base = "";
type TaskBody = { id: string; title: string; done: boolean; version: number };
type PageBody = { items: TaskBody[]; nextAfter: string | null };

function request(path: string, token?: string, method = "GET", body?: unknown) {
  return fetch(`${base}${path}`, {
    method,
    headers: {
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...(body === undefined ? {} : { "Content-Type": "application/json" }),
    },
    ...(body === undefined ? {} : { body: JSON.stringify(body) }),
  });
}

async function newTask(title = "API practice"): Promise<TaskBody> {
  const response = await request("/tasks", tokenA, "POST", { title });
  assert.equal(response.status, 201);
  const task = await response.json() as TaskBody;
  assert.equal(response.headers.get("location"), `/tasks/${task.id}`);
  assert(response.headers.get("x-request-id"));
  return task;
}

before(async () => {
  await transaction(async (client) => {
    const fixtures: [string, string, string][] = [
      [ownerA, "Test A", tokenA], [ownerB, "Test B", tokenB],
    ];
    for (const [id, label, token] of fixtures) {
      await client.query("INSERT INTO app_users (id, label) VALUES ($1, $2)", [id, label]);
      await client.query(
        `INSERT INTO app_sessions (token_hash, user_id, expires_at)
         VALUES ($1, $2, now() + interval '1 hour')`,
        [tokenHash(token), id],
      );
    }
  });
  server.listen(0, "127.0.0.1");
  await once(server, "listening");
  const address = server.address();
  if (!address || typeof address === "string") throw new Error("Expected TCP address");
  base = `http://127.0.0.1:${address.port}`;
});

after(async () => {
  try {
    if (server.listening) {
      await new Promise<void>((resolve, reject) => {
        server.close((error) => error ? reject(error) : resolve());
        server.closeIdleConnections();
      });
    }
    await transaction(async (client) => {
      await client.query("DELETE FROM tasks WHERE owner_id = ANY($1::uuid[])", [[ownerA, ownerB]]);
      await client.query("DELETE FROM app_sessions WHERE user_id = ANY($1::uuid[])", [[ownerA, ownerB]]);
      await client.query("DELETE FROM app_users WHERE id = ANY($1::uuid[])", [[ownerA, ownerB]]);
    });
  } finally {
    await pool.end();
  }
});

test("health/readiness work and every private operation requires authentication", async () => {
  assert.equal((await request("/healthz")).status, 200);
  assert.equal((await request("/readyz")).status, 200);
  const id = randomUUID();
  for (const [path, method] of [
    ["/tasks", "GET"], ["/tasks", "POST"], [`/tasks/${id}`, "GET"],
    [`/tasks/${id}`, "PATCH"], [`/tasks/${id}`, "DELETE"],
  ] as const) {
    const response = await request(path, undefined, method);
    assert.equal(response.status, 401);
    assert.equal(response.headers.get("www-authenticate"), "Bearer");
  }
});

test("create/read/edit/delete contract and explicit missing responses", async () => {
  const task = await newTask("  Contract task  ");
  assert.equal(task.title, "Contract task");
  assert.equal(task.version, 1);
  assert.equal((await request(`/tasks/${task.id}`, tokenA)).status, 200);
  const response = await request(`/tasks/${task.id}`, tokenA, "PATCH",
    { title: "Edited", done: true, version: 1 });
  assert.equal(response.status, 200);
  const edited = await response.json() as TaskBody;
  assert.equal(edited.version, 2);
  assert.equal(edited.done, true);
  const deleted = await request(`/tasks/${task.id}`, tokenA, "DELETE");
  assert.equal(deleted.status, 204);
  assert.equal(await deleted.text(), "");
  assert.equal((await request(`/tasks/${task.id}`, tokenA)).status, 404);
  assert.equal((await request(`/tasks/${task.id}`, tokenA, "DELETE")).status, 404);
});

test("another user cannot list, read, edit or delete the owner's task", async () => {
  const task = await newTask("Private to A");
  const listed = await request("/tasks", tokenB);
  assert.equal(listed.status, 200);
  assert.deepEqual((await listed.json() as PageBody).items, []);
  assert.equal((await request(`/tasks/${task.id}`, tokenB)).status, 404);
  assert.equal((await request(`/tasks/${task.id}`, tokenB, "PATCH",
    { title: "Stolen", done: true, version: 1 })).status, 404);
  assert.equal((await request(`/tasks/${task.id}`, tokenB, "DELETE")).status, 404);
  assert.equal((await request(`/tasks/${task.id}`, tokenA)).status, 200);
  assert.equal((await request("/tasks", tokenB, "POST",
    { title: "x", ownerId: ownerA })).status, 400);
});

test("invalid inputs, media type, malformed JSON, body size, IDs and methods are explicit", async () => {
  for (const body of [null, [], { title: 5 }, { title: " " }, { title: "x".repeat(201) }]) {
    assert.equal((await request("/tasks", tokenA, "POST", body)).status, 400);
  }
  const headers = { Authorization: `Bearer ${tokenA}`, "Content-Type": "application/json" };
  const malformed = await fetch(`${base}/tasks`, { method: "POST", headers, body: "{" });
  assert.equal(malformed.status, 400);
  const unsupported = await fetch(`${base}/tasks`, {
    method: "POST", headers: { Authorization: `Bearer ${tokenA}` }, body: "hello",
  });
  assert.equal(unsupported.status, 415);
  const large = await request("/tasks", tokenA, "POST", { title: "x".repeat(20_000) });
  assert.equal(large.status, 413);
  assert.equal((await request("/tasks/bad-id", tokenA)).status, 400);
  assert.equal((await request("/tasks?limit=101", tokenA)).status, 400);
  const wrongMethod = await request("/tasks", tokenA, "PUT");
  assert.equal(wrongMethod.status, 405);
  assert.equal(wrongMethod.headers.get("allow"), "GET, POST");
});

test("parameters preserve SQL-looking text as data", async () => {
  const literal = "Robert'); DROP TABLE tasks; --";
  const task = await newTask(literal);
  const response = await request(`/tasks/${task.id}`, tokenA);
  assert.equal((await response.json() as TaskBody).title, literal);
  assert.equal((await request("/tasks", tokenA)).status, 200);
});

test("cursor pages have bounded size and don't duplicate existing rows", async () => {
  await newTask("Page one");
  await newTask("Page two");
  const seen = new Set<string>();
  let afterId: string | null = null;
  do {
    const suffix: string = afterId ? `&after=${afterId}` : "";
    const response = await request(`/tasks?limit=1${suffix}`, tokenA);
    assert.equal(response.status, 200);
    const page = await response.json() as PageBody;
    assert(page.items.length <= 1);
    for (const task of page.items) {
      assert(!seen.has(task.id), "Cursor must advance");
      seen.add(task.id);
    }
    afterId = page.nextAfter;
  } while (afterId !== null);
  assert(seen.size >= 2);
});

test("two parallel edits using the same version yield one success and one conflict", async () => {
  const task = await newTask("Shared edit");
  const responses = await Promise.all(["First", "Second"].map((title) =>
    request(`/tasks/${task.id}`, tokenA, "PATCH", { title, done: true, version: 1 }),
  ));
  assert.deepEqual(responses.map((response) => response.status).sort(), [200, 409]);
  const current = await request(`/tasks/${task.id}`, tokenA);
  assert.equal((await current.json() as TaskBody).version, 2);
  await pool.query("UPDATE tasks SET version = $1 WHERE owner_id = $2 AND id = $3",
    [2_147_483_647, ownerA, task.id]);
  const exhausted = await request(`/tasks/${task.id}`, tokenA, "PATCH",
    { title: "No overflow", done: true, version: 2_147_483_647 });
  assert.equal(exhausted.status, 409);
  assert.equal((await exhausted.json() as { error: { code: string } }).error.code, "VERSION_LIMIT");
});

test("a failed second write rolls back the first write on the same connection", async () => {
  const id = randomUUID();
  await assert.rejects(transaction(async (client) => {
    await client.query("INSERT INTO tasks (id, owner_id, title) VALUES ($1, $2, $3)",
      [id, ownerA, "Must roll back"]);
    await client.query("INSERT INTO task_creation_events (task_id, owner_id) VALUES ($1, $2)",
      [id, randomUUID()]);
  }));
  const result = await pool.query("SELECT id FROM tasks WHERE id = $1 AND owner_id = $2", [id, ownerA]);
  assert.equal(result.rowCount, 0);
});

test("expired and revoked credentials fail", async () => {
  const token = randomBytes(32).toString("hex");
  const hash = tokenHash(token);
  await pool.query(
    `INSERT INTO app_sessions (token_hash, user_id, expires_at)
     VALUES ($1, $2, now() - interval '1 second')`, [hash, ownerA],
  );
  assert.equal((await request("/tasks", token)).status, 401);
  await pool.query("UPDATE app_sessions SET expires_at = now() + interval '1 hour' WHERE token_hash = $1", [hash]);
  assert.equal((await request("/tasks", token)).status, 200);
  await pool.query("DELETE FROM app_sessions WHERE token_hash = $1", [hash]);
  assert.equal((await request("/tasks", token)).status, 401);
});
```

</details>

The test uses typed assertions for responses from **our controlled test
server**, not as a substitute for validating untrusted production JSON.

### 3. Run and deliberately regress it

```bash
npm run check
npm run test:unit
npm run test:api
```

Expect **3 unit tests and 9 integration tests**. The API tests use real HTTP,
real constraints, and real transactions, not an in-memory SQL imitation.
Their generated fixtures are deleted after the test and the pool is closed.
You do not need the separate dev server running.

**Red/green exercise:** remove the expected-version predicate from the UPDATE
in Step 4 **and its unused fifth parameter**, run the parallel-edit test, and
observe the failure. Restore both; the test must pass again. Removing only
the SQL predicate while still passing five parameters would cause a binding
error, which is not the intended lost-update demonstration.

```mermaid
sequenceDiagram
    participant T as Integration test
    participant A as Actual API
    participant D as Isolated PostgreSQL
    T->>A: Two PATCH requests, same owner and version
    A->>D: Two conditional UPDATE statements
    D-->>A: One row updated, one condition no longer matches
    A-->>T: Statuses 200 and 409
    T->>D: Read final version
    D-->>T: Version 2
    T->>T: Assert no silent overwrite
```

### Debugging and interview answers

**Scenario:** tests pass only on your machine, or only in one order.
**Investigate:** environment variables, migration version, shared fixture IDs,
parallel tests sharing state, leaked connections, and assumptions about row
ordering. Do not "fix" nondeterminism by adding sleeps.

1. **Unit versus integration tests?**
   **Interview-ready answer:** "Unit tests isolate pure logic; integration
   tests verify real boundaries working together."
   **Example:** input type checks versus actual owner-scoped HTTP/SQL.
   **Senior follow-up:** mocks can hide query and transaction mistakes.
2. **What authorization tests matter?**
   **Interview-ready answer:** "Anonymous denial, owner success, and another
   user's denial for every resource operation."
   **Example:** user B can't edit A's UUID even when they know it.
   **Senior follow-up:** add tenant/role combinations if the product has them.
3. **How do you test transactions?**
   **Interview-ready answer:** "Force a later statement to fail, then read
   from the database and prove earlier writes weren't committed."
   **Example:** invalid creation-event owner rolls back the inserted task.
   **Senior follow-up:** separately test commit uncertainty and retry safety.
4. **Do passing tests prove production readiness?**
   **Interview-ready answer:** "No. They prove selected behaviors under tested
   conditions; deployment, recovery, load, and identity integration need more."
   **Example:** these tests don't verify a production TLS proxy or OAuth callback.
   **Senior follow-up:** use risk-based coverage, not just a percentage target.

**Cost:** integration tests need a real migrated database and are slower than
pure tests. Keep fixtures isolated and small.
**Exit:** [ ] 12 tests; [ ] red/green concurrency test; [ ] cross-owner denial;
[ ] rollback proof. **Suggested commit:** `test: cover backend trust boundaries`.

<a id="step-8"></a>
## Step 8 - Production basics, deep dives, and independent mocks

**Time:** 3-4 hours, then repeated 45-minute mocks.
**Starting point:** Steps 1-7 pass locally.
**Goal:** explain the gap between a correct learning API and an operable,
securely deployed service; build one feature independently.

[Previous](#step-7) | [Roadmap](#roadmap) | [Next: review checklist](#final-checklist)

### 1. WHAT, WHY, HOW

**What:** shipping includes identity integration, deployment, observability,
backups/recovery, and measured capacity.
**Why:** "it runs locally" says nothing about safe secret delivery, database
access, overload, or recovery after a failed release.
**How:** keep one service first; establish release gates and a rollback story.
Add infrastructure only for an observed requirement.

**Objectives:** distinguish errors/latency/throughput, bound retry amplification,
understand cache/job/idempotency trade-offs, and explain an end-to-end request.
**Memory pattern:** "Make it correct, observable, recoverable; then measure and scale."

```mermaid
flowchart TD
    Change[Reviewed change] --> CI[Clean install, typecheck, unit and integration tests]
    CI --> Build[Build immutable artifact]
    Build --> DB[Review and apply compatible migration]
    DB --> Stage[Deploy and verify staging]
    Stage --> Release[Release behind HTTPS and health checks]
    Release --> Observe[Watch errors, latency, traffic and saturation]
    Observe --> Decision{Healthy?}
    Decision -->|yes| Continue[Continue rollout]
    Decision -->|no| Recover[Stop rollout and execute recovery plan]
```

### 2. Try first: write your release plan

On paper, explain how to deploy this API without committing DATABASE_URL.
Then simulate a database outage, a duplicate POST after a timeout, and a
failed schema migration. Which are safe to retry automatically?

<details>
<summary>Hint: don't treat retries as free</summary>

A timeout can mean "the server committed but the client never received the
response." Retrying a POST can duplicate work. Retrying every failure can
overload a struggling dependency. Decide from operation semantics.

</details>
<details>
<summary>Solution outline: release and recovery checklist</summary>

1. Use a clean Node 24 runtime and the committed dependency lockfile.
2. Run checks with an isolated migrated test database, not production.
3. Compile; deploy the built JavaScript with runtime dependencies. The emitted
   server entry is `dist/src/server.js`, not `dist/server.js`.
4. Configure DATABASE_URL through the platform's secret mechanism. Use a
   least-privilege runtime database role; use a separate migration role.
5. Configure verified database TLS as required by the provider. Never disable
   certificate verification to hide a misconfigured connection.
6. Put public traffic behind HTTPS with bounded request/header sizes and
   timeouts. Set HOST explicitly for the platform; loopback is the safe local
   default. Don't expose the database publicly without an access design.
7. Integrate real login using a maintained identity library/provider. Implement
   verified identity establishment, session rotation/revocation, expiry,
   logout, recovery, and a browser CSRF/XSS strategy where applicable.
   Never deploy the local credential-issuer script as a public login service.
8. Apply backward-compatible migrations once using a deployment job. Do not
   let every replica race to apply schema changes at startup.
9. Verify health, readiness, authorization, write/read persistence, and
   shutdown in staging before production. A readiness SELECT 1 does not prove
   that the expected schema version or every dependency is healthy.
10. Remove a failing replica from traffic; drain connections before shutdown.
    Roll back application artifacts only when the schema remains compatible.
11. Back up data and test restoration. A backup that has never been restored
    is not a verified recovery plan.
12. Record who deploys, rollback triggers, recovery time expectations, and
    which alerts reach a responsible person.

</details>

### 3. Commands and expected observations

From your practice app with the appropriate environment variables:

```bash
npm ci
npm run check
npm run test:unit
npm run test:api
npm run build
NODE_ENV=production npm start
```

These are local release-rehearsal commands, **not an automatic cloud deploy**.
The production-mode process still needs DATABASE_URL set and a migrated
database. In another terminal call `/healthz`, `/readyz`, and the protected API
with a valid local test credential. Stop with Ctrl+C and expect
`shutdown_started` then `shutdown_complete`. Confirm the process exits.

Before deploying remotely, choose and verify a hosting platform's current
Node runtime, port binding, network, TLS, secret, and shutdown requirements.
No cloud account, purchase, or production resource is created by this guide.

### 4. Measure the right things

| Signal | Beginner explanation | Concrete question |
|---|---|---|
| Latency p50/p95/p99 | Typical and slow-tail response times | Are a few users waiting much longer? |
| Throughput | Completed operations per unit time | How much useful work do we complete? |
| Error rate | Failed requests, separated by cause | Is a database outage driving 5xx? |
| Event-loop delay | How late scheduled JS work runs | Is synchronous CPU work blocking unrelated requests? |
| Pool wait/active connections | How much work waits for a DB slot | Did replicas exhaust database capacity? |
| Query duration/plan | Time and work in a SQL operation | Is a full scan or lock wait dominating? |
| Saturation | How close CPU, memory, I/O, queues are to capacity | Where does overload first accumulate? |

Benchmark only a service and database you control. Start with one client,
warm up, use a representative dataset and query mix, and increase concurrency
gradually. Record hardware, build mode, dataset, and load shape. Do not invent
latency improvements or a universal requests-per-second target.

Our completion logs are a starting point. Production diagnostics should add
safe error categories and correlated traces without raw SQL parameters,
credentials, or personal data. Alert on user impact, not every isolated log.
Metrics answer "how much/how often"; logs and traces help answer "why/where".

```mermaid
sequenceDiagram
    participant C as Client
    participant E as HTTPS edge
    participant A as API
    participant D as Database
    participant O as Observability
    C->>E: Authenticated request
    E->>A: Allowed request within size and time limits
    A->>D: Credential lookup and owned operation
    D-->>A: Result or classified failure
    A-->>E: Response with request ID
    E-->>C: Response
    A->>O: Safe duration, status and dependency signals
    Note over A,D: A timed-out client does not prove the write failed
```

### 5. High-value deep-dive interview questions

These are useful practice questions, not a claim that every interviewer asks
them. Answers are phrased so you can speak them aloud.

1. **What happens when I call your create-task endpoint?**
   **Interview-ready answer:** "The HTTP server assigns a request ID and
   matches a route. I resolve an unexpired credential to a user, validate a
   bounded JSON body, and insert a task and creation event on one connection
   inside a transaction. Then I return 201 with Location and log safe timing."
   **Example:** the owner comes from the session lookup, never request JSON.
   **Senior follow-up:** discuss deadlines, commit uncertainty, and pool waits.

2. **How do you prevent duplicate creates after a retry?**
   **Interview-ready answer:** "This learning API does not prevent duplicate
   POSTs. For retry-safe creation, I'd define an idempotency-key contract and
   atomically record the key, request fingerprint, and result with the write."
   **Example:** scope uniqueness to `(owner_id, key)` and reject reuse with a
   different payload; concurrent requests must compete on a database constraint,
   not a check-then-insert in memory.
   **Senior follow-up:** define in-progress behavior, retention/expiry, result
   replay, ambiguous commits, and external side effects. HTTP method names alone
   don't implement exactly-once business behavior.

3. **When would you add Redis or another cache?**
   **Interview-ready answer:** "After measuring a repeated expensive read
   that can tolerate a defined freshness policy. I'd first check query shape,
   indexes, and payload size."
   **Example:** cache-aside can check a user-scoped key, read the database on a
   miss, and cache with a bounded TTL; invalidate or version after a write.
   **Senior follow-up:** user A and B must never share private cache entries.
   A racing reader can refill stale data after invalidation; discuss versioned
   keys, consistency requirements, stampedes, and cache outage behavior.

4. **How do queues improve reliability?**
   **Interview-ready answer:** "They move suitable slow work out of a request
   and let workers retry it. Delivery can repeat, so handlers must tolerate
   duplicates."
   **Example:** send a task notification asynchronously, not while holding a
   database transaction open.
   **Senior follow-up:** a transactional outbox records the work with the
   business change; delivery and consumer processing still need idempotency,
   bounded retries, backoff/jitter, and failed-job handling. An in-process timer
   is not a durable queue.

5. **How would you rate-limit the API?**
   **Interview-ready answer:** "Choose a policy by endpoint and principal,
   enforce a bounded counter/token operation, and return 429 when appropriate."
   **Example:** use a trusted user ID for private operations and carefully
   derived network identity for unauthenticated entry points.
   **Senior follow-up:** per-process memory counters don't enforce a global
   quota across replicas. Use an atomic shared implementation if a global
   limit is required; don't trust arbitrary X-Forwarded-For headers.

6. **When can you retry an operation?**
   **Interview-ready answer:** "When the failure is transient, the operation
   is safe to repeat or protected by an idempotency contract, and the total
   retry budget is bounded."
   **Example:** a serialization failure can require replaying the **whole**
   transaction, not just its last statement.
   **Senior follow-up:** use exponential backoff and jitter; avoid retries at
   every layer multiplying load. External payment/email calls need their own
   safety contract; don't automatically retry validation or permission errors.

7. **How do you diagnose a slow endpoint?**
   **Interview-ready answer:** "First reproduce the actual slow path and split
   time across queueing, application CPU, database pool wait, query/lock work,
   and external I/O. Then change the measured bottleneck."
   **Example:** a fast indexed query can still wait behind an exhausted pool.
   **Senior follow-up:** watch p95/p99 and saturation at increasing concurrency,
   not just one average or a faster laptop run.

8. **Would you start with microservices?**
   **Interview-ready answer:** "No, not for this product. A modular service
   is easier to test, deploy, and keep transactionally correct."
   **Example:** auth, task logic, and SQL are modules in one process here.
   **Senior follow-up:** split when ownership, deployment independence, or
   measured scaling needs justify distributed failure modes and observability.

9. **How would you add file uploads or webhooks safely?**
   **Interview-ready answer:** "Treat them as separate untrusted boundaries
   with strict size/type limits, verified authority, and explicit retry policy."
   **Example:** a webhook needs signature verification over the required raw
   payload bytes, replay controls, and duplicate-event handling; parsing and
   reserializing JSON can break signature verification.
   **Senior follow-up:** uploads need storage authorization, safe naming,
   malware/content handling as required, and no arbitrary server-side URL
   fetch. SSRF and path traversal aren't fixed by TypeScript.

10. **How would you prevent an N+1 query problem?**
    **Interview-ready answer:** "Look for one list query followed by a query
    per row; batch or join related reads while preserving ownership conditions."
    **Example:** fetch task owners with one bounded join, not 100 separate lookups.
    **Senior follow-up:** joins can multiply rows; measure payload shape, avoid
    unbounded aggregates, and paginate the intended parent entity correctly.

11. **Can database replicas or a load balancer fix every performance problem?**
    **Interview-ready answer:** "No. A load balancer distributes requests;
    replicas can serve some reads but may lag. Neither fixes a hot lock,
    inefficient query, or incorrect authorization."
    **Example:** reading immediately after a write from a lagging replica can
    appear to lose the new task.
    **Senior follow-up:** define read-your-write behavior, connection budgets,
    failure routing, and whether state such as sessions is shared.

12. **What is missing from this lab before a public launch?**
    **Interview-ready answer:** "A real identity-establishment flow, deployment
    and TLS verification, abuse controls, operational telemetry, migration and
    restore rehearsals, and product-specific requirements."
    **Example:** the local CLI credential issuer isn't end-user login.
    **Senior follow-up:** distinguish a teaching implementation from an audited,
    operated production service; don't claim it is production-ready just
    because local tests pass.

### 6. Independent interview build - 45 minutes

Choose **one**, without looking at the solution:

- **A: validation endpoint.** Implement POST JSON with a length/type contract,
  bounded body, error shape, and unit plus HTTP tests.
- **B: owner-scoped tasks.** Given a verified identity function and database,
  implement list/read with bounded pagination and a negative ownership test.
- **C: concurrency.** Given an existing task table, implement an expected-
  version edit and prove two simultaneous edits cannot silently overwrite.

Suggested timeline: 5 min requirements, 5 min contract/diagram, 20 min build,
10 min tests, 5 min explain trade-offs. Practice clarifying requirements aloud:
"Do edits require a version? Should unavailable tasks return 404? What order
does pagination promise? Is a total count required?"

<details>
<summary>Solution outline - open only after your attempt</summary>

1. State the observable contract, success response, and failure responses.
2. Choose the smallest state/storage model. Don't invent another service.
3. Accept `unknown` input and validate at the boundary.
4. Derive identity through verification; pass it to owner-scoped SQL.
5. Keep user values in parameters and impose bounded results/time.
6. Make the concurrency condition part of the write.
7. Test a valid request, invalid request, and the most important denial/race.
8. Explain one limitation honestly and name the next measurement/check.

</details>

**Scoring rubric:** 0 missing, 1 partial, 2 clear and working in each area:
contract, validation/errors, data/ownership, tests, and communication. A strong
practice result is 8/10 with no critical correctness omission; this is a
coaching rubric, not a hiring cutoff.

### Debugging exercise

**Scenario:** a client times out during POST and retries; two tasks appear.
Is the event loop, SQL transaction, or client necessarily broken?

**Answer:** neither a transaction nor a timeout establishes an idempotent
request contract. The first request may have committed before its response
was lost. Reproduce the response-loss scenario, define a retry/idempotency
policy, and test that policy. Do not "fix" it with an in-memory global flag.

**Cost:** replicas multiply database connections; caches add invalidation
complexity; queues add delivery state; retries amplify load. Every component
must earn its operational cost.
**Exit:** [ ] complete one independent mock; [ ] explain a request end to end;
[ ] distinguish implemented behavior from production follow-ons;
[ ] articulate a recovery and measurement plan.
**Suggested commit:** `docs: record backend release rehearsal and mock review`.

<a id="final-checklist"></a>
## Final recall checklist

- [ ] Explain the event loop, promise continuations, CPU blocking, and bounded concurrency.
- [ ] Define HTTP methods/status codes and stable JSON success/error contracts.
- [ ] Validate untrusted input at runtime; bound bodies, results, and time.
- [ ] Use SQL parameters, primary/foreign keys, and database constraints.
- [ ] Explain why an index matches a query and how to measure its plan.
- [ ] Explain migrations, transaction connections, rollback, and isolation.
- [ ] Demonstrate owner-scoped create/list/read/edit/delete behavior.
- [ ] Distinguish authentication, authorization, CORS, CSRF, XSS, and token secrecy.
- [ ] Demonstrate a lost-update test and a rollback test against PostgreSQL.
- [ ] Explain cursor ordering and concurrent-insert limitations.
- [ ] Explain POST retry risk, idempotency keys, cache invalidation, and job duplicates.
- [ ] Build/test/start from a clean install; verify readiness and graceful shutdown.
- [ ] Explain logs versus metrics/traces, p95/p99, pool saturation, backups, and restore.
- [ ] Rebuild one feature without copying and defend one trade-off aloud.

### Reusable patterns to recall

| Pattern | Where it applies | What to remember |
|---|---|---|
| Runtime boundary | HTTP, webhook, queue consumer | `unknown -> validate -> typed command` |
| Parameterized query | Any user-controlled SQL values | SQL syntax and values stay separate |
| Owned operation | Read, update, delete, tenant resources | `WHERE owner_id = trustedUser AND id = resource` |
| Optimistic edit | Task editor, profile update | `WHERE version = expected`, then increment |
| Transaction | Multiple writes sharing one DB | Same client, BEGIN, COMMIT/ROLLBACK, finally release |
| Cursor pagination | Bounded ordered lists | Match predicate, order, cursor and index |
| Request lifecycle | Every HTTP route | Correlation ID, safe status/timing log, explicit errors |
| Negative matrix | Private CRUD and role/tenant logic | Anonymous, owner, other owner |

## Optional follow-on track - not prerequisites for this guide

After you can rebuild the core API, follow the repository's
[optional infrastructure roadmap](../docs/APP_BUILD_ROADMAP.md#optional-infrastructure-and-scaling-track):
Docker, CI/CD, query plans, pool sizing, caching, load testing, observability,
load balancing, and finally Kubernetes if justified.

For interview architecture walkthroughs, see the
[system-design notes](../lessons/system-design/README.md), especially the rate
limiter, URL shortener, feed, and chat designs. Connect their scale trade-offs
to the concrete request, identity, persistence, and concurrency foundations here.

## What was verified for this recipe

The runnable snippets were extracted into an isolated practice project and
checked with Node.js 24 and PostgreSQL 18:

- Type-check and JavaScript compilation.
- Three pure validation tests and nine real HTTP/PostgreSQL integration tests.
- Deliberate removal of the version predicate: the concurrency test failed
  with two successful edits; restoring it made the suite pass.
- Initial HTTP example, local credential issuance, compiled API CRUD, and
  persistence across independent database connections.
- Database-outage behavior: liveness 200 and readiness 503; graceful SIGTERM exit.
- Local rendering of all 17 Mermaid diagrams, document structure, and local links.

These checks do not certify every PostgreSQL version or a public production
deployment. Real identity-provider integration, cloud networking/TLS, backup
restoration, and representative load testing remain deployment-specific work.

## Official references

- [Node.js event-loop work and blocking](https://nodejs.org/en/learn/asynchronous-work/dont-block-the-event-loop)
- [Node.js HTTP API and timeouts](https://nodejs.org/api/http.html)
- [Node.js test runner](https://nodejs.org/api/test.html)
- [TypeScript NodeNext modules](https://www.typescriptlang.org/docs/handbook/modules/reference.html#node16-node18-node20-nodenext)
- [node-postgres parameterized queries](https://node-postgres.com/features/queries)
- [node-postgres pooling](https://node-postgres.com/features/pooling)
- [node-postgres transactions](https://node-postgres.com/features/transactions)
- [PostgreSQL constraints](https://www.postgresql.org/docs/current/ddl-constraints.html)
- [PostgreSQL transaction isolation](https://www.postgresql.org/docs/current/transaction-iso.html)
- [PostgreSQL EXPLAIN](https://www.postgresql.org/docs/current/using-explain.html)
- [OWASP session management](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html)
- [OWASP authorization](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html)
- [OWASP REST guidance](https://cheatsheetseries.owasp.org/cheatsheets/REST_Security_Cheat_Sheet.html)

Recheck official docs when changing major runtime/library versions or deploying
to a platform; the versioned recipe here is intentionally a small teaching stack.
