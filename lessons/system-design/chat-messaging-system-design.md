# System Design: Chat or Messaging Like WhatsApp

[All design notes](./README.md)

This is a practice design inspired by messaging products, not a description of
WhatsApp's internal architecture. The quoted explanations are what I would say
while adding components to an interview whiteboard.

## How I would open the interview

> "I'll clarify delivery, ordering, privacy, and offline behavior first.
> Then I'll draw a basic send-and-fetch system, add persistent connections
> for real-time delivery, and explain how messages survive disconnects.
> I'll finish with duplicates, group chats, and a production architecture."

## 1. Clarify the requirements

I would ask:

- Is this one-to-one chat, group chat, or both?
- Do users have multiple devices?
- Must messages survive outages and be available when users reconnect?
- What do sent, delivered, and read mean?
- Do we need ordering within each conversation?
- Are media, presence, and typing indicators in scope?
- Is end-to-end encryption required?
- Can new group members see earlier messages? What happens after removal?

For this walkthrough, I'll assume:

- One-to-one conversations and small groups, up to 100 members.
- Text messages first; media attachments are an extension.
- Multiple devices per user and offline catch-up.
- A sent acknowledgment means the server durably accepted the message.
- Delivered means at least one recipient device acknowledged it.
- Read means the recipient explicitly reported reading it.
- Ordering is per conversation, not across every conversation.
- Target online delivery p99 below 500 ms within a region under normal load.
- Baseline is TLS in transit plus encryption at rest. True end-to-end
  encryption is a separate required extension if the interviewer asks for it.

> "WhatsApp-like usually raises end-to-end encryption, so I'd ask explicitly.
> I won't call server-readable text end-to-end encrypted. If E2EE is mandatory,
> I'll keep the routing structure but use client-encrypted payloads and discuss
> device keys and group key management."

**Goal:** explain durable acceptance, real-time routing, ordered history,
idempotent retries, and reconnect recovery.

## 2. State the scale assumptions

- 10 million daily active users.
- 100 messages per active user per day.
- 1 million concurrently connected devices.
- Roughly 1 KB per stored text-message record including metadata.
- Group sizes and message lengths have explicit limits.

> "That is about 1 billion messages per day, or 11,600 per second on average.
> At a 5x peak, I would test around 58,000 incoming messages per second. Delivery
> traffic is higher because one message can go to multiple users and devices."

Raw message storage grows about 1 TB per day before indexes, replicas,
attachments, and retention cleanup.

If a connection consumes an illustrative 64 KB of server resources, 1 million
connections require about 64 GB across the gateway fleet, before other runtime
overhead. Measure connection memory and file-descriptor limits rather than
assuming one server can hold all connections.

**Operational questions:** how long is history retained, where can replicas
live, and how do we back up and restore accepted messages?

## 3. Define the API and protocol

HTTP is useful for conversation setup and history:

```http
POST /api/conversations
GET /api/conversations/{conversation_id}/messages?after_seq=418&limit=100
```

For live messaging, establish an authenticated WebSocket connection. A
**WebSocket** is a long-lived connection over which client and server can both
send events.

Client sends:

```json
{
  "type": "send_message",
  "conversation_id": "conversation-7",
  "client_message_id": "device-a-request-123",
  "body": "Hello!"
}
```

The server responds only after durable commit:

```json
{
  "type": "message_accepted",
  "client_message_id": "device-a-request-123",
  "message_id": "message-901",
  "conversation_id": "conversation-7",
  "seq": 419
}
```

Recipient event:

```json
{
  "type": "new_message",
  "conversation_id": "conversation-7",
  "message_id": "message-901",
  "seq": 419,
  "sender_id": "user-8",
  "body": "Hello!"
}
```

Recipient acknowledgment:

```json
{
  "type": "delivery_ack",
  "conversation_id": "conversation-7",
  "last_contiguous_seq": 419
}
```

The authenticated connection supplies user and device identity. Do not trust
an arbitrary `sender_id` in a client payload. Reject unauthorized conversation
access and invalid payloads explicitly.

