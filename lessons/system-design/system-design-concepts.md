# System Design Concepts

[All design notes](./README.md) · [Rate limiter walkthrough](./rate-limiter-system-design.md) · [Nightly review](../../nightly%20review/nighly_review.md)

Memorization notes from the rate-limiter edge path:

```text
Client → API gateway → load balancer → app servers → Postgres (writes)
```

Read the quoted answers as if you are speaking at a whiteboard. The gateway
verifies **who** the caller is. Redis holds the **quota**. Postgres stores the
**product write** after the request is allowed.

**Do not reread this file to study.** Draw and speak first, then check. The
method is in [How to remember this](#0-how-to-remember-this-before-interviews).

## Index

- [Concept cards (what / why / how / where)](#concept-cards-what--why--how--where)
0. [How to remember this (before interviews)](#0-how-to-remember-this-before-interviews)
   - [What actually works](#01-what-actually-works)
   - [The 20-minute drill](#02-the-20-minute-drill)
   - [Closed-book prompts](#03-closed-book-prompts)
   - [Spaced schedule](#04-spaced-schedule)
   - [Score yourself](#05-score-yourself)
1. [API gateway vs load balancer](#1-api-gateway-vs-load-balancer)
   - [What each box does](#11-what-each-box-does)
   - [Can the client talk to the load balancer directly?](#12-can-the-client-talk-to-the-load-balancer-directly)
   - [Why a gateway helps a rate limiter](#13-why-a-gateway-helps-a-rate-limiter)
2. [How the gateway knows the user](#2-how-the-gateway-knows-the-user)
   - [Do not trust a user-id header](#21-do-not-trust-a-user-id-header)
   - [API key](#22-api-key)
   - [Login token (JWT)](#23-login-token-jwt)
   - [API key vs JWT](#24-api-key-vs-jwt)
   - [One credential, not both](#241-one-credential-not-both)
   - [IP as a weak fallback](#25-ip-as-a-weak-fallback)
   - [Per-endpoint quota](#26-per-endpoint-quota)
3. [Where the rate-limit counter lives](#3-where-the-rate-limit-counter-lives)
   - [Policy vs bucket](#31-policy-vs-bucket)
   - [Why Redis, not Postgres](#32-why-redis-not-postgres)
   - [One atomic check-and-consume](#33-one-atomic-check-and-consume)
   - [If Redis is down](#34-if-redis-is-down)
4. [Whiteboard diagrams](#4-whiteboard-diagrams)
5. [Interview Q&A](#5-interview-qa)
6. [One-minute recap](#6-one-minute-recap)

---

## Concept cards (what / why / how / where)

Read one card. Look away. Say the four lines. Click the heading if you stall.

### Load balancer

- **What:** Picks which **healthy app server** gets the request.
- **Why:** You have more than one app box; traffic and failures must be spread.
- **How:** Health checks, then round-robin (or similar).
- **Where:** After the API gateway (or on the public edge if you skip the gateway).
- [Full](#11-what-each-box-does)

### API gateway

- **What:** Front door: auth, rate limit, 429, routing.
- **Why:** Reject cheap **before** app CPU and Postgres.
- **How:** Verify credential → Redis `check_and_consume` → forward or 429.
- **Where:** First hop after the client.
- [Full](#1-api-gateway-vs-load-balancer)

### Credential (not a user-id header)

- **What:** Proof of identity: **either** an API key **or** a JWT.
- **Why:** The client can fake `X-User-Id: 42`. A header is not proof.
- **How:** Gateway verifies, then takes `user_id` from **that** result.
- **Where:** On the request, checked at the gateway.
- [Full](#21-do-not-trust-a-user-id-header)

### API key

- **What:** Long-lived secret for a **machine** (script, cron, partner).
- **Why:** A program cannot type a password on every call.
- **How:** Gateway looks the key up (`key → user 123`). Unknown → 401.
- **Where:** Sent on **every machine request**. Lives in your key table. **Not** sent at human login.
- [Full](#22-api-key)

### JWT

- **What:** Short-lived signed proof a **person already logged in**.
- **Why:** After login, do not send the password again. Gateway can trust `sub` without Postgres every time.
- **How:** Login once (email/password) → auth service issues JWT → later requests send **only the JWT**. Gateway checks signature + expiry, reads `sub`.
- **Where:** Created by the **auth service**. Sent on every **user** API call. Not the quota store (that is Redis).
- [Full](#23-login-token-jwt)

### One credential, not both

- **What:** Each request carries **one** of: API key **or** JWT. Not both.
- **Why:** The gateway needs one answer to “who is this?” Two systems at once does not make it stronger.
- **How:** Browser path = login then JWT. Script path = API key, skip login.
- **Where:** Login body = password (once). API calls = JWT **or** API key in the request header.
- [Full](#241-one-credential-not-both)

### Redis (quota)

- **What:** Live token bucket (`tokens`, `last_refill`).
- **Why:** Every request must share one fast atomic counter.
- **How:** One `check_and_consume` script: refill, check, deduct.
- **Where:** Next to the gateway. **Not** in Postgres.
- [Full](#3-where-the-rate-limit-counter-lives)

### Postgres (product write)

- **What:** Real app data (tasks, orders).
- **Why:** Source of truth after the request is allowed.
- **How:** App INSERT/UPDATE only if Redis said allow.
- **Where:** Behind app servers, last hop on the write path.
- [Full](#32-why-redis-not-postgres)

### 401 vs 429 vs 503

- **What:** 401 = unknown/bad credential. 429 = known user, no tokens. 503 = limiter could not decide.
- **Why:** Do not tell a stranger they are “over quota,” and do not fake 429 when Redis is down.
- **How:** Auth fails → 401. Bucket empty → 429. Redis timeout → 503 or fail open.
- **Where:** Gateway returns these; 429/401 never need Postgres.
- [Full](#34-if-redis-is-down)

---

## 0. How to remember this (before interviews)

Rereading feels like learning. It is not. Interviews test whether you can
**draw and talk with a blank board**. People who pass system design usually
practice that, not highlighting notes.

### 0.1 What actually works

| Method | What you do | Why it sticks |
|---|---|---|
| **Active recall** | Hide the notes. Answer Q1–Q6 out loud. | Your brain has to pull the idea, not recognize it. |
| **Blank-paper draw** | Draw the boxes from memory, then compare. | Same skill as the interview. |
| **30s / 2min / 10min** | Same design, three lengths. | You can open short, then go deeper if they ask. |
| **Why-not cards** | For each box, say why you did **not** pick the other option. | Interviewers poke at alternatives. |
| **Spaced repetition** | Same drill on day 1, 3, 7, not 2 hours in a row. | Stops “I knew it yesterday.” |
| **Mock interview** | A friend says “design a rate limiter” and stays quiet. | Pressure + speaking is the real test. |

Skip: rereading, copying diagrams, watching a video without pausing to draw.

One sentence to remember the whole page:

```text
Gateway = who + should we?
Load balancer = which server?
Redis = how many left?
Postgres = the real write
```

### 0.2 The 20-minute drill

Use this on this file. Later, use the same shape on URL shortener, news feed,
and chat.

1. **2 min — closed book.** Write the four-line map above. Draw:

   ```text
   Client → ? → ? → app → ?
                    ↘ Redis
   ```

   Fill the question marks. If you cannot, stop and look at [section 4](#4-whiteboard-diagrams)
   once, then start this step again.

2. **8 min — speak Q1–Q6.** Cover [section 5](#5-interview-qa). Answer each
   question in **30–60 seconds**, out loud, as if someone is in the room. Then
   uncover only that answer. Mark **got it / half / blank**.

3. **5 min — why not.** Say these four sentences without notes:
   - Why not client → load balancer only?
   - Why not trust `X-User-Id`?
   - Why not store the counter in Postgres?
   - Why not keep the counter in each app’s memory?

4. **5 min — one request.** Narrate one allowed `POST` and one `429` while
   pointing at your drawing. Check the sequence diagrams in section 4.

Do not add new topics in the same sitting. One design, spoken, is better than
three designs reread.

### 0.3 Closed-book prompts

Fold the page or scroll so you cannot see answers. Write or say one line each.

**Boxes**

1. What question does the load balancer answer?
2. What question does the API gateway answer?
3. Can the client hit the load balancer directly? What do you lose?
4. Where does a 429 happen in the “good” design?

**Identity**

5. What does the client send — a user id or a credential?
6. JWT vs API key: purpose of each, and how each becomes `user:123`?
6b. Do they send API key and JWT together? What is sent at login vs on each API call?
7. Wrong token: 401 or 429?
8. Why is IP a weak user?

**State**

9. Policy vs bucket: which is Redis?
10. Why is check-and-consume one Redis operation, not read then write?
11. Redis down: 429 or 503? Why?
12. Ten app servers with local counters: what goes wrong?

After you finish, grade with [section 5](#5-interview-qa) and
[section 6](#6-one-minute-recap). Wrong items become tomorrow’s only drill.

### 0.4 Spaced schedule

| When | What |
|---|---|
| **Day you learn it** | One 20-minute drill. |
| **Next day** | Closed-book prompts only (section 0.3). Speak the 1-minute recap. |
| **Day 3** | Blank draw + Q1–Q6. No reading first. |
| **Day 7** | Mock: “Design a rate limiter.” 10 minutes. Then open the [full walkthrough](./rate-limiter-system-design.md). |
| **Before an interview** | 20-minute drill once. Do not cram new blogs that morning. |

If a prompt is **blank** two days in a row, write a 3-line cheat in
[`checkpoints/ROUGH/Notes.md`](../../checkpoints/ROUGH/Notes.md) in your own
words, then try the prompt again the next day. Copying this file into Notes
does not count.

### 0.5 Score yourself

After each drill:

| Score | Meaning | Next action |
|---|---|---|
| **Got it** | Said it without peeking | Skip until the next spaced day |
| **Half** | Knew the box, missed the reason | Repeat only that why-not sentence tomorrow |
| **Blank** | Could not start | Look at that one subsection, then redraw |

You “know” this topic when you can, with a blank page:

- [ ] Draw client → gateway → LB → app → Postgres, plus Redis on the gateway
- [ ] Say the 1-minute recap in [section 6](#6-one-minute-recap)
- [ ] Answer “why not Postgres for the counter?” in two sentences
- [ ] Walk one allow path and one 429 path with your finger on the drawing

---

## 1. API gateway vs load balancer

### 1.1 What each box does

Two different jobs. Do not draw them as the same box.

**Load balancer:** “Which healthy app server should get this request?”

It spreads traffic, runs health checks, and often terminates TLS. It does **not**
know your product rules: who the user is, which endpoint this is, or “10
requests/second with a burst of 20.”

**API gateway:** “Should this request even enter the system, and where should it
go?”

It is the **front door**. Auth, routing, 429 responses, edge logging, and rate
limiting usually live here.

| Job | API gateway | Load balancer alone |
|---|---|---|
| Per-user / per-endpoint quota | Yes | Rarely; usually IP or crude L7 rules |
| Auth before the limit | Yes | Usually no |
| Same 429 body + `Retry-After` | Yes | You would do this in every app |
| Drop junk (bad token, huge body) | Yes | Limited |
| Route `/v1` vs `/v2`, or to different services | Yes | Only with extra L7 routing |
| Spread traffic across healthy app servers | No (needs an LB or equivalent) | Yes |

The load balancer does not disappear when you add a gateway. The gateway still
needs something to fan out to many app servers.

### 1.2 Can the client talk to the load balancer directly?

**Yes.** Many real systems do:

```text
Client → load balancer → app servers → Postgres
```

Use that when you have one service, auth and limiting live in the app (or a
sidecar), and you accept that **rejected** requests still cost app CPU.

**Difference in one sentence:**

- **LB on the public edge:** spread healthy traffic.
- **Gateway in front of the LB:** enforce API policy, then spread whatever is
  allowed.

### 1.3 Why a gateway helps a rate limiter

A 429 should happen **before** an app server and **before** Postgres.

1. Reject cheap, before the expensive write path.
2. One shared policy, not N in-memory copies on N app servers.
3. Identity comes from trusted auth, not a client-supplied user header.
4. One place for 429 shape, metrics, and API routing.

If each app server limited only itself, 10 servers could accidentally give about
**10×** the quota unless they all share one bucket store.

---

## 2. How the gateway knows the user

### 2.1 Do not trust a user-id header

The gateway does **not** trust `X-User-Id: 42`. The client sends a
**credential**. The gateway **verifies** it, then it knows the user.

Every time:

1. Read a credential from the request.
2. Verify it (signature, lookup, expiry).
3. Take `user_id` or `api_key_id` from **that verified result**.
4. Take the endpoint from method + path.

Quota key example:

```text
rate limit key = user:123 + POST /v1/tasks
```

### 2.2 API key

**Purpose:** name a **caller that is not logging in** — a script, partner, or
another server. The key is a long-lived secret you issued. The gateway’s job is
“do I know this key, and whose quota is it?”

The client sends the key in a request header on every machine call.

The random string does **not** contain a user id. The gateway looks the key up
(cache, then store). The store says this key belongs to **user 123** (or tenant
123). Missing or unknown key → **401**, not 429.

Revoke by deleting or disabling the row. Then the next lookup fails.

Use an API key when MiniTrack (or Stripe-style APIs) is called by a **program**
that cannot do a browser login every time.

### 2.3 Login token (JWT)

**Purpose:** prove a **person already logged in**. After email/password (or
OAuth), the auth service gives a short-lived signed token. The gateway’s job is
“is this signature valid and not expired, and who is `sub`?”

The client sends the JWT in a request header on every user API call after login.

A JWT has three parts: header, payload, signature. After the gateway checks the
signature with your public key, it can read `sub: "123"` **without** calling
Postgres on every request. Bad or expired token → **401**.

The payload is readable (it is not encryption). Anyone can decode it. Trust it
**only after** the signature check.

Use a JWT when the MiniTrack **UI** is acting as a logged-in user.

### 2.4 API key vs JWT

Both are **credentials**. Neither is a user-id header the client may invent.

| | API key | JWT |
|---|---|---|
| **Answers** | Which app/script is calling? | Which logged-in user is calling? |
| **Typical caller** | Server, cron, partner | Browser or mobile app |
| **How the gateway verifies** | Look up the key in a store | Check signature + expiry |
| **Where the user id lives** | In **your** key table (`key → user 123`) | Inside the token (`sub`) after verify |
| **Lifetime** | Long (months) until you rotate it | Short (minutes/hours) |
| **Revoke now** | Disable the key; next lookup fails | Harder: wait for expiry, or keep a denylist |
| **Stolen** | Usable until you rotate | Usable until it expires (smaller window) |
| **Rate-limit identity** | Often `api_key_id` or the owner tenant | `user_id` from `sub` |

Same 3 steps after that: verified identity + method/path → Redis bucket.

**Interview line:** “API key is a long-lived lookup for machines. JWT is a
short-lived signed proof of login for users. I still never trust an `X-User-Id`
header.”

### 2.4.1 One credential, not both

The client does **not** send API key + JWT on every request. They are two
**different login styles**, not two headers on the same call.

**Browser / MiniTrack UI**

1. **Once, at login:** email + password (or Google). **No API key.**
2. Auth service returns a **JWT**.
3. **Every later API call:** **JWT only**.

Login is how you **get** the JWT. The API key is not part of login.

**Script / cron / partner**

1. You create an API key in a dashboard (once).
2. **Every request:** **API key only**.
3. **No login** and **no JWT**. The key *is* the identity.

```text
Browser user:
  login (password)  →  JWT
  POST /tasks       →  JWT only

Script:
  POST /tasks       →  API key only
```

- **What:** One credential per request.
- **Why:** One trusted answer to “who is this?”
- **How:** UI uses the JWT path. Script uses the API key path.
- **Where:** Password only on the login endpoint. JWT or API key on later API calls, checked at the gateway.

### 2.5 IP as a weak fallback

```text
identity = IP 203.0.113.10
```

Useful extra abuse signal for public endpoints. Weak as the only identity: many
people share one IP, and attackers change IPs.

### 2.6 Per-endpoint quota

The endpoint does **not** come from the user. The gateway already sees
`POST /v1/tasks`. Different paths can have different limits.

```text
check_and_consume(identity="user:123", endpoint="POST /v1/tasks", cost=1)
```

---

## 3. Where the rate-limit counter lives

Yes. The **live counter** (the token bucket) sits in **Redis**. Postgres is the
wrong place for that hot path.

### 3.1 Policy vs bucket

| Data | Changes | Where |
|---|---|---|
| **Policy** | Rarely (“user 123 may do 10/s, burst 20”) | Config / DB |
| **Bucket** | On **every** request (`tokens`, `last_refill`) | **Redis** |

```text
key:     policy + user id + endpoint
tokens:  how many are left
last_refill: when we last updated
TTL:     so idle users disappear
```

Example Redis key:

```text
rl:user:123:POST:/v1/tasks  →  tokens=7, last_refill=...
```

### 3.2 Why Redis, not Postgres

Every API call does `check_and_consume`. At high QPS that is a read+write on
**every** request.

- Redis: memory, microseconds, shared by every gateway box.
- Postgres: disk, connections, locks. The limiter would become the overload it
  is supposed to prevent.

Keep Postgres on the **product write path** (create task, save order) **after**
the request is allowed.

### 3.3 One atomic check-and-consume

Do not read tokens, then write tokens in two separate calls. Two requests can
both see “1 token left” and both get in.

Refill, check, and deduct must be **one** Redis operation (a short server-side
script is a common implementation). Do not enforce from a **lagging replica**.

### 3.4 If Redis is down

An exhausted quota is **429**. A dead limiter is not quota exhaustion.

Pick a failure policy:

- **Fail closed:** return **503** and protect the app/DB.
- **Fail open:** let traffic through and protect availability.

Do not return 429 when you simply could not decide.

---

## 4. Whiteboard diagrams

### Request flow (allowed vs denied)

```mermaid
flowchart LR
    Client[Client] --> GW[API gateway: auth + rate limit]
    GW -->|Allowed| LB[Load balancer]
    GW -->|Denied: 429| Client
    LB --> App[App servers]
    App --> PG[(Postgres writes)]
    App --> Client
    GW --> Redis[(Redis token bucket)]
```

### Direct load balancer (no gateway)

```mermaid
flowchart LR
    Client[Client] --> LB[Load balancer]
    LB --> App[App servers]
    App -->|Limiter in app, shared Redis| Redis[(Redis)]
    App -->|Allowed writes| PG[(Postgres)]
    App -->|429 still costs app CPU| Client
```

Same Redis idea can work. The difference is **when** you reject: after the app
wakes up, or at the front door.

### Sequence: one POST that is allowed

```mermaid
sequenceDiagram
    participant C as Client
    participant G as API gateway
    participant R as Redis
    participant L as Load balancer
    participant A as App server
    participant P as Postgres

    C->>G: POST /v1/tasks + JWT
    G->>G: Verify JWT → user 123
    G->>R: check_and_consume(user:123, POST /v1/tasks)
    R-->>G: allow, remaining tokens
    G->>L: Forward request
    L->>A: Pick healthy app server
    A->>P: INSERT task
    P-->>A: ok
    A-->>C: 201 Created
```

### Sequence: quota exceeded

```mermaid
sequenceDiagram
    participant C as Client
    participant G as API gateway
    participant R as Redis
    participant A as App server

    C->>G: POST /v1/tasks + JWT
    G->>G: Verify JWT → user 123
    G->>R: check_and_consume(user:123, POST /v1/tasks)
    R-->>G: deny + retry_after
    G-->>C: 429 Too Many Requests
    Note over A: App and Postgres never see this request
```

---

## 5. Interview Q&A

### Q1. What does an API gateway give you that a load balancer does not?

**Interview-ready answer:** “A load balancer picks a healthy app server. An API
gateway is the front door: it authenticates, rate-limits, and can 429 before the
app or database does any work. I still keep a load balancer behind the gateway
to spread allowed traffic.”

**Example:** MiniTrack `POST /api/tasks` from user 123. The gateway verifies the
token, checks Redis, and only then forwards to the task app. A load balancer
alone would already have woken an app process.

**Senior follow-up:** Cloud products blur the line (Kong, Envoy, AWS API
Gateway, nginx). In an interview, still draw **two jobs**: policy vs load
spreading, even if one product does both.

### Q2. Can I put the load balancer directly in front of clients?

**Interview-ready answer:** “Yes. Client to load balancer to app is a valid
simple design. I would do that for one service if auth and limiting live in the
app. I add a gateway when I want one edge policy and I want 429s to never touch
the write path.”

**Example:** Early MiniTrack: one Next.js app behind a load balancer. Later:
gateway in front when many clients and a shared per-user quota matter.

**Senior follow-up:** Rejected requests still consume load-balancer and app CPU
if the limiter is only inside the app. That is the cost of skipping the gateway.

### Q3. How does the gateway know the user for a per-user quota?

**Interview-ready answer:** “The client only sends a credential, an API key or
JWT. The gateway verifies it and takes the user id from that result. I never
trust a user-id header the caller can set. The endpoint comes from method plus
path.”

**Example:** JWT `sub = 123` plus `POST /v1/tasks` → Redis key
`rl:user:123:POST:/v1/tasks`.

**Senior follow-up:** Unknown or expired credentials are **401**. Only a known
user who is out of tokens gets **429**. IP is a weak identity, useful as an extra
abuse signal.

### Q3b. When do you use an API key vs a JWT?

**Interview-ready answer:** “An API key is a long-lived secret for machines. I
look it up and map it to an owner. A JWT is a short-lived signed proof that a
user already logged in. I verify the signature and read `sub`. Both are
credentials. I never trust a user-id header.”

**Example:** A cron job calling MiniTrack `GET /api/tasks` uses an API key. The
browser after login sends a JWT on `POST /api/tasks`.

**Senior follow-up:** Revoking an API key is a store update. Revoking a JWT
usually means short expiry plus refresh tokens, or a denylist. A JWT payload is
not secret; only the signature makes it trustworthy.

### Q3c. Does the client send an API key and a JWT on every request?

**Interview-ready answer:** “No. One credential per request. A user logs in with
a password once, gets a JWT, and sends only the JWT after that. A machine never
logs in; it sends only an API key on every call. The API key is not used at
human login.”

**Example:** MiniTrack UI: login → JWT → `POST /api/tasks` with JWT. A backup
script: `GET /api/tasks` with API key, no JWT.

**Senior follow-up:** Sending both would not make auth stronger. The gateway
still needs a single identity for the Redis key. An advanced design can
*exchange* an API key for a short-lived token; that is still one credential on
the API call, not two.

### Q4. Does the rate-limit counter sit in Redis?

**Interview-ready answer:** “Yes. Policies can live in config or a database.
The live bucket — tokens and last refill — lives in Redis so every gateway
shares one atomic counter. Postgres is for application writes after the request
is allowed.”

**Example:** 100,000 checks per second cannot be 100,000 Postgres writes. Redis
holds `tokens=7` for that user and endpoint.

**Senior follow-up:** The operation must be atomic. Reading then decrementing in
two calls races. Do not enforce from a lagging replica. If Redis is down, return
503 or fail open — do not fake a 429.

### Q5. Why not keep the counter in each app server’s memory?

**Interview-ready answer:** “Then each server has its own bucket. Ten servers
would give about ten times the quota. The bucket has to be shared.”

**Example:** Limit is 10 requests/second. User 123 hits server A and server B.
Local memory would allow 10 + 10. Redis allows 10 total.

**Senior follow-up:** A local in-memory limiter is fine for a **single** server
or as a coarse extra shield. It is not a global per-user contract.

### Q6. Walk me through an allowed write vs a 429.

**Interview-ready answer:** “Verify identity, check Redis atomically, then
either 429 or forward to the load balancer, app, and Postgres. Denied traffic
never opens a database connection.”

**Example:** Allowed `POST /v1/tasks` → 201 insert. Exhausted bucket →
`429` + `Retry-After`, no INSERT.

**Senior follow-up:** Protecting the backend can matter more than availability.
If the limiter cannot decide, 503 is honest; 429 would mean “you are over
quota” when you actually do not know.

---

## 6. One-minute recap

> “I can put a load balancer on the public edge. That only distributes traffic.
> I put an API gateway in front so auth and rate limiting happen once, at the
> edge, on a trusted identity. Allowed requests go to the load balancer and app
> servers; 429s never touch Postgres. The limiter state lives in Redis. Postgres
> stays on the application write path.”

Cover this aloud without looking, then check:

- [ ] Gateway = policy; load balancer = spreading
- [ ] Clients may hit the LB directly; 429s then cost app CPU
- [ ] User id comes from verified API key or JWT, not a header
- [ ] Redis holds the live bucket; Postgres holds product writes
- [ ] 429 = over quota; 503 = limiter unavailable
