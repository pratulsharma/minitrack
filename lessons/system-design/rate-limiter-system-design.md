# System Design: Rate Limiter

[All design notes](./README.md)

These are practice interview notes, not a description of a particular company's
implementation. Read the quoted explanations as if you are speaking while
drawing on a whiteboard.

## How I would open the interview

> "I'll clarify who we are limiting and what kind of traffic we want to allow.
> Then I'll start with a simple single-server limiter, explain the algorithm,
> and evolve it into a shared limiter that works across multiple servers.
> I'll finish with concurrency, outages, and global limits."

## 1. Clarify the requirements

I would ask:

- Are limits per authenticated user, API key, IP address, endpoint, or tenant?
- Do we allow short bursts, or require an exact limit in every rolling window?
- Are requests equally expensive, or do some consume more quota?
- Is this best-effort abuse protection or a strict contractual quota?
- Must the limit apply globally across regions?
- How much latency can the limiter add?
- During an outage, is protecting the backend more important than availability?

For this walkthrough, I'll assume:

- We limit authenticated API requests per user and endpoint in one region.
- A user can make 10 requests per second with bursts of up to 20.
- Every request costs one token.
- API servers must share the same quota.
- Rejected requests receive HTTP 429 and retry guidance.
- This is traffic protection, not a billing ledger.

**Goal:** explain burst behavior, atomic decisions, distributed state, and
explicit failure policy. I won't claim exact global enforcement without
coordination.

## 2. State the scale assumptions

> "The limiter runs on every request, so its latency and availability matter
> even when the application itself is healthy."

Example planning assumptions:

- 100,000 API requests per second at peak.
- 1 million active user-endpoint buckets.
- A target of less than 5 ms added p99 latency within the region.
- Roughly 200 bytes per active bucket, including an illustrative allowance for
  key and storage overhead.

That gives about 200 MB of bucket state before replication and allocator
overhead. Actual memory must be measured with realistic keys and the chosen
store. One atomic state operation per request means about 100,000 limiter
operations per second, so I would benchmark the store rather than assume one
node can handle this target.

**p99** means 99% of measured requests are at or below that latency. An average
can hide slow decisions during bursts.

## 3. Define the decision and external response

The limiter can be middleware inside an API gateway or application. It does not
need to be a separate public service.

Conceptual internal operation:

```text
check_and_consume(identity, endpoint, cost) ->
    allowed
    remaining_tokens
    retry_after_seconds
    policy_version
```

Identity and endpoint classification come from trusted authentication and
routing, not arbitrary headers supplied by the caller.

If denied:

```http
HTTP/1.1 429 Too Many Requests
Retry-After: 1
Content-Type: application/json

{
  "error": "rate_limit_exceeded",
  "message": "Too many requests. Retry after the indicated delay."
}
```

An exhausted quota is not the same as an unavailable limiter. If a protected
endpoint cannot safely make a decision during an outage, return an explicit
service error, such as 503, rather than falsely reporting quota exhaustion.

## 4. Choose the algorithm: token bucket

A **token bucket** holds permission to perform work:

- **Capacity B:** maximum stored tokens; controls burst size.
- **Refill rate r:** tokens added per second.
- **Cost c:** tokens consumed by one request.

For our example, B = 20, r = 10, and c = 1.

> "A full bucket admits 20 requests immediately. After that, tokens refill at
> 10 per second. This permits short bursts while limiting sustained traffic.
> It does not mean at most 10 requests in every rolling second."

Within one atomic operation:

```text
elapsed = max(0, now - last_refill)
available = min(capacity, tokens + elapsed * refill_rate)

if available >= cost:
    allow
    tokens = available - cost
else:
    deny
    tokens = available
    retry_after = ceil((cost - available) / refill_rate)

last_refill = max(now, last_refill)
persist the state
```

This assumes a positive refill rate and a cost no greater than capacity.
Validate policies before publishing them. Use one authoritative time source for
the shared operation, and guard against backward clock movement.

**Worked example:** starting full, 20 simultaneous requests consume all tokens.
The next request is denied. After 0.1 seconds, one token is available. An integer
`Retry-After` rounds the wait upward; it is guidance, not a reserved slot.

Other options:

| Algorithm | What I would say | Main trade-off |
|---|---|---|
| Fixed window | "Count requests in each minute." | A burst across a window boundary can admit nearly twice the limit. |
| Sliding-window log | "Store timestamps inside the last minute." | Accurate rolling counts, but memory grows with traffic. |
| Sliding-window counter | "Estimate the rolling count using adjacent windows." | Less state, but approximate boundary behavior. |
| Token bucket | "Refill permissions continuously and allow bounded bursts." | Does not enforce an exact rolling-window count. |
| Leaky-bucket shaping | "Drain queued work at a steady rate." | Smooths work, but queueing adds latency and needs a bound. |

## 5. Data model

```text
Policy
------
policy_id
endpoint_class
capacity
refill_rate
request_cost
version

Bucket state
------------
key: policy_id + policy_version + trusted_identity
tokens
last_refill
expires_at
```

