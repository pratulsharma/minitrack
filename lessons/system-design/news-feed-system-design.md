# System Design: News Feed Like Instagram or Facebook

[All design notes](./README.md)

This is a practice design inspired by familiar products, not a claim about their
internal architecture. The quoted explanations are what I would say while
building the design on an interview whiteboard.

## How I would open the interview

> "I'll clarify what belongs in the feed and whether it is chronological or
> ranked. Then I'll design posting and reading in the simplest way, explain
> when to precompute feeds, and address users with millions of followers.
> I'll finish with pagination, privacy, and failure recovery."

## 1. Clarify the requirements

I would ask:

- Is this a feed of followed accounts, recommendations, or both?
- Do posts contain text, photos, videos, or all three?
- Is the feed chronological or personalized?
- How quickly must a new post appear?
- Do we need private accounts, blocking, deletion, and unfollow behavior?
- Are likes and comments in scope?
- Do users need a stable experience while scrolling multiple pages?

For this walkthrough, I'll assume:

- Users publish text and media and follow other accounts.
- The initial feed shows recent posts from followed accounts.
- Start with reverse chronological order; personalized ranking is an extension.
- Posts may take a few seconds to appear in followers' feeds.
- Private-account permissions, blocks, and deleted posts must be honored.
- Likes, comments, advertising, recommendations, and Stories are out of scope.

**Goal:** explain the read/write trade-off, celebrity fan-out, durable event
publication, media delivery, and privacy-safe feed reads.

## 2. State the scale assumptions

> "I want to know whether computing the feed on every read is affordable.
> These are illustrative assumptions, not numbers from Instagram."

- 10 million daily active users.
- 10 feed page requests per active user per day.
- 1 million new posts per day.
- 200 followers per posting account on average, with a very uneven distribution.
- 20 posts per feed page.
- Target feed API p99 latency below 300 ms, excluding media downloads.

Calculations:

- Feed reads: 100 million/day, or about 1,160 requests/second on average.
- Posts: 1 million/day, or about 12 writes/second on average.
- Push delivery: 1 million x 200 = 200 million feed-reference writes/day,
  or about 2,315/second on average.
- At 5x average traffic, plan to test about 5,800 page reads/second.
- Keeping 500 eight-byte post IDs for 10 million users is about 40 GB of IDs
  alone. Scores, keys, database overhead, and replicas increase this.

The average follower count hides a major problem: one post from an account with
10 million followers can create 10 million reference writes at once.

## 3. Define the API

Publish a post:

```http
POST /api/posts
Idempotency-Key: create-post-123
Content-Type: application/json

{
  "text": "My first system design diagram",
  "media_ids": ["media-42"]
}
```

```http
HTTP/1.1 201 Created
Content-Type: application/json

{
  "post_id": "post-901",
  "created_at": "2026-12-02T12:00:00Z"
}
```

Read a page:

```http
GET /api/feed?limit=20&cursor=opaque-cursor
```

```json
{
  "items": [
    {
      "post_id": "post-901",
      "author_id": "user-8",
      "text": "My first system design diagram",
      "media_urls": ["https://media.example.com/post-901/photo"]
    }
  ],
  "next_cursor": "next-opaque-cursor"
}
```

Follow an account:

```http
POST /api/users/{author_id}/follow
DELETE /api/users/{author_id}/follow
```

Authentication supplies the viewer or author identity. The server enforces
private-account approval and media ownership; client-provided IDs are not proof
of permission.

## 4. Choose how to build a feed

**Fan-out** means distributing one post to many followers' feeds.

### Option A: fan-out on read, or pull

> "When the user opens the feed, I fetch recent posts from the accounts they
> follow, merge them, and return a page. Posting is cheap, but reading becomes
> expensive for users following many accounts."

### Option B: fan-out on write, or push

> "When an author posts, background workers append that post ID to followers'
> feed inboxes. Reading becomes cheaper because the candidate list is already
> prepared, but publishing one post creates many writes."

### My choice: a hybrid

> "I'll push ordinary accounts' posts to followers and pull high-fan-out
> accounts' recent posts at read time. That prevents one celebrity post from
> flooding the delivery pipeline. I would choose the threshold using measured
> delivery cost and lag, not a universal follower number."

A **feed inbox** stores candidate post IDs, not copies of all post text and
media. This keeps updates and deletions tied to one source of truth.

## 5. Data model