**Idempotency** means retrying a request has the same logical effect as sending
it once. A client reuses `client_message_id` when retrying the same message.

## 4. Choose delivery and ordering guarantees

> "I'll promise durable acceptance and recoverable delivery, not exactly-once
> network delivery. Events can be repeated after retries or disconnects, so
> both server ingestion and client display need deduplication."

- Use one logical writer or transactional sequence allocator per conversation.
- Assign `seq` within that conversation when committing a message.
- Preserve uniqueness for `(conversation_id, sender_id, client_message_id)`.
- If a retry uses the same key and payload, return the original message ID and
  sequence. If it changes the payload, return a conflict.
- Clients track the last contiguous sequence, ignore already seen message IDs,
  and fetch missing history when they detect a gap.

**Example:** two users send concurrently. The authoritative writer commits one
as sequence 419 and the other as 420. Network delivery may still present 420
first. The client buffers or fetches 419 before advancing its contiguous cursor.

This is server acceptance order, not proof of the real-world order in which
people pressed Send. Clocks and networks differ.

## 5. Data model

```text
Conversation
------------
conversation_id
type: direct or group
last_seq

Membership
----------
conversation_id
user_id
role
joined_seq
left_seq: nullable

Message
-------
conversation_id
seq
message_id
sender_id
client_message_id
body_or_ciphertext
created_at
unique(conversation_id, seq)
unique(conversation_id, sender_id, client_message_id)

Receipt
-------
conversation_id
user_id
device_id
last_delivered_contiguous_seq
last_read_contiguous_seq

OutboxEvent
-----------
event_id
conversation_id
message_id
seq
published_at

LiveConnection
--------------
user_id
device_id
gateway_id
connection_id
generation
lease_expires_at
```

Messages are durable history. Receipts and conversation membership are also
persistent. The connection directory is ephemeral routing state maintained by
heartbeats; it is not the source of truth for whether someone read a message.

For the baseline, a transaction serializes sequence assignment, checks
membership, inserts the message, and creates an outbox event. Membership
changes must use compatible serialization so a removed user cannot race an
authorization check and send afterward.

Define historical access explicitly. Here, a removed member cannot fetch the
conversation after removal; a new member can only fetch from its join boundary.
Delivery and history queries enforce that policy.

## 6. Build the architecture on the whiteboard

### Board 1: durable send and polling

```mermaid
flowchart LR
    Sender[Sender] -->|Send message| API[Chat API]
    API -->|Authorize and save| DB[(Messages and conversations)]
    DB -->|Commit| API
    API -->|Accepted| Sender
    Recipient[Recipient] -->|Poll history| API
    API -->|Read authorized messages| DB
    DB --> API
    API -->|New messages| Recipient
```

> "I start with sending and reading through HTTP. Messages are saved before
> acknowledgment, so an offline recipient can fetch them later. Polling is
> simple, but frequent empty requests waste resources and delay real-time
> delivery. I'll add persistent connections next."

### Board 2: push messages over WebSockets

```mermaid
flowchart LR
    Sender[Sender device] -->|WebSocket send| Gateway[Connection gateway]
    Gateway --> Service[Message service]
    Service -->|Save first| DB[(Messages and conversations)]
    DB -->|Commit| Service
    Service -->|Accepted| Gateway
    Gateway -->|Accepted| Sender
    Service -->|Live delivery after commit| Gateway
    Gateway -->|WebSocket event| Recipient[Recipient device]
    Recipient -->|Delivery acknowledgment| Gateway
```

> "The gateway keeps client connections open; the message service validates
> and persists messages. Once saved, a message can be pushed immediately to an
> online recipient. I separate these responsibilities because connection
> capacity and durable message writes scale differently."

This first live-delivery board assumes one gateway. Delivery failure does not
erase the saved message.

### Board 3: route between multiple gateways