Policies are durable configuration; buckets are fast-changing operational state.
Including a version avoids interpreting old state using incompatible rules, but
a version change can reset quotas. A rollout must explicitly accept that reset
or migrate existing state.

Only expire a bucket after enough inactivity that it would have fully refilled.
For this example, a retention time comfortably above B/r = 2 seconds preserves
the refill semantics. A shorter TTL could reset an exhausted bucket early.

## 6. Build the architecture on the whiteboard

### Board 1: put a limiter before the application

```mermaid
flowchart LR
    Client[Client] --> Limiter[API middleware: local token bucket]
    Limiter -->|Allowed| App[Application]
    Limiter -->|Denied: HTTP 429| Client
    App -->|Response| Client
```

> "I start with one server and a bucket in memory. I check the bucket before
> expensive application work. Even locally, check-and-consume must be protected
> against concurrent requests. This works until I add more API servers."

**Why add the next piece?** Separate server-local buckets would accidentally
multiply a user's allowance.

### Board 2: share state across API servers

```mermaid
flowchart LR
    Client[Client] --> LB[Load balancer]
    LB --> A[API instance A with limiter]
    LB --> B[API instance B with limiter]
    A -->|Check and consume| State[(Shared bucket state)]
    B -->|Check and consume| State
    A -->|Allowed only| App[Application]
    B -->|Allowed only| App
    A -->|429 when denied| Client
    B -->|429 when denied| Client
    App -->|Response| Client
```

> "Both API instances use the same bucket for the same identity and endpoint.
> Now moving between servers doesn't reset the quota. However, sharing the
> store alone is not enough: reading a token and decrementing it in separate
> calls would still create a race."

### Board 3: make the whole decision atomic

```mermaid
flowchart LR
    Client[Client] --> API[API instances with limiter middleware]
    API -->|One check-and-consume operation| Atomic[Atomic token-bucket operation]
    Atomic --> State[(Shared primary bucket state)]
    State --> Atomic
    Atomic -->|Allowed or denied and retry delay| API
    API -->|Allowed| App[Application]
    API -->|Denied: 429| Client
    App -->|Response| Client
```

> "Refill, check, and deduction happen atomically for one bucket. With Redis,
> one short server-side script is a possible implementation. I don't read from
> a lagging replica for enforcement. Atomic execution on a primary prevents
> concurrent overspending there; it does not guarantee state survives every
> failover."

### Board 4: add policy control and outage protection

```mermaid
flowchart LR
    Admin[Policy management] --> Config[(Durable policy configuration)]
    Config -->|Validated versioned policies| API[API instances with local policy snapshot]
    Client[Client] --> API
    API -->|Bounded timeout| State[(Atomic shared bucket state)]
    State -->|Decision| API
    API -->|Allowed| App[Application]
    API -->|Denied: 429 or unavailable: 503| Client
    API -.-> Metrics[Decision latency, denials, store failures]
    App -->|Response| Client
```

> "I keep policy loading off the per-request path with validated local
> snapshots. If the state store fails, the policy determines whether to fail
> closed or use a documented degraded mode. I log that degradation explicitly.
> I also keep a local safety ceiling so a fail-open policy doesn't send
> unlimited traffic to the backend."

### Final board: complete first-pass architecture

```mermaid
flowchart LR
    Client[Client] --> LB[Load balancer]
    LB --> API[API replicas: authenticate and classify endpoint]
    API --> Limiter[Limiter middleware: policy snapshot and local safety cap]
    Config[(Durable policy configuration)] -->|Versioned updates| Limiter
    Limiter -->|Atomic check using trusted key| State[(Shared state primary with failover replica)]
    State -->|Decision and retry delay| Limiter
    Limiter -->|Allowed| App[Protected application]
    Limiter -->|429 or explicit outage response| Client
    App -->|Response| Client
    Limiter -.-> Metrics[Metrics and alerts]
    State -.-> Metrics
```

> "My final design enforces one shared token bucket per user-endpoint policy.
> Authentication supplies the identity, local configuration supplies the
> policy, and the store executes the decision atomically. The local safety cap
> is defense in depth, not a replacement for the shared quota. Failover,
> timeouts, and fail-open or fail-closed behavior are explicit trade-offs."

## 7. Walk through a request

```mermaid
sequenceDiagram
    participant C as Client
    participant A as API and limiter
    participant S as Shared bucket state
    participant P as Application
    C->>A: Authenticated request
    A->>A: Derive identity and endpoint policy
    A->>S: Atomic refill, check, consume
    alt Tokens available
        S-->>A: Allowed
        A->>P: Forward request
        P-->>A: Result
        A-->>C: Application response
    else Quota exhausted
        S-->>A: Denied with retry delay
        A-->>C: 429 and Retry-After
    else Store unavailable
        A->>A: Apply explicit outage policy and emit alert
        A-->>C: 503 if this endpoint fails closed
    end
```

