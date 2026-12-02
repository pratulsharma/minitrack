# System Design: LLM Inference Batching

## How I would open the interview

> “I’ll clarify the latency and throughput goals first. Then I’ll draw the
> simplest request path, show why sending requests to the GPU one at a time
> wastes capacity, and add a batching scheduler. I’ll finish with overload
> handling, scaling, and the trade-offs.”

## 1. Clarify the requirements

I would ask:

- Are users waiting for a complete response, or should we stream tokens?
- What are the latency goals: time to first token, total response time, or both?
- Is there one fixed model and one GPU, or can we scale across GPUs and models?
- Is the batch-size limit measured in requests, tokens, or both?
- Can requests have different priorities or deadlines?
- What should happen when the queue is full?

For this design, I’ll assume:

- The service hosts one fixed language model on one GPU.
- Clients submit prompts and wait for generated responses.
- A batch can contain at most 100 requests, but the scheduler may run a smaller
  batch to control latency.
- Prompt and output lengths vary, so I must also respect GPU memory and a
  maximum token budget.
- Requests have a latency deadline; expired requests should fail clearly rather
  than wait forever.

> “The 100-request maximum is a ceiling, not a goal for every batch. I’ll use a
> token or memory budget as well, because 100 long prompts can be much more
> expensive than 100 short ones.”

## 2. Establish what we optimize

The main measures are:

- **Throughput:** completed requests or generated tokens per second.
- **Time to first token (TTFT):** time from request arrival until the first
  generated token.
- **End-to-end latency:** time until generation finishes.
- **Queue time:** time waiting before the GPU starts processing a request.
- **GPU utilization and memory:** whether the expensive accelerator is busy
  without running out of memory.

> “Batching usually improves throughput by sharing GPU work across requests,
> but waiting to form a batch adds latency. I’ll make that trade-off explicit
> and let the scheduler flush when either the batch is full or a short maximum
> wait expires.”

## 3. Draw the design progressively

### Board 1: one request through one GPU

```mermaid
flowchart LR
    Client[Client] -->|Prompt| Service[Inference service]
    Service -->|Run model| GPU[GPU and model]
    GPU -->|Generated response| Service
    Service -->|Response| Client
```

> “This is the simplest correct system: accept a prompt, run the model, return
> the answer. It works for one request at a time. If many clients arrive
> together, though, they all compete for the same GPU, so I need to manage
> waiting work instead of letting requests overload the model.”

### Board 2: add a bounded request queue

```mermaid
flowchart LR
    Clients[Clients] -->|Prompts| API[Inference API]
    API -->|Admit request| Queue[Bounded request queue]
    Queue -->|One request at a time| GPU[GPU and model]
    GPU -->|Response| API
    API --> Clients
```

> “The queue absorbs short bursts and gives us a place to enforce timeouts and
> overload limits. But if the GPU handles one request at a time, it may be
> underused. I’ll add a scheduler that gathers a small group of compatible
> requests before launching inference.”

### Board 3: dynamically form batches

```mermaid
flowchart LR
    Clients[Clients] -->|Prompts| API[Inference API]
    API -->|Admit| Queue[Bounded request queue]
    Queue --> Scheduler[Batch scheduler]
    Scheduler -->|Batch ready| GPU[GPU and model]
    GPU -->|Responses matched to requests| Scheduler
    Scheduler --> API
    API --> Clients
```

> “The scheduler forms a batch when it reaches its request or token limit, or
> when the oldest request reaches its maximum queue wait. It then sends the
> batch to the GPU and maps each result back to its waiting client. This trades
> a little queueing delay for better throughput. I’ll now make the limits
> reflect variable prompt lengths and protect the service when demand exceeds
> capacity.”

### Board 4: add token budgets, deadlines, and admission control

