# System Design: URL Shortener

## How I would open the interview

> “I’ll first clarify what the product needs to do, then estimate its scale. I’ll
> design the simplest reliable version, explain how requests flow through it,
> and finish with the main trade-offs and areas we could deepen.”

## 1. Clarify the requirements

I would ask a few questions before choosing a design:

- Can anyone create a short link, or do users need accounts?
- Do links expire? Can a user choose a custom alias?
- Should we collect click analytics, and do those analytics need to be real-time?
- Should a link redirect permanently, or might its destination change?
- What should happen for invalid, expired, or disabled links?

For a first design, I’ll assume:

- A user submits a long URL and receives a short URL.
- Visiting the short URL redirects to the original URL.
- Links do not expire by default.
- Custom aliases and analytics are optional extensions.
- Redirects should be fast and highly available; creating a link can tolerate a
  little more latency.

## 2. State the scale assumptions

> “I’ll make rough estimates to identify the likely bottlenecks. These are
> assumptions, not requirements, so I would revise them if you give me different
> traffic numbers.”

Example assumptions:

- 100 million new links per month.
- Redirects happen about 100 times as often as link creation.
- A link record, including indexes and metadata, takes roughly 1 KB.
- The service should remain available if an individual application server or
  storage node fails.

That is about 3.3 million new links per day, or roughly 40 writes per second on
average. At a 100:1 redirect-to-create ratio, that is about 4,000 redirects per
second on average. Real traffic has peaks, so I would size for a multiple of the
average and use caching to absorb hot links.

At 100 million records per month and roughly 1 KB per record, raw storage grows
by about 100 GB per month, before replication and backups.

## 3. Define the API

Create a short link:

```http
POST /api/links
Content-Type: application/json

{
  "long_url": "https://example.com/articles/system-design",
  "custom_alias": null,
  "expires_at": null
}
```

Example response:

```http
201 Created

{
  "short_url": "https://sho.rt/aZ81kLm",
  "expires_at": null
}
```

Redirect:

```http
GET /{code}
```

If the code is valid, the service returns a redirect to the saved destination.
I would use **302 Found** initially, because browsers and intermediate caches
generally treat it as temporary. If links are immutable and caching behavior is
understood, we could choose **301 Moved Permanently** instead.

## 4. Choose the short-code strategy

I need a unique code for each link. One simple option is to generate a random
Base62 string using `a-z`, `A-Z`, and `0-9`.

With 7 characters, there are `62^7`, or about 3.5 trillion, possible codes.
That is a large space, but random generation can still produce collisions, so
the database must enforce uniqueness. If an insert conflicts, the service
generates another code and retries a limited number of times.

> “I’m choosing random codes because they are straightforward to generate across
> multiple application servers. The unique constraint is the final authority on
> whether a code is available.”

Another option is to allocate a unique numeric ID and encode it in Base62. That
avoids random collisions, but requires a distributed ID allocator and makes
codes more predictable. If predictability is a concern, I would avoid exposing
plain sequential IDs or add an appropriate obfuscation strategy.

## 5. Data model

The core record can be small:

```text
Link
----
code          primary key
long_url
created_at
expires_at    nullable
owner_id      nullable
```

The `code` needs a unique index because redirects look up records by code.
If custom aliases are supported, they use the same unique namespace and must be
validated before insertion.

I would start with a relational database or a key-value store that supports
durable, indexed key lookups. The main access pattern is simple: look up one
record by `code`. The exact choice depends on expected scale, operational
requirements, and whether we need relational queries for ownership or
administration.

## 6. Build the architecture on the whiteboard

> “I’ll start with the smallest design that works, then add components only
> when a requirement or bottleneck justifies them. I’ll keep creation and
> redirect flows visible as I evolve the diagram.”

### Board 1: the simplest working design

```mermaid
flowchart LR
    User[Client]
    Service[URL shortener service]
    DB[(Link database)]

    User -->|Create: long URL| Service
    Service -->|Save code and long URL| DB
    Service -->|Return short URL| User
    User -->|Open: short code| Service
    Service -->|Look up code| DB
    DB -->|Long URL| Service
    Service -->|Redirect| User
```

