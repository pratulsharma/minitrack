# Nightly review

**When:** 9:00 pm each night  
**How:** read the short line → look away → say it in your own words. If it will
not come back, click **Full notes** and reread only that section. Do not reread
the whole long document.

Full concept file:
[system-design-concepts.md](../lessons/system-design/system-design-concepts.md)

---

## 2026-12-12 (Friday)

Learned: API gateway vs load balancer, how the gateway knows the user, Redis
quota vs Postgres writes.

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
- [Full: IP fallback](../lessons/system-design/system-design-concepts.md#24-ip-as-a-weak-fallback)
- [Interview Q3](../lessons/system-design/system-design-concepts.md#q3-how-does-the-gateway-know-the-user-for-a-per-user-quota)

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

### Tonight’s score

| Concept | Got it | Half | Blank → clicked full notes |
|---|---|---|---|
| Gateway vs load balancer | | | |
| How gateway knows the user | | | |
| Redis vs Postgres | | | |
| Allow vs 429 path | | | |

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