```text
Post
----
post_id
author_id
text
created_at
visibility
status: published or deleted
media_ids

Follow
------
follower_id
followee_id
status: requested or approved
created_at
unique(follower_id, followee_id)

FeedEntry
---------
viewer_id
post_id
created_at
unique(viewer_id, post_id)

OutboxEvent
-----------
event_id
post_id
event_type
created_at
published_at
```

- Index posts by `(author_id, created_at, post_id)` for recent author posts.
- Index the follow graph in both directions: who I follow and who follows me.
- Index inbox entries by `(viewer_id, created_at, post_id)`.
- The post and follow stores are authoritative. Feed entries are rebuildable.

An **outbox** is a table written in the same database transaction as the post.
A relay publishes its events to a queue afterward. It closes the gap between
saving a post and announcing that followers need updates.

## 6. Build the architecture on the whiteboard

### Board 1: a simple chronological feed

```mermaid
flowchart LR
    Client[Client] -->|Create post or read feed| API[Social API]
    API -->|Posts and follows| DB[(Database)]
    DB -->|Recent posts by followed authors| API
    API -->|Merged chronological page| Client
```

> "This is the smallest working design. I save posts and follows, then join or
> merge recent posts when someone opens the feed. I would keep this version
> while it meets our latency target. The next concern is large media: I don't
> want image and video bytes going through the feed database."

### Board 2: move media into object storage and a CDN

```mermaid
flowchart LR
    Client[Client] -->|Post metadata or feed read| API[Social API]
    API --> DB[(Posts and follows)]
    DB --> API
    API -->|Feed metadata and authorized media URLs| Client
    API -->|Authorize upload| Client
    Client -->|Upload media| Objects[(Object storage)]
    Client -->|Fetch media| CDN[CDN]
    CDN -->|Origin fetch| Objects
    Objects --> CDN
    CDN -->|Media bytes| Client
```

> "The API handles metadata and authorizes uploads. Object storage holds the
> files, and a content delivery network, or CDN, serves them close to users.
> For private media, delivery URLs or edge authorization must enforce access.
> Now I'll optimize feed reads if merging many authors' posts is too slow."

### Board 3: precompute feed candidates with background fan-out

```mermaid
flowchart LR
    Client[Client] -->|Publish| PostAPI[Post API]
    PostAPI -->|Transaction: post and outbox event| DB[(Posts and outbox)]
    DB -->|Unpublished events| Relay[Outbox relay]
    Relay --> Queue[Post event queue]
    Queue --> Workers[Fan-out workers]
    Workers -->|Get followers| Graph[(Follow graph)]
    Graph --> Workers
    Workers -->|Append post IDs| Inbox[(Feed inboxes)]
    Client -->|Read page| FeedAPI[Feed API]
    FeedAPI --> Inbox
    Inbox -->|Candidate IDs| FeedAPI
    FeedAPI -->|Load current posts| DB
    DB --> FeedAPI
    FeedAPI -->|Visible feed page| Client
```

> "Workers precompute candidate IDs so a feed read doesn't fetch every followed
> author's timeline. The outbox makes publication recoverable, and workers
> tolerate duplicate events using unique viewer-post entries. However, pushing
> to millions of followers for a single author can overwhelm this pipeline."

The media path from Board 2 stays in the design; this board focuses on
candidate delivery.

### Board 4: add the celebrity pull path

```mermaid
flowchart LR
    Queue[Post event queue] --> Classify[Fan-out policy]
    Classify -->|Ordinary authors| Workers[Fan-out workers]
    Workers --> Inbox[(Viewer inboxes)]
    Classify -->|High-fan-out authors: no inbox expansion| Timeline[(Recent author timelines)]
    Client[Client] --> Feed[Feed API]
    Feed --> Inbox
    Inbox -->|Pushed candidate IDs| Feed
    Feed --> Graph[(Follow graph)]
    Graph -->|Followed high-fan-out authors| Feed
    Feed --> Timeline
    Timeline -->|Pulled candidate IDs| Feed
    Feed --> Merge[Merge, deduplicate, authorize, paginate]
    Merge -->|Page| Client
```

> "A feed read combines its precomputed inbox with recent posts from followed
> high-fan-out authors. I deduplicate because transitions or retries can place
> the same post on both paths. Classification is a performance choice, not a
> privacy rule; the current permission checks still happen before returning
> posts."

Recent-author timelines are an indexed view or cache of canonical posts, not a
separate authoritative copy. All posts are saved before delivery is scheduled.