```mermaid
flowchart LR
    Sender[Sender device] --> GA[Gateway A]
    GA --> Service[Message service]
    Service -->|Persist and allocate sequence| DB[(Message database)]
    DB -->|Committed| Service
    Service --> Router[Delivery router]
    Router --> Directory[(Live connection directory)]
    Directory -->|Recipient gateway and connection| Router
    Router --> GB[Gateway B]
    GB --> Recipient[Recipient device]
    Service -->|Accepted| GA
    GA --> Sender
    GB -->|Heartbeats and connection leases| Directory
    GA -->|Heartbeats and connection leases| Directory
```

> "Now sender and recipient can be on different gateway servers. A connection
> directory tells the router where each device is connected. Leases remove
> abandoned connections, but the directory can still be stale. The next
> problem is a crash after saving a message but before routing it."

### Board 4: make delivery scheduling recoverable

```mermaid
flowchart LR
    Sender[Sender] --> Gateway[Sender gateway]
    Gateway --> Service[Message service]
    Service -->|Transaction: message plus outbox| DB[(Durable messages and outbox)]
    DB -->|Committed| Service
    Service -->|Accepted| Gateway
    Gateway --> Sender
    DB --> Relay[Outbox relay]
    Relay --> Queue[Durable delivery event queue]
    Queue --> Router[Delivery workers and router]
    Router --> Directory[(Connection directory)]
    Directory --> Router
    Router --> RecipientGW[Recipient gateway]
    RecipientGW --> Recipient[Recipient device]
    Recipient -->|Reconnect and fetch after cursor| Sync[History and sync API]
    Sync --> DB
    DB --> Sync
    Sync -->|Missing authorized messages| Recipient
```

> "The message and outbox event are committed together. A relay publishes the
> event even if the sender's process crashes afterward. Workers route live
> events, and reconnecting devices fetch missing history from the durable
> store. The queue is a delivery mechanism, not the only copy of the message."

### Final board: complete first-pass architecture

```mermaid
flowchart LR
    Devices[User devices] --> Edge[Load balancer and authentication boundary]
    Edge --> Gateways[WebSocket gateway fleet]
    Gateways --> Service[Message service: membership, idempotency, ordering]
    Service -->|Atomic commit| DB[(Conversation, message, membership and outbox store)]
    DB -->|Commit confirmed| Service
    Service -->|Accepted response| Gateways
    Gateways -->|Acceptance and live events| Devices

    DB --> Relay[Outbox relay]
    Relay --> Queue[Durable event queue]
    Queue --> Delivery[Delivery workers and router]
    Delivery --> Directory[(Leased connection directory)]
    Directory -->|Current device routes| Delivery
    Gateways -->|Heartbeats and leases| Directory
    Delivery -->|Online fan-out| Gateways
    Delivery -->|Offline notification hint| Push[Mobile push provider]
    Push --> Devices

    Edge --> Sync[History and sync API]
    Sync -->|Authorized cursor reads| DB
    DB --> Sync
    Sync --> Edge
    Edge -->|History pages| Devices
    Gateways --> Receipts[Receipt service]
    Receipts -->|Monotonic device cursors| ReceiptDB[(Receipt store)]
    Delivery -.-> Metrics[Lag, delivery latency, failures, connection metrics]
    Gateways -.-> Metrics
```

> "The gateways manage connections, while the message service is responsible
> for authoritative writes and ordering. The outbox and queue make routing
> recoverable. Online devices receive push events; offline devices recover from
> history. Mobile notifications only wake the app and never substitute for
> durable messages. Receipts are separate from server acceptance."

## 7. Walk through a send and reconnect

```mermaid
sequenceDiagram
    participant S as Sender device
    participant G as Sender gateway
    participant M as Message service
    participant D as Message and outbox database
    participant R as Relay and delivery workers
    participant T as Recipient device
    S->>G: Send with client_message_id
    G->>M: Authenticated send
    M->>D: Transaction: authorize, deduplicate, sequence, save and outbox
    D-->>M: Durable commit
    M-->>G: Accepted with message ID and sequence
    G-->>S: Sent acknowledgment
    D-->>R: Outbox event becomes available
    alt Recipient online
        R->>T: New-message event via recipient gateway
        T-->>R: Device acknowledgment via receipt path
    else Recipient offline
        R->>R: Schedule notification hint and retain durable history
        T->>M: Reconnect sync via history API after saved cursor
        M->>D: Fetch authorized missing messages
        D-->>M: History page
        M-->>T: Messages and next cursor
    end
```