```mermaid
flowchart LR
    Clients[Clients] -->|Prompt and deadline| API[Inference API]
    API --> Guard[Validate and admission control]
    Guard -->|Accepted request| Queue[Bounded queue]
    Guard -->|Reject or rate-limit| Clients
    Queue --> Scheduler[Scheduler: request cap, token budget, max wait]
    Scheduler -->|Fits GPU memory budget| GPU[GPU and model]
    GPU -->|Response per request| Scheduler
    Scheduler --> API
    API --> Clients
```

> “A request count alone is not enough because prompts differ in size. I’ll cap
> both the number of requests and the total token or memory budget for a batch.
> Admission control rejects or rate-limits work when the queue is full, and
> deadlines prevent stale work from consuming GPU time. I’d also group requests
> of similar prompt lengths where useful, so padding doesn’t waste too much
> computation.”

### Board 5: final first-pass production design

```mermaid
flowchart LR
    Clients[Clients]
    LB[API load balancer]
    API[Inference API instances]
    Admission[Auth, quotas, admission control]
    Router[Model and GPU router]
    Queue[Per-model bounded queues]
    Scheduler[Batch scheduler]
    GPU1[GPU worker 1: model replica]
    GPU2[GPU worker 2: model replica]
    Metrics[Metrics and tracing]

    Clients -->|Prompt; optionally stream| LB
    LB --> API
    API --> Admission
    Admission -->|Reject when overloaded| Clients
    Admission --> Router
    Router --> Queue
    Queue --> Scheduler
    Scheduler -->|Dynamic batch within limits| GPU1
    Scheduler -->|Dynamic batch within limits| GPU2
    GPU1 -->|Request-correlated results| Scheduler
    GPU2 -->|Request-correlated results| Scheduler
    Scheduler --> API
    API -->|Response or token stream| Clients

    API -.-> Metrics
    Scheduler -.-> Metrics
    GPU1 -.-> Metrics
    GPU2 -.-> Metrics
```

> “This keeps API handling separate from GPU execution. The router sends work
> to a model-specific queue; schedulers form batches under request, token,
> memory, and wait-time limits. GPU workers return results correlated to
> requests. I’d begin with one worker for the stated one-GPU case, and add
> replicas only when measured demand and hardware allow. Metrics let me tune
> throughput without losing sight of queue time and latency.”

## 4. Explain the scheduling policy

A simple scheduler can use two flush conditions:

1. **Batch is ready by size:** it reaches the request cap, token budget, or
   another safe capacity limit.
2. **Batch is ready by time:** the oldest request has waited its maximum
   batching delay.

Whichever comes first triggers execution. The delay should be tuned against
measured traffic and latency targets; one fixed value is not right for every
model or workload.

For a basic model-serving setup, the server can dynamically batch requests
before an inference call. For autoregressive text generation, requests have
different output lengths and complete at different times. A more advanced
runtime may use **continuous batching**: completed requests leave the active
batch and waiting requests can enter between generation steps, rather than
waiting for every request in a fixed batch to finish.

> “I’ll start with dynamic batching because it is easy to reason about. If
> variable-length generation leaves the GPU idle while other requests wait,
> continuous batching is a deeper optimization I’d evaluate with the chosen
> inference runtime.”

## 5. Reliability and overload behavior

- **Bound every queue.** An unlimited queue turns overload into unbounded
  latency and memory use.
- **Return explicit overload responses.** Use a clear retryable error or
  backpressure signal rather than silently dropping work.
- **Honor cancellation and deadlines.** If the client disconnects before
  execution, cancel work when safe; if execution has begun, check whether the
  GPU runtime supports cancellation.
- **Isolate failures.** A crashed GPU worker should not take down API instances.
  Health checks can remove it from routing while it recovers.
- **Use circuit breakers and timeouts.** Avoid retry storms against an already
  overloaded GPU fleet.
- **Track queue age and depth.** Queue length alone is not enough; the age of
  the oldest request shows whether latency goals are being missed.

## 6. Trade-offs and deep dives

- **Larger batches vs. lower latency:** Larger batches can improve throughput,
  but waiting to fill them increases queue time and may worsen tail latency.