### Final board: complete first-pass architecture

```mermaid
flowchart LR
    Client[Client] --> Gateway[Gateway: authentication and request limits]
    Gateway -->|Publish| PostAPI[Post API]
    PostAPI -->|Atomic post plus outbox write| Posts[(Post database and outbox)]
    Posts --> Relay[Outbox relay]
    Relay --> Queue[Durable event queue]
    Queue --> Fanout[Workers: push ordinary accounts]
    Fanout --> Graph[(Follow and privacy graph)]
    Graph --> Fanout
    Fanout --> Inbox[(Rebuildable feed inboxes)]

    Gateway -->|Read| Feed[Feed API]
    Feed --> Inbox
    Inbox -->|Pushed IDs| Feed
    Feed --> Graph
    Graph -->|Follows and current access| Feed
    Feed -->|Pull high-fan-out authors and hydrate posts| Posts
    Posts -->|Current post records| Feed
    Feed --> Filter[Deduplicate, authorize, order, paginate]
    Filter --> Gateway
    Gateway -->|Feed page| Client

    PostAPI -->|Upload authorization| Client
    Client -->|Upload| Objects[(Media object storage)]
    Client -->|Authorized fetch| CDN[CDN]
    CDN --> Objects
    Objects --> CDN
    CDN -->|Media| Client
    Fanout -.-> Metrics[Lag, latency, failures and privacy audit metrics]
    Feed -.-> Metrics
```

> "The final design stores authoritative posts separately from rebuildable
> inboxes. Ordinary authors use asynchronous push delivery; high-fan-out authors
> are merged on read. Media comes from object storage through a CDN. I check
> current visibility before returning a page and use stable pagination rather
> than offsets."

## 7. Walk through each request

### Publishing

1. Authenticate the author and validate text and owned, ready media.
2. Save the post and its outbox event in one transaction.
3. Return success after commit; follower delivery can still be pending.
4. Relay events to the durable queue, with retries and event IDs.
5. Workers push ordinary posts to follower inboxes in bounded batches.
6. High-fan-out posts remain available through author-timeline reads.

### Reading

```mermaid
sequenceDiagram
    participant C as Client
    participant F as Feed API
    participant I as Feed inbox
    participant G as Follow and privacy graph
    participant P as Post store
    C->>F: Read feed with cursor
    F->>I: Read pushed candidate IDs
    I-->>F: Candidates
    F->>G: Get follows and current permissions
    G-->>F: Access data and high-fan-out authors
    F->>P: Fetch pulled candidates and hydrate records
    P-->>F: Current posts
    F->>F: Deduplicate, remove inaccessible posts, order
    F-->>C: Page and next cursor
```

If many candidates are deleted or inaccessible, fetch additional bounded
candidate batches to fill the page; do not loop without a work limit.

## 8. Pagination, ranking, and consistency

For chronological order, use `(created_at, post_id)` as a deterministic sort
key. A cursor records the traversal boundary rather than a numeric offset.
An optional upper-time bound prevents later posts from jumping into the
current scrolling session.

> "A cursor reduces duplicate and skipped posts caused by shifting offsets,
> but asynchronous fan-out can still deliver an older post after I've passed
> its position. I won't promise a perfect snapshot unless I store the
> candidate session or add stronger snapshot semantics."

For personalized ranking, add a scoring stage after candidate retrieval and
before pagination. Score using features such as recency and user engagement.
Keep a stable ranked session or ranking-version cursor if users need consistent
scrolling; recomputing scores independently for every page can reorder results.

Feed delivery is eventually consistent, but permission enforcement must not
blindly trust an old inbox entry. Deletion, blocking, and unfollow events clean
up derived views, while current access checks prevent stale references from
leaking content. Strict revocation also requires an appropriate media-access
and cache invalidation policy.

## 9. Scaling, reliability, and operational cost

- Partition inboxes by viewer when measured capacity requires it.
- Process fan-out in resumable batches; one huge job must not block all authors.
- Monitor queue lag, fan-out completion time, feed p99, and page-fill rate.
- If fan-out lags, acknowledge that the feed may be stale; optionally use a
  bounded pull fallback. Never launch unlimited author queries during an outage.
- Rebuild a lost inbox from authoritative posts and follows, or return an
  explicit degraded response while it recovers.
- Handle follow and unfollow transitions with backfill, cleanup, and read-time
  filtering. New followers should not wait forever for their first candidate.