The sequence diagram abbreviates the gateway and sync hops shown on the final
board. A live event arriving during catch-up can be duplicated or out of order:
deduplicate by message ID and advance only the contiguous sequence cursor.

For multi-device users, each device maintains its own recovery and delivery
cursor. A user-level read receipt can aggregate device progress according to
the agreed product semantics; it must not silently imply every device received
the message.

## 8. Group chat, presence, media, and encryption

### Small groups

> "I store one canonical message for the conversation, then route references
> or events to authorized members' connected devices. I don't store a full
> independent message copy for every recipient."

Fan-out cost grows with group size and device count. Validate membership before
send, live delivery, and history reads. Membership-version changes can race
queued delivery, so workers cannot blindly trust an old recipient list.

### Presence and typing

Presence comes from short-lived heartbeats. Typing indicators can be ephemeral
events that expire or are dropped under load. Neither needs durable history.
Do not equate "heartbeat recently seen" with guaranteed message delivery.

### Media attachments

Use an authorized upload flow into object storage. Store an attachment ID in the
message, then serve media through access-controlled URLs or edge authorization.
Keep large files off the WebSocket and message database paths.

### End-to-end encryption extension

For E2EE, clients encrypt content before upload and only recipient devices hold
decryption keys. Servers route ciphertext and metadata, not readable bodies.
Discuss authenticated device keys, device addition and revocation, group key
rotation, key verification, and encrypted attachment handling.

Use established protocols and audited implementations rather than inventing
cryptography. Server-side content search and moderation become different
products under E2EE; the baseline design must not claim those capabilities
without a compatible approach.

## 9. Scaling, reliability, and operational cost

- Partition message history by conversation when measured volume requires it.
  Keep a conversation's sequence owner clear.
- Use one active writer per conversation or equivalent serialization. A
  multi-region failover needs fencing so two owners cannot both write.
- Partition delivery work so unrelated conversations run in parallel.
- Enforce payload, group-size, send-rate, and per-connection output-buffer
  limits. A slow device must not exhaust gateway memory.
- Queue events can be redelivered. Clients and workers deduplicate, and message
  history remains authoritative.
- If a gateway dies, clients reconnect with backoff and jitter, refresh routes,
  and catch up using cursors.
- Protect the connection directory from stale cleanup: a disconnect from an
  old connection must not delete a new connection's generation.
- If durable storage is unavailable, do not acknowledge acceptance. Surface an
  error; the client retries using the same idempotency key.
- If routing is down after commit, acceptance can succeed while delivery is
  delayed. Monitor that lag separately from write success.

**Cost:** sending requires one logical message write plus an outbox write.
Routing is O(D) for D target devices. A bounded history page is O(P) returned
messages, plus indexed lookup work. Connection memory is O(C) for C connections.
Huge groups and extremely busy conversations require a separate deep dive.

## 10. Debugging exercise

**Symptom:** the sender sees "sent," but the recipient never sees the message.

> "I'll first check the meaning of sent: did the database commit? Then I'll
> trace the outbox, queue, recipient gateway route, and delivery acknowledgment.
> If the route was stale, I'll verify that reconnect history still contains the
> message. The connection directory is not a reliable delivery receipt."

**Expected checks:**

- Drop the sender acknowledgment after commit, then retry: one canonical
  message, the same message ID, and the same sequence must be returned.
- Deliver sequence 420 before 419: the client must recover the gap without
  skipping 419.
- Disconnect the recipient during delivery, then reconnect: history catch-up
  must restore the message once in the display.
- Remove a group member before a queued delivery: current access policy must
  prevent unauthorized delivery and history access.

## 11. A concise closing summary