> “At the simplest level, one service handles both creating links and
> redirecting them. It stores a mapping from a short code to the original URL.
> This is enough to explain the product end to end. The main concern I see is
> that link creation and redirects have different traffic patterns, so I’ll
> separate those responsibilities next.”

### Board 2: separate the write path and redirect path

```mermaid
flowchart LR
    User[Client]
    Create[Link creation API]
    Redirect[Redirect service]
    DB[(Link database)]

    User -->|Create: long URL| Create
    Create -->|Generate unique code and save mapping| DB
    Create -->|Return short URL| User
    User -->|Open: short code| Redirect
    Redirect -->|Look up code| DB
    DB -->|Long URL| Redirect
    Redirect -->|Redirect| User
```

> “Redirects happen much more often than link creation, so I split them into
> separate services. Now I can scale and tune the latency-sensitive redirect
> path independently. Both services still use the same durable mapping store.
> Since redirects repeatedly look up the same codes, I’ll add a cache in front
> of that read path.”

### Board 3: cache popular redirects

```mermaid
flowchart LR
    User[Client]
    Create[Link creation API]
    Redirect[Redirect service]
    Cache[(Cache)]
    DB[(Link database)]

    User -->|Create: long URL| Create
    Create -->|Save mapping| DB
    Create -->|Return short URL| User
    User -->|Open: short code| Redirect
    Redirect -->|Look up code| Cache
    Cache -->|Cache miss| DB
    DB -->|Mapping| Cache
    Cache -->|Mapping when found| Redirect
    Redirect -->|Redirect| User
```

> “The redirect service checks the cache first. On a miss, it reads the
> database, then caches the mapping. This lowers repeated database reads and
> helps with popular links. I’ll use a bounded TTL and think about invalidation
> if links can be edited or disabled. Click analytics are another requirement,
> but I don’t want their processing to slow down redirects, so I’ll add that as
> an asynchronous side path.”

### Board 4: add asynchronous analytics

```mermaid
flowchart LR
    User[Client]
    Create[Link creation API]
    Redirect[Redirect service]
    Cache[(Cache)]
    DB[(Link database)]
    Queue[Analytics queue]
    Worker[Analytics workers]
    Events[(Analytics store)]

    User -->|Create: long URL| Create
    Create -->|Save mapping| DB
    Create -->|Return short URL| User
    User -->|Open: short code| Redirect
    Redirect -->|Look up code| Cache
    Cache -->|Cache miss| DB
    DB -->|Mapping| Cache
    Cache -->|Long URL| Redirect
    Redirect -->|Redirect immediately| User
    Redirect -.->|Publish click event| Queue
    Queue --> Worker
    Worker --> Events
```

> “After resolving a valid link, the redirect service publishes a click event
> to a queue without waiting for analytics to finish. Separate workers consume
> events and write aggregates or raw events to an analytics store. This keeps
> the user-facing path fast, while accepting that analytics may be delayed and
> need retry or deduplication handling.”

### Board 5: make the services highly available

```mermaid
flowchart LR
    User[Client]
    CreateLB[Creation load balancer]
    RedirectLB[Redirect load balancer]
    Create[Multiple creation API instances]
    Redirect[Multiple redirect service instances]
    Cache[(Distributed cache)]
    DB[(Replicated link database)]
    Queue[Analytics queue]
    Worker[Analytics workers]
    Events[(Analytics store)]

    User -->|Create: long URL| CreateLB
    CreateLB --> Create
    Create -->|Write mapping| DB
    Create -->|Return short URL| User

    User -->|Open: short code| RedirectLB
    RedirectLB --> Redirect
    Redirect -->|Read by code| Cache
    Cache -->|Miss| DB
    DB -->|Mapping| Cache
    Cache -->|Long URL| Redirect
    Redirect -->|HTTP redirect| User

    Redirect -.->|Click event, asynchronously| Queue
    Queue --> Worker
    Worker --> Events
```