- Scale post hydration with batch reads and carefully invalidated caches.
- Replication lag can affect immediate visibility of a newly published post;
  use an author read-after-write path if required.

**Cost:** pushing one post is O(F) reference writes for F followers. Pulling
queries A followed authors; merging H sorted candidates with a heap is
approximately O(H log A). Hybrid shifts work between these two paths.
Media storage and delivery may dominate byte cost even if feed IDs are small.

## 10. Debugging exercise

**Symptom:** an author sees a saved post, but no follower sees it.

> "I'll follow the delivery stages: was the post committed, was its outbox
> event created, did the relay publish it, and did workers finish the follower
> batches? I'll also check whether it was classified for pull rather than
> push, and whether feed visibility filters correctly allow it."

**Expected check:** simulate a relay crash after queue publication but before
marking the outbox row published. On retry, the same post must appear once per
viewer, not twice. Also verify a deleted or unauthorized post never appears
even if its ID remains in an inbox.

## 11. A concise closing summary

> "I began with pull-based chronological reads, separated media delivery, and
> introduced asynchronous push only to reduce measured read work. A hybrid
> avoids celebrity fan-out spikes. Canonical posts and follows remain the
> source of truth; inboxes are derived. I described recoverable event delivery,
> current permission checks, and pagination limits before adding ranking."

## Common trick and deep-dive questions

These are practice follow-ups, not a verified frequency ranking.

1. **What is the celebrity problem?**\
   **Interview-ready answer:** "One post can trigger millions of inbox writes."\
   **Example:** an author with 10 million followers creates a huge delivery
   burst.\
   **Senior follow-up:** choose push or pull using measured write cost, read
   demand, and freshness targets.

2. **Why not always compute the feed on read?**\
   **Answer:** "It makes each feed request gather and merge many timelines."\
   **Example:** someone following 2,000 authors requires much more candidate
   work than someone following 20.\
   **Senior follow-up:** use indexed batch queries and measure before adding
   precomputation.

3. **Why not copy whole posts into every inbox?**\
   **Answer:** "That duplicates large content and complicates updates."\
   **Example:** deleting one photo would require fixing millions of copies.\
   **Senior follow-up:** store IDs and hydrate current records, while handling
   hydration latency and stale caches.

4. **Can a database write followed by a queue publish lose a post event?**\
   **Answer:** "Yes, a crash between the two leaves a saved post without an
   announcement."\
   **Example:** the process dies immediately after committing the post.\
   **Senior follow-up:** use a transactional outbox or database change capture;
   consumers must still tolerate duplicates.

5. **Do I need exactly-once fan-out delivery?**\
   **Answer:** "Usually at-least-once events with idempotent inbox writes are
   sufficient."\
   **Example:** a repeated event inserts the same viewer-post pair only once.\
   **Senior follow-up:** track resumable fan-out progress without claiming the
   entire pipeline is inherently exactly-once.

6. **How do I remove a deleted post from every feed immediately?**\
   **Answer:** "I mark the canonical post deleted and filter it on reads;
   background cleanup removes old references."\
   **Example:** an inbox still contains an ID, but hydration excludes it.\
   **Senior follow-up:** strict revocation must also cover content caches and
   media delivery.

7. **Why not use offset pagination?**\
   **Answer:** "New inserts move offsets and can duplicate or skip items."\
   **Example:** a new post inserted at the top shifts the start of page two.\
   **Senior follow-up:** use deterministic cursors and define behavior for late
   fan-out and ranked-session changes.

8. **What happens when I follow or unfollow someone?**\
   **Answer:** "Following can backfill recent posts; unfollowing triggers cleanup
   and read-time exclusion."\
   **Example:** the next page should not serve an unfollowed author's old entry.\
   **Senior follow-up:** version graph changes and consider concurrent fan-out.

9. **What if the feed inbox store is unavailable?**\
   **Answer:** "Use a bounded fallback or a clear degraded response, not an
   unlimited full-graph rebuild on every request."\
   **Example:** restrict a temporary pull to recent followed-author candidates.\
   **Senior follow-up:** avoid a cache outage turning into a database outage.

10. **Where would personalized ranking fit?**\
    **Answer:** "After candidate retrieval, before pagination and final output."\
    **Example:** score recency and past engagement to reorder candidates.\
    **Senior follow-up:** evaluate relevance and latency, and stabilize ranked
    pagination with session or version semantics.