> "I separated durable acceptance from real-time delivery. Messages are saved
> with conversation-local order and idempotency before sent acknowledgment.
> Gateways and a leased directory handle live routing; an outbox, queue, and
> history sync handle crashes and offline devices. Receipts describe device
> delivery and user reads separately. I'd add more regions or E2EE only with
> explicit ownership and privacy requirements."

## Common trick and deep-dive questions

These are practice follow-ups, not a verified frequency ranking.

1. **Does writing to a WebSocket mean the message is delivered?**\
   **Interview-ready answer:** "No. A device acknowledgment is needed for our
   delivered state."\
   **Example:** the gateway writes bytes just before the phone disconnects.\
   **Senior follow-up:** define whether delivered means received by one device,
   all devices, or persisted locally.

2. **What if the server saves a message but the sender never receives its ACK?**\
   **Answer:** "The sender retries with the same client message ID; the server
   returns the original result."\
   **Example:** a timeout after commit does not create a second message.\
   **Senior follow-up:** retain deduplication state for the supported retry
   lifetime and reject conflicting payloads.

3. **Can I promise exactly-once delivery?**\
   **Answer:** "Not as a blanket network guarantee. I use retryable delivery
   with deduplication for one logical message in the UI."\
   **Example:** reconnect sync and a live event both contain message 901.\
   **Senior follow-up:** distinguish exactly-once effects from exactly-once
   transmission.

4. **Why not sort messages by the sender's timestamp?**\
   **Answer:** "Device clocks differ and timestamps are not authoritative
   conversation order."\
   **Example:** a phone clock is five minutes ahead.\
   **Senior follow-up:** define one sequence owner and clarify acceptance order
   versus causal or human send order.

5. **What if two regions assign the same conversation sequence?**\
   **Answer:** "That's an ownership bug. A conversation needs serialized writes
   or an explicitly different conflict-resolution design."\
   **Example:** split-brain owners both assign sequence 419.\
   **Senior follow-up:** use fencing during failover and discuss availability
   when coordination is lost.

6. **How does an offline recipient recover messages?**\
   **Answer:** "Fetch durable history after the device's last contiguous
   sequence."\
   **Example:** a device at 418 retrieves 419 onward after reconnecting.\
   **Senior follow-up:** handle pagination, retention gaps, revoked membership,
   and concurrent live delivery.

7. **Why use both a queue and a message database?**\
   **Answer:** "The queue schedules delivery; the database provides durable
   conversation history and recovery."\
   **Example:** an offline device can fetch an old message after its delivery
   event has left the queue.\
   **Senior follow-up:** close the database-to-queue gap with an outbox.

8. **Can a removed group member receive an old queued event?**\
   **Answer:** "Not if the current access policy is enforced at delivery and
   history boundaries."\
   **Example:** a worker rechecks membership instead of trusting an old list.\
   **Senior follow-up:** define whether historical access remains and how E2EE
   key rotation limits future access.

9. **What if a device reads sequence 420 before receiving 419?**\
   **Answer:** "A cumulative contiguous receipt cannot advance past a gap."\
   **Example:** keep the recovery cursor at 418 until 419 is obtained.\
   **Senior follow-up:** distinguish gap-aware sync cursors from product-level
   read semantics.

10. **Is TLS the same as end-to-end encryption?**\
    **Answer:** "No. TLS protects transport, while E2EE keeps content unreadable
    by the server."\
    **Example:** a TLS-protected server can still process plaintext messages.\
    **Senior follow-up:** discuss trusted device keys, group membership changes,
    encrypted media, and loss of server-side content search.

11. **How do you handle a slow recipient connection?**\
    **Answer:** "Bound its output buffer and disconnect or shed ephemeral work
    when it cannot keep up."\
    **Example:** typing events can be dropped; durable messages remain in
    history for catch-up.\
    **Senior follow-up:** prevent one slow client from blocking other users.

12. **How do you scale a conversation with millions of members?**\
    **Answer:** "That exceeds this small-group design and needs a separate
    broadcast/fan-out strategy."\
    **Example:** millions of device deliveries per post dominate work.\
    **Senior follow-up:** compare partitioned delivery, pull-based timelines,
    and the cost of strict per-conversation ordering.