> “The logical components are in place. To handle instance failures and higher
> traffic, I’ll run multiple stateless service instances behind load balancers
> and use a durable, replicated database. The cache and analytics pipeline also
> need to be deployed redundantly. I won’t add sharding or multi-region writes
> by default; I’d justify those with measured load and availability
> requirements.”

### Final board: complete first-pass architecture

```mermaid
flowchart LR
    User[Client]
    CreateLB[Creation load balancer]
    RedirectLB[Redirect load balancer]
    Create1[Creation API instances]
    Redirect1[Redirect service instances]
    Cache[(Distributed cache)]
    DB[(Replicated link database)]
    Queue[Analytics queue]
    Worker[Analytics workers]
    Events[(Analytics store)]

    User -->|Create: long URL| CreateLB
    CreateLB --> Create1
    Create1 -->|Write code and mapping| DB
    Create1 -->|Return short URL| User

    User -->|Open: short code| RedirectLB
    RedirectLB --> Redirect1
    Redirect1 -->|Read by code| Cache
    Cache -->|Miss| DB
    DB -->|Mapping| Cache
    Cache -->|Long URL| Redirect1
    Redirect1 -->|HTTP redirect| User

    Redirect1 -.->|Click event, asynchronously| Queue
    Queue --> Worker
    Worker --> Events
```

> “This is my first production-ready shape: creation and redirect services
> scale independently, a cache absorbs repeated reads, and a replicated store
> holds the source-of-truth mappings. Analytics are off the critical path. I’d
> next validate the traffic estimates, cache hit rate, database capacity, and
> failure behavior before deciding whether sharding or multiple regions are
> necessary.”

## 7. Walk through each request

### Creating a link

1. The client sends the destination URL to the Link API.
2. The API validates the URL and checks any expiration or alias rules.
3. It generates a code and writes the link record with a uniqueness constraint.
4. If the code already exists, it retries with a new code.
5. It returns the short URL to the client.

### Redirecting

1. The browser requests `/{code}`.
2. The Redirect service checks the cache.
3. On a cache miss, it reads the link record from the database and fills the
   cache.
4. It checks expiration or disabled status.
5. It returns a redirect to the destination.
6. It may publish a click event to a queue without waiting for analytics
   processing.

## 8. Scaling and reliability

### Cache hot links

Redirect traffic is read-heavy, and popular links may receive a large share of
requests. A cache keyed by `code` helps reduce database load and redirect
latency. I would use a time-to-live (TTL) and decide how link updates or
deletions invalidate cached entries.

If a cache entry is missing, the service reads from the database. If the
database is temporarily unavailable, cached links can still work until their
entries expire. I would not claim that every link can be served during a full
database outage unless the cache and availability requirements support that.

### Database growth

If one database becomes too large or cannot handle the read/write load, I can
partition records by a stable hash of `code`. This spreads records across
shards, and a redirect can determine the correct shard from the code. I would
start without sharding, though, because it adds operational complexity.

### Multi-region service

For users around the world, redirect servers and caches can run in multiple
regions. The design then needs a clear source of truth and a replication
strategy. For example, link creation can write to a primary region and replicate
out, while redirects read locally. Newly created links might take a short time
to become visible in another region; whether that is acceptable is a product
requirement.

### Availability and overload

- Run multiple stateless API and redirect instances behind load balancers.
- Replicate durable link data and monitor replication lag.
- Apply rate limits to link creation to prevent abuse.
- Protect the database with cache limits, request timeouts, and overload
  controls.
- Keep analytics processing separate so a slow analytics pipeline does not
  block redirects.

## 9. Important trade-offs to say out loud

- **302 vs. 301:** 302 offers more control if a destination can change. 301 can
  be cached aggressively, which may improve performance but makes changes
  harder to observe.
- **Random vs. sequential codes:** Random codes are harder to enumerate but need
  collision handling. Sequential IDs are easy to encode but can reveal creation
  patterns and require ID allocation.
- **Cache freshness vs. speed:** Longer cache TTLs improve hit rate but delay
  visibility of edits, disablements, or deletions.