I count admission attempts, not successful application responses. If the backend
later returns an error, that request still used its token. Refund behavior would
need a separate, carefully specified design.

## 8. Scaling, reliability, and operational cost

- Partition independent buckets by a stable hash when measured throughput
  requires it. A hot single identity still lands on one owner.
- Avoid unbounded key cardinality: normalize endpoints, use trusted identities,
  and expire inactive state safely.
- Multi-key limits, such as user plus tenant, require a defined all-or-nothing
  policy. A single-bucket script does not make cross-shard checks atomic.
- A global exact quota requires coordinated ownership or quota allocation.
  Independent regional buckets multiply the allowance.
- Leasing bounded token allocations to regions can reduce coordination, but
  changes burst behavior and requires preventing overlapping allocations.
- Replication and failover improve availability but may lose recent deductions,
  depending on durability settings. State that accuracy bound explicitly.

**Cost:** token-bucket state and arithmetic are O(1) per decision per bucket.
Memory is O(K) for K active buckets. Network latency, store capacity, and hot-key
contention dominate at scale.

## 9. Debugging exercise

**Symptom:** capacity is 20, but 30 simultaneous requests are allowed.

> "I'll first check whether requests used different local buckets or different
> identity keys. Then I'll check whether refill and deduction were separate
> operations, allowing concurrent requests to observe the same token."

**Expected check:** at one logical instant with a full bucket and no elapsed
refill time, exactly 20 of 30 unit-cost requests should be admitted. Repeat
across multiple API instances and test clock movement and store failure
separately.

## 10. A concise closing summary

> "I chose token bucket because the product permits bursts. I started locally,
> then moved state into a shared atomic store so replicas use the same quota.
> I defined trustworthy keys, bounded retention, explicit overload responses,
> and an outage policy. I would benchmark before sharding and clarify accuracy
> requirements before adding global enforcement."

## Common trick and deep-dive questions

These are useful practice follow-ups, not a verified frequency ranking.

1. **Does token bucket guarantee 10 requests in every rolling second?**\
   **Interview-ready answer:** "No. It bounds burst capacity and sustained
   refill, not an exact rolling-window count."\
   **Example:** a full bucket admits 20 requests immediately.\
   **Senior follow-up:** choose a sliding-window log if exact rolling semantics
   justify the extra state.

2. **Why not store the counter on each API server?**\
   **Answer:** "Each server would grant its own quota."\
   **Example:** three servers could each admit a burst of 20 for the same user.\
   **Senior follow-up:** local allocations can work if their total is explicitly
   bounded, but that is a different distributed quota design.

3. **Why is a shared database not sufficient?**\
   **Answer:** "The decision must be atomic, not just the individual reads and
   writes."\
   **Example:** two requests both read the last token and both proceed.\
   **Senior follow-up:** discuss transactions or server-side scripts and the
   boundary of their guarantees.

4. **What happens if Redis fails?**\
   **Answer:** "I follow a documented endpoint-specific outage policy and alert
   on it."\
   **Example:** an expensive write can fail closed with 503, while a low-risk
   read might use a bounded local degraded limit.\
   **Senior follow-up:** explain how failover can lose recent state and relax
   accuracy.

5. **Should I limit by IP address?**\
   **Answer:** "It's useful as an abuse signal, but weak as the only identity."\
   **Example:** many legitimate users can share one office IP.\
   **Senior follow-up:** trust forwarded IP headers only from controlled proxies.

6. **Can I enforce user and tenant quotas with one script?**\
   **Answer:** "Only if the storage topology supports an atomic operation over
   all required state."\
   **Example:** keys on different Redis Cluster slots cannot be updated in one
   ordinary multi-key script.\
   **Senior follow-up:** explain partial deductions or coordinate quota owners.

7. **How do I enforce the same limit in two regions?**\
   **Answer:** "I need coordinated ownership or bounded regional allocations."\
   **Example:** giving both regions a full 20-token bucket permits a 40-request
   burst.\
   **Senior follow-up:** quantify the accuracy, latency, and availability
   trade-off rather than saying eventual consistency solves it.

8. **Can Retry-After guarantee the next request succeeds?**\
   **Answer:** "No, another request can consume the refilled token first."\
   **Example:** several clients retry together after one second.\
   **Senior follow-up:** add client backoff and jitter to reduce synchronized
   retry bursts.

9. **What if a bucket expires too soon?**\
   **Answer:** "Recreation can replenish quota before it should."\
   **Example:** deleting an empty 20-token bucket after 0.1 seconds incorrectly
   restores 20 tokens instead of one.\
   **Senior follow-up:** derive retention from refill behavior, not an arbitrary
   TTL.

10. **Is rate limiting the same as limiting concurrency?**\
    **Answer:** "No. Rate controls arrivals over time; concurrency controls
    work currently in flight."\
    **Example:** even 10 requests per second can overload a service if each
    takes a minute.\
    **Senior follow-up:** combine admission rate limits with concurrency caps,
    timeouts, and bounded queues.
