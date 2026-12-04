# System Design Interview Guide: Application Server Scaling

**Case study:** A URL shortener using Node.js, PostgreSQL, Redis and AWS EC2.

This guide covers capacity estimation, server sizing, load testing, resource monitoring, load balancing, auto scaling, bottleneck diagnosis and fault tolerance. All workload numbers, benchmark results and startup times are illustrative, not measured production results. AWS configuration examples are conceptual unless explicitly marked as commands.

> **Core principle:** Estimate demand, measure sustainable capacity under realistic traffic, provision headroom and redundancy, and scale the resource that is actually constrained.

## Contents

1. [Workload and capacity estimation](#1-workload-and-capacity-estimation)
2. [CPU, concurrency and instance sizing](#2-cpu-concurrency-and-instance-sizing)
3. [Load testing and monitoring](#3-load-testing-and-monitoring)
4. [Server count, load balancing and availability](#4-server-count-load-balancing-and-availability)
5. [AWS auto scaling and request-based metrics](#5-aws-auto-scaling-and-request-based-metrics)
6. [Database and cache bottlenecks](#6-database-and-cache-bottlenecks)
7. [Practical lab](#7-practical-lab)
8. [Interview rapid-fire questions and cheat sheet](#8-interview-rapid-fire-questions-and-cheat-sheet)

---

## 1. Workload and capacity estimation

### Q1. What does an application server actually do in a URL shortener?

**Answer:** The server accepts a long URL, validates it, generates a unique identifier, encodes that identifier (for example, Base62), stores the mapping, and returns the short URL. For redirects, it looks up the short code and returns an HTTP redirect to the original URL.

```mermaid
flowchart LR
    U[Client] -->|POST /shorten| A[Node.js API]
    A --> V[Validate URL]
    V --> I[Generate unique ID]
    I --> B[Base62 encode]
    B --> D[(PostgreSQL)]
    D -->|Insert confirmed| A
    A -->|201 Created: short URL| U
```

Example: decimal ID 125 becomes `21` if the alphabet is `0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz` (2 × 62 + 1). Base62 is encoding, not hashing or encryption. It preserves uniqueness if the original IDs are unique. With random codes, enforce a unique constraint and retry collisions. Multiple app servers must share a collision-safe ID strategy, such as a database sequence on a single writable database or a distributed ID generator.

Redirect path:

```mermaid
sequenceDiagram
    participant C as Client
    participant A as Application
    participant R as Redis
    participant D as PostgreSQL
    C->>A: GET /21
    A->>R: GET 21
    alt Cache hit
        R-->>A: Original URL
    else Cache miss
        R-->>A: Not found
        A->>D: SELECT long_url WHERE code = 21
        D-->>A: URL or not found
        A->>R: Cache URL with TTL if found
    end
    A-->>C: HTTP 302 + Location (or 404)
```

Base62 computation is typically cheap relative to network/database operations. Choose 301/302 and cache behavior based on whether links can change and whether redirects must be counted.

### Q2. How do I estimate incoming traffic in an interview?

**Answer:** Convert business requirements into average requests per second (RPS), then estimate peak traffic. Separate operations with different resource costs.

| Requirement | Example |
|---|---:|
| URL creations/day | 10,000,000 |
| Redirects/day | 100,000,000 |
| Read/write ratio | 10:1 |
| Seconds/day | 86,400 |
| Assumed peak multiplier | 5× |

```text
Average writes = 10,000,000 / 86,400 = 115.74 RPS
Average reads  = 100,000,000 / 86,400 = 1,157.41 RPS
Average total  = 1,273.15 RPS
Peak total     = 1,273.15 × 5 ≈ 6,366 RPS
Peak writes    ≈ 579 RPS
Peak reads     ≈ 5,787 RPS
```

Earlier examples used 6,365 RPS by rounding the average first; the difference is immaterial to sizing. A 5× multiplier is an assumption, not a universal standard. Real systems use observed hourly peaks, seasonality, burstiness and growth forecasts. Read and write peaks need not coincide.

### Q3. Why is number of users alone insufficient for sizing?

**Answer:** One million registered users may generate almost no simultaneous requests, while 10,000 active users may create enormous traffic. Determine active users, requests per user, request duration, operation mix, payload sizes and peak concurrency.

Example: 10,000 active users making one request every ten seconds generate approximately 1,000 RPS. Ten requests per second each would generate 100,000 RPS.

### Q4. What performance requirements should I establish first?

**Answer:** Define latency, availability, throughput, and acceptable error rate before choosing infrastructure. For this example, assume p95 latency ≤ 100 ms, error rate < 0.1%, and peak throughput around 6,366 RPS. These are illustrative service-level objectives (SLOs), not contractual SLAs. An SLA is a service commitment; an SLI is a measured indicator; an SLO is its target.

p95 means 95% of measured requests complete within the reported latency. p99 captures more of the slow tail. Specify whether latency is client-observed or server-side and measure successful and failed requests appropriately.

## 2. CPU, concurrency and instance sizing

### Q5. What is the difference between CPU time and wall-clock response time?

**Answer:** CPU time is time actually spent executing instructions. Wall-clock time includes CPU work, network/database waits, queuing, scheduling and other delays.

```mermaid
gantt
    title Illustrative request timeline (milliseconds)
    dateFormat SSS
    axisFormat %L
    section Request
    CPU validation :a, 000, 1ms
    Database/network wait :b, after a, 18ms
    CPU response work :c, after b, 1ms
```

| Component | Time |
|---|---:|
| CPU work | 2 ms |
| I/O wait | 18 ms |
| Total elapsed time | 20 ms |

The CPU can work on other requests during asynchronous I/O. Waiting on a remote database does not necessarily show up as Linux CPU `%iowait` (that primarily concerns local block I/O accounting).

### Q6. How do I theoretically calculate CPU-limited throughput?

**Answer:** A vCPU supplies approximately 1,000 milliseconds of CPU time per second. If each request consumes 2 ms of CPU time:

```text
One vCPU at 100% = 1000 / 2 = 500 RPS
Four vCPUs at 100% = 4 × 500 = 2,000 RPS
Four vCPUs at 60% = 2,000 × 0.60 = 1,200 RPS

CPU-limited RPS = vCPUs × 1000 × target utilization / CPU ms per request
```

This assumes all cores are effectively used, approximately constant CPU cost, and no tighter memory, network, thread, event-loop or downstream bottleneck. vCPU performance varies across instance architectures. The 60% target is an example, not a rule.

If CPU work costs 4 ms instead of 2 ms, the same server at 60% handles an estimated 600 RPS. If eight vCPUs can be used effectively, 2 ms per request implies 2,400 RPS at 60%.

### Q7. Why doesn't 20 ms response time mean the server can handle only 50 RPS?

**Answer:** That would be the throughput of one serial request slot with no overlap. Asynchronous or multithreaded servers can have many requests in progress. Little's Law relates average concurrency, throughput and average elapsed time in a stable system:

```text
L = λ × W
1,200 RPS × 0.020 seconds = 24 average in-flight requests
1,200 RPS × 0.100 seconds = 120 average in-flight requests
```

Use mean latency, not p95, in Little's Law. The equation describes stable flow, not an overload guarantee. Rising in-flight work or queues can signal saturation even with low CPU.

### Q8. How does Node.js use multiple CPU cores?

**Answer:** A single Node.js process generally runs JavaScript on one main event-loop thread. Some native operations run on libuv worker threads or other runtime threads; CPU-intensive JavaScript does not automatically parallelize across all cores.

```mermaid
flowchart TB
    subgraph S[Single process on 4 vCPUs]
        P[JS event loop] --> C1[One logical core at a time]
        C2[Other cores available for OS and runtime work]
    end
    subgraph M[Multi-process configuration]
        L[Request distribution] --> W1[Worker 1]
        L --> W2[Worker 2]
        L --> W3[Worker 3]
        L --> W4[Worker 4]
    end
```

Use multiple Node processes (cluster/PM2), containers, or worker threads for suitable CPU-heavy tasks. The OS can migrate threads across cores; a core is not necessarily permanently assigned to one process. Four worker processes each configured with a pool of 20 DB connections could open up to 80 connections per instance.

Example: one JS thread saturates a core while the other three cores are mostly idle. Overall CPU can be only about 25–30%, despite an event-loop bottleneck. Monitor process CPU, per-core usage and event-loop delay.

### Q9. How should I select an EC2 instance family and size?

**Answer:** Start with a representative general-purpose instance and benchmark. Determine the first constrained resource and compare performance per dollar across sizes/families.

| Family | Typical workload |
|---|---|
| T | Burstable, low or intermittent CPU; watch CPU credits and possible surplus charges |
| M | General-purpose APIs and balanced workloads |
| C | CPU-intensive computing, compression, encoding |
| R | Memory-intensive workloads, large caches |
| G/P | GPU-oriented inference, graphics or training, depending on model |

For a URL shortener, start with a small general-purpose candidate (e.g., 2–4 vCPUs), then measure. A hypothetical 4-vCPU, 8-GiB machine was used in the CPU calculation; not every M-family size has that ratio. Check actual specifications for CPU architecture, RAM, network throughput, EBS bandwidth, price and regional availability. ARM/Graviton requires compatible application and native dependencies.

| Candidate (hypothetical) | Safe RPS | Hourly price | RPS per dollar/hour |
|---|---:|---:|---:|
| A: 2 vCPU | 650 | $0.10 | 6,500 |
| B: 4 vCPU | 1,200 | $0.20 | 6,000 |
| C: 8 vCPU | 2,100 | $0.40 | 5,250 |

Candidate A appears more cost-efficient for compute alone, but compare total fleet cost, resilience, connections, management overhead and tail latency. Prices are fictional, not AWS quotes.

### Q10. What is vertical versus horizontal scaling?

**Answer:** Vertical scaling increases resources of a server (CPU/RAM); horizontal scaling increases the number of servers. Stateless APIs are good candidates for horizontal scaling, which also enables redundancy. Vertical scaling may be simpler but can require replacement or downtime and has size limits.

```mermaid
flowchart LR
    subgraph V[Vertical scaling]
        S[2 vCPU / 4 GiB] --> B[8 vCPU / 16 GiB]
    end
    subgraph H[Horizontal scaling]
        O[One server] --> L[Load balancer]
        L --> A1[Server 1]
        L --> A2[Server 2]
        L --> A3[Server 3]
    end
```

## 3. Load testing and monitoring

### Q11. How do I determine real server capacity rather than guessing?

**Answer:** Deploy a production-like version, then use JMeter, Locust or k6 to generate realistic load. Run the generator on a separate machine. Ramp gradually, hold each level long enough for stable measurements, and observe both client performance and server resource usage. Include the actual database, cache behavior, request mix, payloads, connection reuse and realistic data volume.

```mermaid
flowchart LR
    L[Load generator: Locust / JMeter] -->|HTTP traffic| A[Application server]
    A --> D[(Database)]
    A --> R[(Redis)]
    L -->|RPS, latency, errors| O[Correlate results]
    A -->|CPU, RAM, I/O, queues| O
    D -->|CPU, queries, connections| O
    R -->|Hit rate, memory, latency| O
```

Example benchmark (CPU-bound scenario):

| Completed RPS | CPU | RAM | p95 latency | Error rate |
|---:|---:|---:|---:|---:|
| 100 | 5% | 22% | 22 ms | 0% |
| 500 | 25% | 26% | 28 ms | 0% |
| 1,000 | 50% | 35% | 45 ms | 0% |
| 1,200 | 60% | 42% | 65 ms | 0% |
| 1,500 | 75% | 58% | 120 ms | 0.1% |
| 1,800 | 90% | 72% | 350 ms | 1% |
| 2,000 | 100% | 85% | 1,200 ms | 5% |

```mermaid
xychart-beta
    title "Hypothetical latency curve"
    x-axis "RPS" [100, 500, 1000, 1200, 1500, 1800, 2000]
    y-axis "p95 milliseconds" 0 --> 1200
    line [22, 28, 45, 65, 120, 350, 1200]
```

The latency rises nonlinearly near saturation because queues build up. Choose 1,200 RPS as an initial safe planning capacity in this example. The exact SLO boundary is somewhere between tested points and requires additional measurement.

### Q12. What do JMeter and Locust measure? Can they measure server CPU, RAM and I/O?

**Answer:** They primarily generate load and measure request throughput, latency, failures and concurrency. Monitoring the remote server requires additional instrumentation or an agent. Locust's own CPU/RAM statistics describe the load generator, not the system under test.

| Metric | JMeter | Locust | Monitoring system |
|---|---|---|---|
| RPS, latency, errors | Yes | Yes | With instrumentation |
| Remote CPU/RAM | PerfMon plugin + agent | External/custom integration | Yes |
| Remote disk/network I/O | PerfMon plugin + agent | External/custom integration | Yes |
| Event-loop delay, DB wait | Application instrumentation | Application instrumentation | Exported application metrics |

### Q13. How do I configure JMeter PerfMon?

**Answer:** Install JMeter Plugins Manager, then the PerfMon Metrics Collector. Install the compatible PerfMon Server Agent on the application server. Start it with `./startAgent.sh` on Linux. Add the collector to the test plan and specify host, port (commonly 4444) and metrics such as CPU, Memory, Disk I/O and Network I/O. Restrict agent access to trusted private/test infrastructure; do not expose it publicly.

```mermaid
flowchart LR
    J[JMeter HTTP sampler] -->|API requests| A[Node.js API]
    P[PerfMon collector] -->|Metrics connection: 4444| S[PerfMon server agent]
    S --> M[OS resource counters]
```

Test plan: Thread Group → HTTP Request, Summary Report, PerfMon Metrics Collector. Run heavy tests in non-GUI mode and avoid expensive listeners during the test. Verify agent compatibility with the OS and JMeter version.

### Q14. Which Linux tools monitor resources?

**Answer:** On an Ubuntu test server, install `htop` and `sysstat` if needed:

```bash
sudo apt update
sudo apt install htop sysstat
```

| Command | What to inspect |
|---|---|
| `top` / `htop` | Host CPU, per-process CPU and RAM, per-core view |
| `mpstat -P ALL 1` | Per-core user/system/idle/steal/iowait |
| `free -h` | Available memory, swap |
| `vmstat 1` | Runnable tasks, swap activity, CPU and I/O |
| `iostat -xz 1` | Disk IOPS, throughput, queue depth, latency |
| `sar -n DEV 1` | Network interface throughput |
| `pidstat -u -r -d 1` | Per-process CPU, memory and disk I/O |
| `ss -s` | Socket summary |
| `docker stats` | Container CPU, RAM, network and block I/O |

For sustained logs: `mpstat -P ALL 1 > cpu.log` and `iostat -xz 1 > disk.log` in separate terminals. Stop with Ctrl-C. Container metrics and host metrics have different resource limits; check cgroup throttling and limits.

### Q15. How do I interpret CPU and RAM utilization?

**Answer:** CPU utilization is the proportion of CPU time spent non-idle over a sampling interval (exact accounting depends on the metric). Inspect user/system CPU, per-core saturation, run queue, steal time and container throttling. For memory, prefer available memory and pressure indicators rather than raw free memory; Linux uses spare RAM for reclaimable cache. Inspect process RSS, heap, GC, swap activity and OOM events.

Example: four cores at 100%, 5%, 3%, 4% average to 28%. This could indicate one saturated execution thread despite low average CPU. If RSS grows without stabilizing across a long soak test, investigate a memory leak; growth alone is not proof because caches and heap expansion can be normal.

### Q16. How do I interpret I/O utilization?

**Answer:** I/O is not one universal percentage. Separate disk, network and remote dependency waits.

| Disk metric | Meaning |
|---|---|
| `r/s`, `w/s` | Read/write operations per second (IOPS) |
| Read/write MB/s | Throughput; output units depend on tool options |
| `await` | Average I/O completion time, including queueing |
| `aqu-sz` | Average outstanding I/O queue length |
| `%util` | Fraction of elapsed time device was busy |

Example: disk A has 2.5 ms await and 35% busy time; disk B has 45 ms await and 98% busy time. B deserves investigation. Modern SSDs can process requests in parallel, so `%util` alone does not establish saturation. Compare provisioned IOPS/throughput, latency and queue depth.

For network, examine bytes/s against effective instance bandwidth, packet rate, errors, retransmissions and connection latency. For remote PostgreSQL/Redis, measure query latency, pool wait and active connections; low local disk activity does not mean remote I/O is healthy.

### Q17. How do I empirically estimate CPU milliseconds per request?

**Answer:** Measure CPU utilization at idle and under a stable workload. Subtract baseline usage and divide consumed CPU time by completed RPS.

```text
CPU ms/request = vCPUs × 1000 × (loaded fraction − idle fraction) / completed RPS
4 vCPUs, 60% loaded, 0% baseline, 1,200 RPS:
4 × 1000 × 0.60 / 1200 = 2 ms/request
With 5% idle baseline: 4 × 1000 × 0.55 / 1200 = 1.83 ms/request
```

For better isolation use process CPU time counters across a timed interval, sum workers, subtract background work, and divide by completed requests. For example, 120 CPU seconds consumed during a 60-second interval with 60,000 completions gives 2 ms/request. This is an average for that workload mix, not individual endpoint latency. Use profiling or endpoint-specific tests to find expensive functions.

### Q18. How does CloudWatch monitor EC2?

**Answer:** EC2 provides CPU utilization, network counters and status checks by default, with some storage metrics depending on volume/device. EBS has its own volume metrics. Basic EC2 monitoring commonly uses five-minute periods; detailed monitoring provides one-minute periods for supported metrics. Guest memory, swap, filesystem and process metrics generally require CloudWatch Agent configuration.

| Metric | Source |
|---|---|
| CPU, network, status | EC2 / CloudWatch |
| Guest RAM, swap, filesystem | CloudWatch Agent |
| Volume IOPS, throughput, queue | EBS / CloudWatch |
| HTTP request count and target response time | ALB / CloudWatch |
| DB CPU, connections, storage | RDS metrics if using RDS |

CloudWatch alarms can notify operators and support scaling policies. Use shorter sampling periods where needed; collection intervals and custom metrics can affect cost.

### Q19. How do Prometheus, Node Exporter and Grafana work together?

**Answer:** Node Exporter exposes Linux host metrics (usually port 9100). Prometheus periodically scrapes and stores them as time series. Grafana queries Prometheus and renders dashboards. Application metrics require additional instrumentation, such as Node.js `prom-client`; container metrics may require cAdvisor or platform monitoring. PostgreSQL and Redis have separate exporters/instrumentation.

```mermaid
flowchart LR
    L[Locust] --> A[Node.js API]
    A --> D[(PostgreSQL)]
    N[Node Exporter: host metrics] -->|Exposes metrics| P[Prometheus]
    A -->|App metrics endpoint| P
    D --> E[DB exporter]
    E --> P
    P --> G[Grafana dashboards]
```

Arrows into Prometheus represent metrics flow; Prometheus initiates the HTTP scrape. Example PromQL expressions (apply instance/job filters in real deployments):

```promql
# Average non-idle CPU percentage (includes non-idle accounting modes)
100 * (1 - avg by(instance)(rate(node_cpu_seconds_total{mode="idle"}[1m])))
# Memory utilization based on available RAM
100 * (1 - node_memory_MemAvailable_bytes / node_memory_MemTotal_bytes)
# Disk read IOPS
rate(node_disk_reads_completed_total[1m])
# Network receive bytes/s
rate(node_network_receive_bytes_total[1m])
```

Choose a scrape interval appropriate for the test, e.g., five seconds in a controlled lab. Rate windows should contain multiple samples. Secure monitoring endpoints and correlate clocks across hosts.

### Q20. How do I know if my load generator is the bottleneck?

**Answer:** Compare offered versus achieved load; inspect generator CPU, network and errors. Run distributed workers if needed. A closed-loop user simulation waits for responses and can unintentionally reduce offered RPS as latency rises (coordinated omission). An arrival-rate/open-loop test can better model an independent stream of requests. Check dropped iterations, timeouts, queueing and achieved throughput. Test ramp, steady-state, stress, spike and soak behavior separately.

## 4. Server count, load balancing and availability

### Q21. How many application servers should I provision?

**Answer:** Divide peak offered traffic by sustainable per-instance capacity and round up. For the benchmark of 1,200 safe RPS per server:

```text
ceil(6366 / 1200) = 6 instances
6 × 1200 = 7200 safe RPS
```

Six is the capacity-only estimate assuming roughly balanced traffic and a scalable downstream system. For N+1 redundancy, provision seven. After one fails, six remain and still meet the estimated peak. With seven healthy instances, average load is approximately 909 RPS each.

### Q22. When do I introduce a load balancer?

**Answer:** Generally when multiple interchangeable application servers need a common endpoint. A load balancer can also be useful with one instance for TLS termination and future expansion. High availability can justify two instances even at 10 RPS; do not wait for CPU saturation to remove a single point of failure.

```mermaid
flowchart TB
    C[Clients] --> L[Application Load Balancer]
    subgraph AZ1[Availability Zone A]
        A1[App 1]
        A2[App 2]
    end
    subgraph AZ2[Availability Zone B]
        A3[App 3]
        A4[App 4]
    end
    L --> A1 & A2 & A3 & A4
    A1 & A2 & A3 & A4 --> D[(Shared database)]
```

Four instances here illustrate placement, not the six/seven-instance estimate. ALB provides HTTP/HTTPS routing, TLS termination, health checks and traffic distribution. Keep servers stateless: store shared durable data in a database and sessions externally or use suitable stateless tokens. Avoid depending on local disk or in-memory state for correctness. An ALB does not automatically make the database highly available.

### Q23. Is N+1 enough for availability-zone failure?

**Answer:** Not necessarily. Seven instances split 4/3 across two AZs could lose four, leaving three. To maintain 6,366 RPS with 1,200 safe RPS each, six must remain. With equal placement in two AZs and full peak AZ-failure tolerance, provision six in each (12 total), or use a different resilience strategy. Balance cost against recovery and degraded-service requirements. Database redundancy, health checks and deployment surge capacity also matter.

### Q24. What happens when a server fails or is removed?

**Answer:** The load balancer detects unhealthy targets via health checks and routes new requests to healthy ones. In-flight requests can still fail. Auto Scaling replaces failed capacity; configure readiness checks and graceful deregistration/connection draining during scale-in or deployment. Clients should retry transient failures with bounded exponential backoff and jitter. Writes should have idempotency protection where appropriate (e.g., an idempotency key for URL creation).

## 5. AWS auto scaling and request-based metrics

### Q25. What is auto scaling and when should it trigger?

**Answer:** EC2 Auto Scaling maintains a desired fleet size between minimum and maximum limits. Target tracking tries to keep a selected metric near a target value. An example CPU policy targets 60%, but only if CPU tracks demand reliably. Add capacity before the service violates its latency/error objectives.

### Q26. Why is CPU not always the best scaling metric for a URL shortener?

**Answer:** I/O-heavy applications may wait on network/database operations while CPU remains relatively idle. A CPU policy can miss exhausted connection pools, request queues or concurrency limits.

Separate illustrative I/O-heavy benchmark (not the same workload as the CPU-bound benchmark in Q11):

| Offered RPS | CPU | p95 latency | DB pool utilization |
|---:|---:|---:|---:|
| 400 | 8% | 20 ms | 25% |
| 800 | 16% | 35 ms | 50% |
| 1,200 | 24% | 65 ms | 75% |
| 1,600 | 32% | 250 ms | 100% |
| 2,000 | 40% | 900 ms | 100% |

```mermaid
xychart-beta
    title "I/O-heavy workload: p95 exceeds SLO while CPU stays low"
    x-axis "Offered RPS" [400, 800, 1200, 1600, 2000]
    y-axis "p95 milliseconds" 0 --> 1000
    line [20, 35, 65, 250, 900]
    line [100, 100, 100, 100, 100]
```

The CPU never reaches 60% in this scenario. Request-based scaling may help when per-instance pools or concurrency are the bottleneck AND downstream services have spare capacity. If the shared DB is saturated, adding application instances can worsen the problem.

### Q27. What does ALBRequestCountPerTarget mean?

**Answer:** A target is a registered backend (here, an EC2 instance). AWS provides the predefined EC2 Auto Scaling metric `ALBRequestCountPerTarget`, expressed as average requests per target over a one-minute interval for target tracking. The corresponding ALB CloudWatch metric is `RequestCountPerTarget` (its meaningful statistic is `Sum`, despite representing an average across targets).

```text
Target RPS per instance = 1200
Target requests per instance per minute = 1200 × 60 = 72,000
```

It is NOT a rate limit, not total requests across the group, and not an instruction to reject the 72,001st request. It is a control target for scaling. The per-target value is an average, so individual targets may receive uneven traffic. ALB counts requests routed to targets, not necessarily all attempted client requests.

```mermaid
flowchart TB
    C[3600 RPS / 216000 requests per minute] --> L[ALB]
    L --> A[Target 1: 1200 RPS]
    L --> B[Target 2: 1200 RPS]
    L --> D[Target 3: 1200 RPS]
```

### Q28. How does request-based scaling calculate the number of servers?

**Answer:** Conceptually:

```text
Required instances = ceil(total incoming RPS / target RPS per instance)
```

At 3,600 RPS with three instances, each gets about 1,200 RPS. When traffic increases to 6,000 RPS, each initially gets about 2,000 RPS (120,000/min). The simplified target-tracking equilibrium is five instances, each handling 1,200 RPS.

```mermaid
flowchart TB
    M[6000 RPS across 3 targets] --> X[2000 RPS per target]
    X --> Y[Metric: 120000 requests/min per target]
    Y --> Z[Target tracking: desired 72000]
    Z --> N[Conceptually add 2 instances]
    N --> H[Instances ready and healthy]
    H --> F[5 targets: 1200 RPS each]
```

Actual AWS behavior is asynchronous and influenced by CloudWatch evaluation periods, warm-up, rounding, health, registered targets and min/max limits. It need not launch exactly two at once.

| Incoming RPS | At 1,200 RPS target | At 1,000 RPS target |
|---:|---:|---:|
| 600 | 2 minimum | 2 minimum |
| 3,600 | 3 | 4 |
| 6,000 | 5 | 6 |
| 6,366 | 6 | 7 |
| 12,000 | 10 | 12 |

Counts do not include extra fault-tolerance capacity. Min=2 assumed.

### Q29. Why scale before reaching the performance limit?

**Answer:** New instances need time to start. Suppose 1,400 RPS is the measured SLO limit and 1,000 RPS is the scaling target. Headroom is 400 RPS per server, or 400/1,400 = 28.6% of the limit. The AWS target becomes 60,000 requests/min per target. Relative to current target load, that is 40% extra capacity.

```text
0                  1000             1400                  2000 RPS
|--- normal load ---|--- headroom ---|------ overload ------|
                    scale target     measured SLO boundary
```

These are alternative thresholds to the earlier 1,200 example. With a 1,000 RPS operational target, peak 6,366 RPS requires seven capacity-only instances; eight if one instance must fail while keeping load at or below 1,000 RPS.

### Q30. What is the difference between startup, readiness, health-check grace period and warm-up?

**Answer:** Startup is the actual time to boot and initialize an instance. Readiness means it can serve requests correctly. ALB health checks determine routing eligibility. Health-check grace period delays certain Auto Scaling health-based replacement decisions after launch. Default instance warm-up helps scaling policies account for new capacity and avoid premature scale-in while metrics stabilize. These are different settings; warm-up does not itself prevent ALB from routing to a healthy target.

```mermaid
sequenceDiagram
    participant CW as CloudWatch
    participant AS as Auto Scaling
    participant EC as New EC2
    participant LB as ALB
    CW->>AS: Sustained metric above target
    AS->>EC: Launch instance
    Note over EC: Boot OS, start Node, initialize DB pool
    AS->>LB: Register target during launch workflow
    LB->>EC: Health checks
    EC-->>LB: Ready / healthy
    LB->>EC: Route traffic
    Note over AS,EC: Warm-up affects scaling calculations
```

Illustrative timing after launch request: 0–10s provisioning, 10–30s boot, 30–40s app startup, 40–45s DB initialization, 45–60s health/readiness. Actual times can be much longer, and detection time precedes launch. Bake dependencies into an AMI/container image; measure actual time-to-ready. Use health checks that validate readiness without creating excessive downstream load.

### Q31. What if traffic suddenly jumps from 3,000 to 12,000 RPS?

**Answer:** Three servers at 1,000 target RPS initially face about 4,000 RPS each. Even if Auto Scaling eventually launches nine more, existing servers may queue, time out or reject traffic until capacity is ready. Reactive scaling is not instantaneous.

```mermaid
xychart-beta
    title "Illustrative spike and delayed capacity"
    x-axis "Seconds" [0, 15, 30, 45, 60, 75, 90, 120]
    y-axis "RPS" 0 --> 12000
    line [3000, 3000, 12000, 12000, 12000, 12000, 12000, 12000]
    line [3000, 3000, 3000, 3000, 3000, 3000, 12000, 12000]
```

First line = demand; second = safe provisioned capacity. Timing is invented for illustration, not AWS launch guarantees. Mitigate with baseline headroom, scheduled scaling before known events, predictive scaling for recurring demand, warm pools, CDN/cache for popular redirects, bounded queues, load shedding, rate limits, and retry backoff. Consider returning 429 for rate limiting or 503 for overload with appropriate Retry-After behavior. Do not allow unbounded queues to destroy latency and memory.

### Q32. How would I configure AWS Auto Scaling for this service?

**Answer:** Create a launch template, target group, ALB, and Auto Scaling Group across at least two AZs. Attach target group, configure health checks, monitoring and target tracking. In the EC2 console, use Auto Scaling Groups → Automatic scaling → dynamic scaling policy (labels may vary).

| Setting | Illustrative value |
|---|---|
| Minimum | 2 |
| Initial desired capacity | 2 |
| Maximum | 20, only if DB and budgets permit |
| Policy | Target tracking |
| Predefined metric | ALBRequestCountPerTarget |
| Target value | 60,000 (1,000 RPS per instance) |
| Default instance warm-up | 60 seconds, validate in practice |

Alternative CPU target tracking uses `ASGAverageCPUUtilization` with `TargetValue: 60`. For request tracking, the predefined metric specification also needs an ALB/target-group resource label.

Illustrative CloudFormation fragment (requires existing logical resources `AppLaunchTemplate`, `AppALB`, `AppTargetGroup` and `PrivateSubnetIds` parameter):

```yaml
AppASG:
  Type: AWS::AutoScaling::AutoScalingGroup
  Properties:
    MinSize: '2'
    MaxSize: '20'
    DesiredCapacity: '2'
    DefaultInstanceWarmup: 60
    HealthCheckType: ELB
    HealthCheckGracePeriod: 120
    VPCZoneIdentifier: !Ref PrivateSubnetIds
    LaunchTemplate:
      LaunchTemplateId: !Ref AppLaunchTemplate
      Version: !GetAtt AppLaunchTemplate.LatestVersionNumber
    TargetGroupARNs:
      - !Ref AppTargetGroup
RequestScalingPolicy:
  Type: AWS::AutoScaling::ScalingPolicy
  Properties:
    AutoScalingGroupName: !Ref AppASG
    PolicyType: TargetTrackingScaling
    TargetTrackingConfiguration:
      TargetValue: 60000
      PredefinedMetricSpecification:
        PredefinedMetricType: ALBRequestCountPerTarget
        ResourceLabel: !Join ['/', [!GetAtt AppALB.LoadBalancerFullName, !GetAtt AppTargetGroup.TargetGroupFullName]]
```

This is a fragment, not a complete deployable stack. Validate resource properties against AWS docs and test in a non-production account. Max capacity should account for DB connections, instance quotas, cost and failure scenarios.

### Q33. Can I use multiple scaling metrics?

**Answer:** Yes. For example CPU and ALB requests per target. With multiple target-tracking policies, EC2 Auto Scaling generally scales out if any policy requires it and scales in only when all enabled scale-in policies agree. Choose metrics that change roughly in proportion to load per instance. Latency/error rate are crucial guardrails but may not be suitable standalone target-tracking metrics because they need not decrease proportionally with fleet size.

| Workload | Candidate scaling signal |
|---|---|
| CPU-heavy processing | CPU utilization |
| Predictable HTTP API | Request count per target |
| I/O-heavy API | Requests per target or in-flight work per instance |
| SQS consumer | Backlog per worker, age of oldest message |
| WebSocket service | Active connections per instance, message rate |
| AI inference | GPU pressure, inference queue, tokens/sec |
| Memory-heavy service | Memory pressure, if proportional to load |

For a queue, a useful backlog target can be estimated as acceptable queue delay divided by average processing time per message per worker slot. Validate against actual concurrency and processing rates.

### Q34. What if different HTTP endpoints have very different costs?

**Answer:** A redirect might be a Redis hit; a create operation needs validation, ID generation and a durable write. Treating both equally may misestimate capacity when the traffic mix changes. Benchmark them separately and together. Consider a weighted workload metric or split read/write services into separate target groups with independent scaling policies.

Example: redirect CPU = 0.5 ms, create CPU = 5 ms. At 10:1 reads/writes, weighted CPU cost = (10 × 0.5 + 5)/11 = 0.91 ms/request. At 1:1, it increases to 2.75 ms/request. The same RPS can require three times more CPU.

## 6. Database and cache bottlenecks

### Q35. Why can adding application servers make performance worse?

**Answer:** Each new process may open additional database connections and issue more queries. If PostgreSQL is already CPU-, I/O-, lock- or connection-bound, increasing application throughput can deepen queues and increase latency.

Example: app CPU 25%, RAM 35%, DB CPU 95%, exhausted pools, p95 800 ms. Investigate queries, indexes, locks, DB I/O and connection waiting before blindly scaling app instances.

### Q36. How do I budget database connections across the fleet?

**Answer:** Multiply maximum instances by worker processes per instance and maximum connections per worker, then include other clients and maintenance reserves.

```text
Potential app connections = instances × workers/instance × pool max/worker
10 instances × 1 worker × 20 connections = 200
10 instances × 4 workers × 20 connections = 800
```

| Instances | Potential connections (1 worker, pool max 20) |
|---:|---:|
| 2 | 40 |
| 5 | 100 |
| 10 | 200 |
| 20 | 400 |
| 50 | 1,000 |

If DB limit is 200 and 40 connections are reserved for other clients, eight instances with one worker and pool max 20 fit the 160-connection budget. At four workers per instance, only two instances fit that same budget. Pools may open lazily; this is a worst-case bound. Also budget rolling deployments, replacement overlap, background tasks, monitoring and migrations.

PgBouncer or RDS Proxy can multiplex/reuse connections where appropriate but do not increase database query execution capacity. Transaction pooling and session state may have compatibility restrictions. Tune the pool based on DB capacity and measured queue wait, not simply by increasing it.

### Q37. How does Redis change the scaling calculation?

**Answer:** Use cache-aside for frequently accessed short URLs. On a cache miss, fetch from PostgreSQL and populate Redis; on a hit, bypass the DB. Write to the authoritative store first and invalidate/update cache as needed.

```mermaid
flowchart LR
    U[Clients] --> L[ALB]
    L --> A[Stateless application fleet]
    A -->|Lookup short code| R[(Redis cache)]
    R -->|Hit: return URL| A
    A -->|Miss: SELECT| D[(PostgreSQL)]
    A -->|Create: INSERT| D
    D -->|Mapping| A
```

At 5,787 peak redirects/sec and 90% cache hit rate:

```text
DB reads before cache = 5,787/sec
DB reads after cache = 5,787 × 0.10 ≈ 579/sec
DB writes ≈ 579/sec (unchanged)
Total DB operations ≈ 1,158/sec instead of 6,366/sec
```

Assumes one DB operation per request and no extra work such as analytics writes. Actual queries, misses, cache churn and replication change this. A cache hit reduces DB demand, but requests still reach app servers unless cached at the edge/CDN. Handle hot keys, cache stampedes (request coalescing, TTL jitter), expiry, invalidation and Redis outages. Protect DB during cache failure.

### Q38. Should I use a read replica or cache?

**Answer:** Cache reduces repeated read work and usually offers low latency; read replicas distribute database reads but still execute queries and may lag. Use replicas for read-heavy workloads with appropriate consistency requirements, indexes for efficient lookup, and caching for frequently repeated access. Newly created short links may require primary reads or a consistent cache strategy until replicas catch up. Neither technique automatically scales writes.

### Q39. How do I identify the first bottleneck?

**Answer:** Correlate latency and error changes with saturation metrics for each tier. Do not assume high CPU is the only cause.

| Observation | Investigation/action |
|---|---|
| High app CPU, low RAM | Profile CPU, optimize, add workers/cores/instances |
| Low average CPU, one busy core | Event-loop delay, single-thread saturation |
| High RAM, swaps/OOM | Memory pressure, heap/GC profiling, resize |
| High disk await/queue | Storage limits, indexes, query plan |
| Network near effective limit | Network bandwidth, packet rate, payload size |
| Low app CPU, high DB CPU | Optimize shared database rather than app fleet |
| Pool exhausted, DB healthy | Pool sizing, connection holding time, per-instance concurrency |
| High latency, low resource metrics | Remote dependencies, locks, thread/connection queues |
| Increasing memory over time | Soak test, investigate leak or cache growth |

```mermaid
flowchart TD
    A[Latency or error SLO violated] --> B{App CPU or event loop saturated?}
    B -->|Yes| C[Profile and optimize or scale app compute]
    B -->|No| D{Memory pressure or throttling?}
    D -->|Yes| E[Profile memory and adjust limits]
    D -->|No| F{DB or cache saturated?}
    F -->|Yes| G[Optimize downstream tier]
    F -->|No| H{Per-instance pool or queue saturated?}
    H -->|Yes| I[Adjust concurrency or scale app if downstream permits]
    H -->|No| J[Inspect network, dependencies, traces and load generator]
    C & E & G & I & J --> K[Repeat benchmark]
```

## 7. Practical lab

### Q40. How can I practice this on my own Node.js/PostgreSQL project?

**Answer:** Build a basic URL shortener and measure one server before adding infrastructure. Use a local isolated environment or dedicated test instances. Do not run high traffic against production or third-party systems without authorization.

Example Locust script (`locustfile.py`), assuming `POST /shorten` accepts JSON `{ "url": "..." }` and `GET /<code>` redirects. Pre-seed valid codes in a `codes.txt` file, one code per line. Adjust response validation to match your API.

```python
import random
import uuid
from pathlib import Path
from locust import HttpUser, task, between

CODES = [s.strip() for s in Path('codes.txt').read_text().splitlines() if s.strip()]
if not CODES:
    raise ValueError('Seed at least one valid short code before the test')

class URLUser(HttpUser):
    wait_time = between(0.1, 0.5)

    @task(10)
    def redirect(self):
        code = random.choice(CODES)
        # Do not follow redirects to external sites.
        with self.client.get(f'/{code}', name='/[code]',
                             allow_redirects=False, catch_response=True) as r:
            if r.status_code not in (301, 302, 307, 308) or not r.headers.get('Location'):
                r.failure(f'Expected redirect with Location, got {r.status_code}')

    @task(1)
    def create(self):
        url = f'https://example.com/{uuid.uuid4()}'
        with self.client.post('/shorten', json={'url': url},
                              catch_response=True) as r:
            if r.status_code not in (200, 201):
                r.failure(f'Unexpected create status: {r.status_code}')
```

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install locust
# Replace the host with your authorized test application.
locust -f locustfile.py --host http://localhost:3000
# Open http://localhost:8089 for the Locust UI.
# Example headless run: 100 concurrent simulated users, ramp 10 users/s.
locust -f locustfile.py --host http://localhost:3000 --headless -u 100 -r 10 -t 5m --csv run1
```

For clean resource measurements, replace localhost with a separate test host and run monitoring on that application host. User count and spawn rate are not fixed RPS; task weights approximate a 10:1 operation mix over many iterations. Actual RPS depends on response times and wait time. Test realistic hot/cold key distributions and ensure enough pre-seeded data. Reset/clean test writes appropriately.

### Q41. What experiments should I run?

**Answer:** Run one controlled change at a time; repeat tests to reduce noise.

| Experiment | What to learn |
|---|---|
| 1. Single process, no cache | Baseline capacity |
| 2. Increase simulated load | Find latency knee and first saturation |
| 3. Multiple Node processes | CPU parallelism and increased DB connections |
| 4. Add Redis | Cache hit rate, DB load and latency |
| 5. Pool sizes 5, 10, 20 | Pool waiting vs database contention |
| 6. Two app servers behind ALB | Scaling efficiency and traffic balance |
| 7. Remove one target | Failure tolerance and error behavior |
| 8. Sudden spike and scaling | Time to detect, launch, become healthy |
| 9. Long soak test | Memory trends, GC, connection leaks |
| 10. Cache outage in test | DB protection and fallback |

Record offered RPS, completed RPS, p50/p95/p99, errors, CPU by core/process, RAM/available memory, event-loop delay, disk latency, network, DB CPU, connection wait, cache hit rate and number of healthy targets. Establish synchronized timestamps and a warm-up period. Compare throughput only when latency and error goals are met.

Example worksheet:

| Run | Instances/workers | Offered RPS | Completed RPS | p95 | Errors | CPU | RAM | DB CPU | Pool wait | Decision |
|---|---|---:|---:|---|---|---|---|---|---|---|
| Baseline | 1/1 | | | | | | | | | |
| Higher load | 1/1 | | | | | | | | | |
| Multiworker | 1/4 | | | | | | | | | |
| Cached | 1/4 | | | | | | | | | |
| Scale-out | 2/4 | | | | | | | | | |

Scaling efficiency example: one server achieves 1,200 safe RPS; two achieve 2,100. Efficiency = 2,100 / (2 × 1,200) = 87.5%. Investigate the shared DB, load imbalance or other overhead rather than assuming perfectly linear scaling.

## 8. Interview rapid-fire questions and cheat sheet

### Q42. Give me a strong two-minute interview answer: How many app servers do you need?

**Answer:** “I first estimate peak RPS from the requirements, separating reads and writes. For ten million creations and one hundred million redirects per day, average traffic is approximately 1,273 RPS. Assuming a five-times peak, I design for roughly 6,366 RPS. I choose a general-purpose instance candidate and benchmark a realistic workload while monitoring CPU, memory, I/O, event-loop delay, database connections and p95 latency. If one instance sustains 1,200 RPS within our SLO, I need six instances for capacity and seven for single-instance failure tolerance. I deploy stateless instances behind an ALB across availability zones, configure target tracking based on a metric that represents actual demand, and leave headroom for startup delays. For an I/O-heavy API, request count per target may be more suitable than CPU alone, assuming the database has spare capacity. I verify the multi-instance benchmark, DB connection budget and failure behavior before finalizing the design.”

### Q43. Common follow-up questions and short answers

| Interview question | Short answer |
|---|---|
| Should I scale at 100% CPU? | No; preserve headroom before latency rises, based on tests. |
| Is 60% CPU always right? | No; it is a workload-specific starting target. |
| Can a low-CPU server be overloaded? | Yes; queues, pools, one saturated core, memory or I/O can limit it. |
| Does four vCPU imply four JS execution threads? | Not for a single Node.js event loop. |
| Is an ALB the component that creates EC2 instances? | No; it routes traffic and supplies metrics; EC2 Auto Scaling manages capacity. |
| Does request count target cap incoming traffic? | No; target tracking is not rate limiting. |
| Do more instances guarantee higher throughput? | No; shared bottlenecks and uneven traffic can prevent linear scaling. |
| Why use at least two instances at low demand? | Availability and maintenance, not throughput alone. |
| What is N+1? | One additional capacity unit to tolerate one unit failure. |
| What about a whole AZ failure? | Size remaining AZs for required traffic; N+1 alone may be inadequate. |
| Does p95 tell you the worst latency? | No; 5% may exceed it. Inspect p99, timeouts and errors too. |
| Why not just increase DB pool size? | More connections can increase DB contention and memory use. |
| Can CDN help a URL shortener? | Yes for cacheable redirects, subject to expiry, consistency and analytics needs. |
| How do I choose a scaling metric? | Use a signal proportional to per-instance workload and validate thresholds. |
| What is scale-in risk? | Premature removal, dropped work and oscillation; use draining and stable policies. |
| What is a bottleneck? | A constrained resource limiting sustainable end-to-end throughput. |

### Q44. What formulas should I memorize?

| Concept | Formula |
|---|---|
| Average RPS | Requests/day ÷ 86,400 |
| Peak RPS | Average RPS × assumed peak multiplier |
| CPU capacity | vCPUs × 1,000 × target CPU fraction ÷ CPU ms/request |
| Measured CPU cost | vCPUs × 1,000 × (loaded CPU fraction − baseline) ÷ completed RPS |
| Server count | ceil(peak RPS ÷ safe RPS per server) |
| Single-instance fault tolerance | capacity count + 1, assuming identical instances |
| ALB target value | safe target RPS per instance × 60 |
| Average in-flight requests | RPS × mean elapsed time in seconds |
| DB connections | instances × workers per instance × pool max + other connections |
| DB reads after caching | read RPS × (1 − cache hit fraction) |
| Headroom fraction | (SLO capacity − operating target) ÷ SLO capacity |
| Scaling efficiency | measured fleet throughput ÷ (instance count × single-instance throughput) |

### Q45. What is the complete architecture decision process?

```mermaid
flowchart TD
    A[Business requirements and SLOs] --> B[Estimate read/write peak RPS]
    B --> C[Choose candidate instance and runtime configuration]
    C --> D[Load test one instance with realistic dependencies]
    D --> E[Measure safe throughput and first bottleneck]
    E --> F[Calculate fleet size and failure headroom]
    F --> G[Configure ALB, multi-AZ placement, health checks]
    G --> H[Configure target tracking, min/max and warm-up]
    H --> I[Validate database connection budget and cache]
    I --> J[Test fleet throughput, spikes, failures and scale-in]
    J --> K[Monitor, optimize and repeat]
    K --> D
```

**Final takeaway:** Start from requirements, not an arbitrary instance count. A theoretical CPU estimate is a useful first approximation; a load test with realistic traffic, latency targets and full-stack monitoring determines practical capacity. Choose scaling metrics based on actual resource pressure, maintain sufficient headroom, and validate downstream capacity before adding servers.

---

## Documentation and VS Code notes

This guide uses Mermaid fenced diagrams. In VS Code, open the Markdown preview (Command+Shift+V on macOS; Ctrl+Shift+V on Windows/Linux). If your preview does not support Mermaid, install a Mermaid-capable Markdown preview extension. Gantt/XY charts require support for those Mermaid diagram types; all key calculations and chart data are also explained in text/tables.

Useful official references for further study (links are provided for reference; this guide does not claim to have executed the lab or verified current AWS console labels):

- [AWS EC2 instance types](https://aws.amazon.com/ec2/instance-types/)
- [EC2 Auto Scaling target tracking](https://docs.aws.amazon.com/autoscaling/ec2/userguide/as-scaling-target-tracking.html)
- [EC2 default instance warm-up](https://docs.aws.amazon.com/autoscaling/ec2/userguide/ec2-auto-scaling-default-instance-warmup.html)
- [ALB CloudWatch metrics](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-cloudwatch-metrics.html)
- [CloudWatch Agent](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/Install-CloudWatch-Agent.html)
- [JMeter PerfMon](https://jmeter-plugins.org/wiki/PerfMon/)
- [Locust documentation](https://docs.locust.io/)
- [Prometheus Node Exporter guide](https://prometheus.io/docs/guides/node-exporter/)
- [Node.js event loop](https://nodejs.org/en/learn/asynchronous-work/event-loop-timers-and-nexttick)
- [Mermaid syntax](https://mermaid.js.org/intro/)