- **Analytics accuracy vs. redirect latency:** Synchronous analytics are simpler
  to reason about but slow down redirects. An asynchronous queue is faster, but
  events can be delayed or lost unless delivery and retries are designed
  carefully.
- **One database vs. sharding:** A single database is simpler to operate.
  Sharding helps scale, but complicates migrations, balancing, and recovery.

## 10. A concise closing summary

> “My first version has a creation API, a redirect service, a durable store keyed
> by short code, and a cache in front of redirect lookups. I use unique random
> Base62 codes with a database uniqueness constraint and retries. Since
> redirects dominate traffic, I optimize that path with caching and keep
> analytics asynchronous. I would add sharding or multi-region replication only
> when the measured scale and availability requirements justify the added
> complexity.”

## Most-asked trick and deep-dive questions

Use these to practice defending the design. The short answer after each question
is a starting point, not a script to memorize.

1. **What if two requests generate the same code at the same time?**  
   The database's unique constraint decides the winner. The losing request
   generates a new code and retries; a pre-check alone is not safe under
   concurrency.

2. **How do you choose the code length, and what happens as codes run out?**  
   Choose a length based on the number of possible codes and expected growth.
   Monitor collision rates and capacity. Increase the code length or change the
   allocation strategy before the available space becomes a practical limit.

3. **Why not just use an auto-incrementing database ID?**  
   It can work at modest scale, especially when encoded in Base62, but a
   centralized sequence can become a coordination point and IDs are
   guessable. Distributed ID generation or random codes are alternatives.

4. **How do you prevent users from enumerating links or abusing the service?**  
   Random codes make guessing harder but are not authorization. Add
   authentication where appropriate, creation rate limits, abuse reporting,
   destination checks, and controls for malicious or spam destinations.

5. **How do you handle a link update or deletion when it is cached?**  
   Invalidate the cache on change and use a bounded TTL as a fallback. If
   immediate revocation is required, the cache and redirect path must honor that
   requirement rather than relying only on a long TTL.

6. **What if the cache is down?**  
   Fall back to the database with timeouts and load shedding. Avoid letting a
   cache outage overwhelm the database; depending on the cache technology,
   replicas or a short-lived local cache may help.

7. **Can analytics be exact if events are sent through a queue?**  
   Not automatically. Queues often provide at-least-once delivery, so consumers
   should be idempotent or deduplicate events. Define whether analytics are
   approximate or require stronger delivery guarantees.

8. **How would you count clicks without making redirects slower?**  
   Publish a small event asynchronously and aggregate it in a separate
   pipeline. Decide how to handle queue failures, retries, duplicates, bots, and
   delayed counts.

9. **Should a redirect use HTTP 301 or 302?**  
   Use 302 when the destination might change or revocation needs to take effect
   more readily. Use 301 when permanent caching is desired and the mapping is
   effectively immutable. Browser and intermediary caching behavior matters.

10. **How would you support expiration?**  
    Store `expires_at` and check it on redirect, including when serving cached
    records. Cleanup can happen asynchronously; correctness should not depend on
    the cleanup job running exactly on time.

11. **How do you support custom aliases without races?**  
    Validate allowed characters and length, then insert under the same unique
    constraint as generated codes. Return a clear conflict response if another
    request already claimed the alias.

12. **What if a new link is created in one region and immediately opened in
    another?**  
    Replication may lag. Options include routing the first read to the write
    region, waiting for replication, or accepting brief eventual consistency.
    The right choice depends on the product's read-after-write requirement.

13. **How do you protect the service from a link to a malicious destination?**  
    Validate URL syntax and apply abuse and safety controls. If the service
    fetches destination URLs itself for previews or scanning, guard against
    server-side request forgery (SSRF), including private and internal network
    addresses. A normal redirect should not fetch the destination on the
    server.

14. **When would you shard the database?**  
    When measured storage or throughput exceeds what a single database can
    reliably support. Hashing the code gives a simple shard key, but sharding
    introduces operational and migration costs, so I would not begin with it
    without evidence.
