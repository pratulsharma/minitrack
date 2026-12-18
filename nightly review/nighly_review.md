# Nightly review

**When:** 9:00 pm each night  
**How:** read the short line → look away → say it in your own words. If it will
not come back, click **Full notes** and reread only that section. Do not reread
the whole long document.

Full notes:

- [system-design-concepts.md](../lessons/system-design/system-design-concepts.md)
- [TypeScript primer](../docs/TYPESCRIPT_PRIMER.md)
- [PATCH route](../frontend/app/api/tasks/[id]/route.ts)
- [tasks.ts](../frontend/app/lib/tasks.ts)
- [DSA practice](../dsa-python/B75/pratctice1.py)

---

## 2026-12-12 (Friday)

Learned: API gateway vs load balancer; identity (API key vs JWT, one
credential); Redis quota; TypeScript `:` / `<>` / `params`; `throw` vs
`console.error`; sliding window with **k distinct integers**.

Memory hook (try this first, then cover it):

```text
Gateway = who + should we?
Load balancer = which server?
Redis = how many left?
Postgres = the real write
```

### 1. API gateway vs load balancer

**Short:** Load balancer answers “which healthy app server?” API gateway answers
“should this request enter, and who is it?” Gateway = policy. Load balancer =
spreading. You can put the client on the load balancer; then 429s still cost app
CPU.

**Recall prompt:** What does each box do? Can the client skip the gateway?