- **Request count vs. token budget:** Request counts are simple; token and
  memory budgets better reflect variable prompt lengths.
- **FIFO vs. priorities:** FIFO is fair and easy to explain. Priority queues
  can serve premium or deadline-sensitive traffic sooner, but can starve
  lower-priority requests unless fairness is designed in.
- **One model queue vs. separate queues:** Separate model queues avoid mixing
  incompatible work, but can leave capacity idle if traffic is uneven.
- **More GPU replicas vs. batching:** Replicas increase parallel capacity but
  cost more and may reduce each device's batch density.
- **Streaming vs. complete responses:** Streaming improves perceived
  responsiveness and requires holding a connection while generation proceeds.
- **Retries:** Retrying inference can duplicate cost and work. Use request IDs
  and clear retry semantics; do not retry indefinitely.

## 7. A concise closing summary

> “I’d use a bounded queue and a scheduler that forms dynamic batches based on
> both a maximum batch size or token budget and a maximum wait time. This
> improves GPU throughput while putting a limit on added latency. Admission
> control, deadlines, and queue metrics protect the service under overload.
> I’d start with the simplest dynamic batching supported by the runtime, then
> measure whether continuous batching, more replicas, or priority scheduling
> are justified.”

## Most-asked trick and deep-dive questions

1. **Why not wait until all 100 slots are filled?**  
   Traffic may not fill the batch quickly, so requests could wait too long.
   Flush when a size/token limit is reached **or** the maximum batching delay
   expires.

2. **Is “100 requests” a safe batch limit?**  
   Not by itself. A batch of long prompts can consume far more memory than a
   batch of short prompts. Enforce token and GPU-memory limits as well.

3. **What is the difference between throughput and latency?**  
   Throughput is work completed per unit time. Latency is how long one request
   takes. A design can improve throughput while making an individual request
   wait longer to join a batch.

4. **Which latency should I measure for a streaming LLM?**  
   Measure queue time, time to first token, inter-token latency, and total
   completion time. A single average end-to-end number can hide a poor user
   experience.

5. **How do you handle a full queue?**  
   Apply backpressure: reject, rate-limit, or return a retryable overload
   response. Bound waiting time and queue capacity; do not allow unbounded
   accumulation.

6. **What is continuous batching, and when would you use it?**  
   It updates the active generation batch as requests finish and new requests
   arrive, rather than waiting for the entire fixed batch to finish. It is
   useful for variable-length generation when supported by the serving runtime.

7. **How do you prevent a long prompt from blocking many short prompts?**  
   Enforce prompt limits, consider grouping by sequence length, and use
   scheduling policies that balance fairness and utilization. Any prioritizing
   policy should have starvation protections.

8. **How do you scale beyond one GPU?**  
   Add model replicas and route requests to healthy workers, while preserving
   per-model queues and monitoring queue imbalance. Large models may require
   multiple GPUs per replica, which changes placement and failure handling.

9. **What if one GPU worker crashes mid-request?**  
   Detect it through health checks and timeouts, fail affected requests
   explicitly, and route new work elsewhere. Retrying depends on idempotency,
   deadlines, and whether the generation can be safely restarted.

10. **What metric tells you to add capacity?**  
    Look at sustained queue age, queue time, rejected requests, TTFT and
    completion-time percentiles, and GPU utilization together. Utilization
    alone does not say whether users are meeting latency goals.

## Further reading

- [NVIDIA Triton: Dynamic Batching](https://github.com/triton-inference-server/server/blob/main/docs/user_guide/batcher.md)
- [Hugging Face Transformers: Continuous Batching Architecture](https://github.com/huggingface/transformers/blob/main/docs/source/en/continuous_batching_architecture.md)
- [UPenn Career Services: AI Engineer Interview Questions (2026)](https://careerservices.upenn.edu/blog/2026/06/25/45-ai-engineer-interview-questions-answers-2026-guide/)