- [Full: what each box does](../lessons/system-design/system-design-concepts.md#11-what-each-box-does)
- [Full: client → load balancer directly](../lessons/system-design/system-design-concepts.md#12-can-the-client-talk-to-the-load-balancer-directly)
- [Full: why a gateway for rate limits](../lessons/system-design/system-design-concepts.md#13-why-a-gateway-helps-a-rate-limiter)
- [Interview Q1–Q2](../lessons/system-design/system-design-concepts.md#5-interview-qa)

### 2. How the gateway knows the user

**Short:** The client sends a **credential** (API key or JWT), not a trusted
user id. Gateway verifies it, then takes `user:123`. Endpoint comes from method
+ path. Bad token → **401**. Over quota → **429**. IP is a weak identity.

**Recall prompt:** Why is `X-User-Id: 42` not enough? JWT vs API key?

- [Full: do not trust a user-id header](../lessons/system-design/system-design-concepts.md#21-do-not-trust-a-user-id-header)
- [Full: API key](../lessons/system-design/system-design-concepts.md#22-api-key)
- [Full: JWT](../lessons/system-design/system-design-concepts.md#23-login-token-jwt)
- [Full: IP fallback](../lessons/system-design/system-design-concepts.md#25-ip-as-a-weak-fallback)
- [Interview Q3](../lessons/system-design/system-design-concepts.md#q3-how-does-the-gateway-know-the-user-for-a-per-user-quota)
- [Concept cards](../lessons/system-design/system-design-concepts.md#concept-cards-what--why--how--where)

### 3. Where the rate-limit counter lives

**Short:** Live bucket (`tokens`, `last_refill`) sits in **Redis**, shared and
atomic. Postgres is for the product write **after** allow. Local memory on each
app would multiply the quota. Redis down → **503** (or fail open), not a fake
429.

**Recall prompt:** Why not Postgres? Why not a counter in each app? 429 vs 503?

- [Full: policy vs bucket](../lessons/system-design/system-design-concepts.md#31-policy-vs-bucket)
- [Full: why Redis, not Postgres](../lessons/system-design/system-design-concepts.md#32-why-redis-not-postgres)
- [Full: atomic check-and-consume](../lessons/system-design/system-design-concepts.md#33-one-atomic-check-and-consume)
- [Full: if Redis is down](../lessons/system-design/system-design-concepts.md#34-if-redis-is-down)
- [Interview Q4–Q6](../lessons/system-design/system-design-concepts.md#q4-does-the-rate-limit-counter-sit-in-redis)
- [Rate limiter walkthrough](../lessons/system-design/rate-limiter-system-design.md)

### 4. One request (draw, do not reread)

**Short:**

```text
Client → API gateway → load balancer → app → Postgres
                 ↘ Redis (quota)
```

Allowed: verify JWT → Redis allow → LB → app → INSERT. Denied: Redis deny →
429, app never runs.

**Recall prompt:** Point at each box and narrate allow vs 429.

- [Full diagrams](../lessons/system-design/system-design-concepts.md#4-whiteboard-diagrams)
- [One-minute recap](../lessons/system-design/system-design-concepts.md#6-one-minute-recap)

### 5. TypeScript labels

**Short:** `name: Type` labels a value. `Box<Type>` fills a box (`Promise<Task>`,
`query<TaskRow>`). Name object shapes with `type`. JSON starts as `unknown`.

**Recall prompt:** `:` vs `<>`? When do you write `type Task`?

- [TypeScript primer](../docs/TYPESCRIPT_PRIMER.md)
- [Where a type can sit](../docs/TYPESCRIPT_PRIMER.md#2-where-a-type-can-sit)
- [`:` vs `<>`](../docs/TYPESCRIPT_PRIMER.md#3--vs-)

### 6. API key vs JWT (one credential, not both)

**Short:** API key = long-lived **machine** secret, **looked up**. JWT =
short-lived **login** proof, **signature** then `sub`. Browser: password
**once** at login, then **JWT only**. Script: **API key only**, no login. Never
both on one request. Never trust `X-User-Id`.

**Recall prompt:** What is sent at login vs on `POST /tasks`? Why not both?

- [API key](../lessons/system-design/system-design-concepts.md#22-api-key)
- [JWT](../lessons/system-design/system-design-concepts.md#23-login-token-jwt)
- [API key vs JWT](../lessons/system-design/system-design-concepts.md#24-api-key-vs-jwt)
- [One credential, not both](../lessons/system-design/system-design-concepts.md#241-one-credential-not-both)
- [Q3b / Q3c](../lessons/system-design/system-design-concepts.md#q3b-when-do-you-use-an-api-key-vs-a-jwt)

### 7. `params: Promise<{ id: string }>`

**Short:** Read inside out. `{ id: string }` = URL piece. `Promise<...>` = must
`await`. Outer `{ params: ... }` = second argument to `PATCH`. Body is
`request`, not `params`.

**Recall prompt:** Why `await params`? Where does `"abc123"` come from vs
`{ done: true }`?

- [TypeScript primer — MiniTrack map](../docs/TYPESCRIPT_PRIMER.md#10-minitrack-map)
- [PATCH route](../frontend/app/api/tasks/[id]/route.ts)

### 8. `throw` vs `console.error`

**Short:** `console.error` only logs; the function continues. `throw` fails
again for the caller. HTTP handler: log + `return` 400/500, **do not** rethrow.
Helper: **rethrow** so PATCH does not turn a DB crash into a fake 404. Optional
work (metrics): log only.

**Recall prompt:** If `setDone` catches and returns `undefined`, what status
does PATCH send?

- [PATCH catch](../frontend/app/api/tasks/[id]/route.ts)

### 9. `export createTask2 = ...` is invalid

**Short:** `export` needs `function` or `const`. Use
`export const createTask2 = async () => {}` or `export async function createTask2()`.

**Recall prompt:** Why does the editor say “Declaration or statement expected”?

- [tasks.ts](../frontend/app/lib/tasks.ts)

### 10. Subarrays with k distinct integers

**Short:** Grow `r`, add to `mymap`. If `len(mymap) > k`, shrink `l`. If
`len == k`, copy `tmp = dict(mymap)` and peel `start` from `l` while kinds stay
`k`. Do not skip the peel: `[2,11,2,2,3]` and `[11,2,2,3]` are both valid.
Without `start += 1` the inner `while` hangs. `[1,2,11]` saves once, then kinds
drop to 2.

**Recall prompt:** Why `tmp`? Why not only `append(arr[l:r+1])`?

- [pratctice1.py](../dsa-python/B75/pratctice1.py)

### Tonight’s score

| Concept | Got it | Half | Blank → clicked full notes |
|---|---|---|---|
| Gateway vs load balancer | | | |
| How gateway knows the user | | | |
| Redis vs Postgres | | | |
| Allow vs 429 path | | | |
| TypeScript `:` vs `<>` | | | |
| API key vs JWT / one credential | | | |
| `await params` | | | |
| `throw` vs `console.error` | | | |
| `export const` vs `export name =` | | | |
| k distinct integers + `tmp` | | | |

---

## Tomorrow: 2026-12-13 (Sunday)

Official plan: **Sundays off** ([prep calendar](../lessons/interview-prep/README.md)).
Do **not** start a 7-hour day. Tomorrow is **recall**, not new chapters.

Next calendar lesson is **Monday 14 Dec**:
[Prep Day 17 — deploy + tree BFS](../lessons/interview-prep/prep-day-17.md).

### Goal

Say Friday’s cards without the long docs. If a card is blank, click **only**
that link, then look away again.

### Morning (20–30 min) — closed book

Phone/laptop closed for the answers. Write in
[Notes.md](../checkpoints/ROUGH/Notes.md):

1. Draw: `Client → ? → ? → app → ?` and Redis.
2. Four lines: Gateway / LB / Redis / Postgres.
3. API key vs JWT: what is sent at **login** vs on **POST /tasks**?
4. Write this type from memory, then `await` it:

   ```ts
   { params: Promise<{ id: string }> }
   ```

5. One sentence: when do you `throw` vs only `console.error`?

Then open tonight’s score table and mark got it / half / blank. **Only
blanks** get a click.

### Optional (45–60 min, only if you want)

Stay on sliding window. Do **not** start trees.

- Cover [`subarry_k_diff_integers`](../dsa-python/B75/pratctice1.py).
- On paper: `[1, 2, 11, 2, 2, 3]`, `k = 3`.
- Write `l`, `r`, `mymap`, then the `tmp` walk for the first time `len == 3`
  (`[1, 2, 11]`) and for `[2, 11, 2, 2, 3]`.
- If that is easy: rewrite the function in the practice file **without**
  looking, then compare.

Skip the interview `atMost(k) - atMost(k-1)` trick until you can peel `tmp`
aloud.

### 9:00 pm

Same nightly file. Add a `## 2026-12-13 (Sunday)` block only if you learned
something **new**. If you only recalled Friday, just rescore the table.

Do **not** reread system-design-concepts or the TypeScript primer cover to
cover.

---

## 2026-12-13 (Sunday) — Q&A

Learned (reference): URL shortener redirect is **status + `Location`**, not
the page body. Prefer **302** until the mapping is truly permanent. Redirect
LB: **stateless HTTP (L7)**, no sticky sessions; **separate** from create.

### Q1. Does 301/302 make the browser open the long URL?

**Short:** Almost. The shortener does **not** send the long page. It sends
**301 or 302** and a **`Location`** header with the long URL. The **browser**
then does a **new** GET to that URL. 302 = temporary (browser asks you again;
good if the destination can change or you count clicks). 301 = permanent
(browser/CDN may cache and skip your server next time).

**Recall prompt:** What two pieces are in the redirect response? Why not 301
first?

- [URL shortener notes](../lessons/system-design/url-shortener-system-design.md)

### Q2. What load balancer for a URL shortener?

**Short:** Redirects are tiny, **stateless**, and ~100× creates. Use an **HTTP
(L7)** load balancer, **round-robin** (or least connections), **no sticky
sessions**. Put a **separate** LB (or pool) on create vs redirect. L4/TCP is
enough if create and redirect already have different hostnames. Need L7 if one
hostname must split `POST /api` vs `GET /{code}`.

**Recall prompt:** Why not sticky sessions? Why two pools?

- [URL shortener notes](../lessons/system-design/url-shortener-system-design.md)

### Q3. How do you choose a cache?

**Short:** Ask: what key, who shares it, how stale is OK, what if it dies?
URL shortener: key = short code, value = long URL. Many redirect servers →
**shared Redis**, not RAM on one box. Read-heavy + same popular codes → cache
helps. TTL + delete-from-cache when a link changes. Cache down → read DB
(slower), still 302.

**Recall prompt:** Why not a cache only inside each server? Why not 301 as the
cache?

- [URL shortener notes](../lessons/system-design/url-shortener-system-design.md)

### Monday (preview, not tomorrow)

[Prep Day 17](../lessons/interview-prep/prep-day-17.md) if you are on the
calendar. If MiniTrack deploy feels jumpy, use Monday morning for Friday
blanks first, then one new thing.

---

## Next nights

Copy the block below when you learn something new. Keep old dates in this file.

```md
## YYYY-MM-DD (Weekday)

Learned: <one line>

### 1. <concept name>

**Short:** <2–4 sentences>

**Recall prompt:** <one question>

- [Full notes](../lessons/system-design/system-design-concepts.md)
```
