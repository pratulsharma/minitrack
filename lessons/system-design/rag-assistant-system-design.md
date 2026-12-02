# System Design: RAG Assistant

## How I would open the interview

> “I’ll first clarify what knowledge the assistant can use, how fresh it must be,
> and who is allowed to see it. Then I’ll draw the document ingestion pipeline
> separately from the question-answering path, add retrieval quality and
> security controls, and finish with the production design and failure modes.”

## 1. Clarify the requirements

I would ask:

- What sources should the assistant search: internal documents, web pages, or
  both?
- How quickly must document changes become searchable?
- Do users have different permissions to access documents?
- Should answers include citations to source documents?
- What are the latency, availability, and cost targets?
- Should the assistant answer only from retrieved sources, or may it use
  general model knowledge?
- Is this a single-turn Q&A product, or does it need conversation history?

For a first design, I’ll assume:

- Employees ask questions about a private, changing document collection.
- The assistant should ground answers in retrieved documents and cite sources.
- Access control is required: users must not retrieve documents they cannot
  read.
- A few seconds of response time is acceptable.
- Documents can be indexed asynchronously; freshness is important but not
  strictly instantaneous.
- We use a language model and embedding model through managed or self-hosted
  inference endpoints.

> “The permission requirement changes the design: access checks must constrain
> retrieval itself, not just hide citations after the model has seen the
> content.”

## 2. Separate the two workloads

There are two distinct paths:

- **Ingestion:** turn source documents into searchable, permission-aware
  passages.
- **Question answering:** retrieve relevant passages for a user, provide them
  to the language model, and return a grounded answer.

> “I’ll draw these separately because ingestion is a background, often
> batch-oriented workload, while answering is interactive and latency-sensitive.”

## 3. Build the query design progressively

### Board 1: ask a model directly

```mermaid
flowchart LR
    User[User] -->|Question| App[Assistant application]
    App -->|Prompt| LLM[Language model]
    LLM -->|Answer| App
    App --> User
```

> “This is the simplest assistant, but it does not reliably know private or
> recently updated company documents. I need to retrieve relevant knowledge
> before asking the model to answer.”

### Board 2: add document retrieval

```mermaid
flowchart LR
    User[User] -->|Question| App[Assistant application]
    App --> Embed[Query embedding model]
    Embed --> Search[(Document search index)]
    Search -->|Relevant passages| App
    App -->|Question plus passages| LLM[Language model]
    LLM -->|Grounded answer| App
    App --> User
```

> “Now the application embeds the question, searches an index, and gives the
> retrieved passages to the model as context. This is retrieval-augmented
> generation, or RAG. The index needs to be populated from documents, so I’ll
> add a separate ingestion path.”

## 4. Add the ingestion pipeline

### Board 3: index and update documents

```mermaid
flowchart LR
    Sources[Document sources]
    Connector[Connectors and change detection]
    Queue[Ingestion queue]
    Parse[Parse and normalize]
    Chunk[Split into passages and attach metadata]
    Embed[Embedding model]
    Index[(Search index)]

    Sources --> Connector
    Connector -->|New or changed document| Queue
    Queue --> Parse
    Parse --> Chunk
    Chunk --> Embed
    Chunk -->|Passage text and metadata| Index
    Embed -->|Passage vector| Index
```

> “Connectors detect new, changed, and deleted documents. Workers parse them,
> split content into passages, attach source and permission metadata, generate
> embeddings, and write searchable records to the index. I’d make processing
> idempotent so retries don’t create duplicate passages, and I’d track document
> versions so updates and deletions can be applied correctly.”

### Board 4: add permissions, citations, and answer controls

```mermaid
flowchart LR
    User[User and identity]
    App[Assistant application]
    Auth[Authentication and authorization]
    Embed[Query embedding model]
    Search[(Search index with ACL metadata)]
    Rerank[Optional reranker]
    Prompt[Prompt assembly with source IDs]
    LLM[Language model]
    Validate[Answer and citation checks]

    User -->|Question| App
    App --> Auth
    Auth -->|User access filters| Search
    App --> Embed
    Embed --> Search
    Search -->|Authorized candidate passages| Rerank
    Rerank --> Prompt
    Prompt --> LLM
    LLM --> Validate
    Validate -->|Answer with citations| App
    App --> User
```

> “The authenticated user’s permissions constrain the search before passages
> are sent to the model. I can retrieve more candidates than I need and use an
> optional reranker to improve relevance. Prompt assembly includes stable
> source identifiers, and the response layer checks that citations refer to
> retrieved sources. These checks improve grounding, but they do not prove every
> claim is correct.”

### Board 5: final first-pass production architecture

```mermaid
flowchart LR
    subgraph Ingestion
        Sources[Document sources]
        Connector[Connectors and change detection]
        IngestQueue[Ingestion queue]
        Workers[Parse, clean, chunk, version]
        DocStore[(Original documents and metadata)]
        DocEmbed[Embedding service]
        Index[(Search index: text, vectors, ACLs)]

        Sources --> Connector
        Connector --> IngestQueue
        IngestQueue --> Workers
        Workers --> DocStore
        Workers --> DocEmbed
        DocEmbed --> Index
        Workers -->|Text, metadata, ACLs| Index
    end

    subgraph Query
        User[User]
        Gateway[API gateway]
        App[Assistant orchestrator]
        Identity[Identity and ACL service]
        QueryEmbed[Query embedding service]
        Retrieve[Hybrid retrieval]
        Rerank[Optional reranker]
        LLM[Language model endpoint]
        Response[Response and citation validation]

        User -->|Question| Gateway
        Gateway --> App
        App --> Identity
        App --> QueryEmbed
        QueryEmbed --> Retrieve
        Identity -->|User access filters| Retrieve
        Retrieve -->|Permission-filtered search| Index
        Index -->|Authorized passages| Rerank
        Rerank --> App
        App -->|Question plus bounded context| LLM
        LLM --> Response
        Response -->|Answer with citations| App
        App --> Gateway
        Gateway --> User
    end

    App -.-> Telemetry[Logs, traces, quality and cost metrics]
    Workers -.-> Telemetry
    LLM -.-> Telemetry
```

> “This separates document processing from interactive questions. The
> ingestion workers maintain a versioned index with text, vectors, and access
> metadata. On a question, the orchestrator authenticates the user, retrieves
> only authorized passages, optionally reranks them, and sends a bounded
> context to the model. The response includes citations and is measured for
> latency, quality, and cost.”

## 5. Explain the two request flows

### Ingest or update a document

1. A connector detects a new, changed, or deleted source document.
2. It emits a versioned event to the ingestion queue.
3. Workers parse and normalize the content, then split it into passages.
4. Each passage gets metadata such as document ID, version, title, source
   location, and access-control labels.
5. An embedding model converts passage text into vectors.
6. Workers upsert the text, vectors, and metadata into the search index.
7. For deletions or permission changes, workers remove or update affected
   indexed passages.

### Answer a user question

1. The API authenticates the user and applies request limits.
2. The orchestrator embeds the question and obtains the user’s access filters.
3. Search retrieves relevant passages using vector, keyword, or hybrid search,
   constrained by permissions.
4. An optional reranker improves the ordering of candidate passages.
5. The orchestrator builds a prompt with the question, bounded context, and
   instructions for grounded answers and source IDs.
6. The model generates the response.
7. The service validates citation references, returns the answer, and records
   quality, latency, and cost telemetry.

## 6. Quality, security, and reliability

### Retrieval quality

RAG can fail before the model is called if the right information is not
retrieved. I would evaluate retrieval and generation separately:

- For retrieval, check whether the expected source passages appear in the top
  results.
- For generation, check groundedness, relevance, citation correctness, and
  whether the system abstains when evidence is insufficient.
- Use a representative evaluation set and rerun it when chunking, prompts,
  embedding models, or indexes change.

Hybrid retrieval combines keyword matching with semantic vector search. It can
help when exact names, IDs, or phrases matter alongside conceptual similarity.
Reranking can improve precision, but adds latency and cost, so I would measure
the gain before making it mandatory.

### Permission safety

- Apply access filters during retrieval, before content reaches the model.
- Re-check permissions when documents change or users’ group memberships
  change.
- Avoid shared caches that can return one user's authorized result to another
  user without including the relevant permission context in the cache key.
- Log access and source IDs carefully, while avoiding unnecessary sensitive
  content in logs.

### Prompt injection and untrusted documents

Retrieved content is data, not trusted instructions. A malicious document may
try to tell the model to reveal secrets or ignore its system prompt. Separate
trusted instructions from retrieved text, tell the model to treat retrieved
content as untrusted evidence, restrict tools and actions, and validate output.
These controls reduce risk but do not make prompt injection impossible.

### Freshness and consistency

Ingestion is asynchronous, so changes may not be searchable immediately. Track
document versions and expose indexing status. For a strict read-after-update
requirement, the system may need to wait for indexing or temporarily search the
source of truth.

### Failure handling

- If embedding or indexing is temporarily unavailable, retain ingestion events
  and retry with bounded backoff.
- If search is unavailable, return a clear service error or a deliberately
  limited fallback; do not imply an ungrounded model answer is sourced.
- If the model endpoint is overloaded, use queue limits, deadlines, and explicit
  retryable errors.
- Make ingestion idempotent and make document deletion propagate to the index.

## 7. Trade-offs to say out loud

- **Vector vs. hybrid search:** Vector search captures semantic similarity;
  keyword search is strong for exact terms. Hybrid retrieval can cover both but
  adds tuning.
- **Chunk size:** Small chunks are precise but may lose context. Large chunks
  preserve context but can add irrelevant text and consume the prompt budget.
  I’d test chunking against real questions rather than assume one universal
  size.
- **Reranking:** Can improve ordering but adds a model call, cost, and latency.
- **Freshness vs. index efficiency:** Immediate updates are more complex than
  asynchronous batch indexing.
- **Managed vs. self-hosted models:** Managed endpoints simplify operations;
  self-hosting may offer more control but adds serving, scaling, and hardware
  responsibilities.
- **Answer quality vs. cost:** More retrieved passages and larger models can
  improve some answers while increasing token use and latency. Measure quality
  per unit cost.
- **Conversation memory:** Include history only when needed, and keep it
  separate from retrieved evidence so old or irrelevant conversation does not
  contaminate answers.

## 8. A concise closing summary

> “I’d build two pipelines: asynchronous document ingestion into a
> permission-aware search index, and an interactive query path that retrieves
> authorized evidence before calling the language model. I’d start with hybrid
> retrieval and a simple prompt, then evaluate whether reranking or more
> advanced chunking improves real queries. Access control is enforced before
> model context is assembled, and I’d measure retrieval quality separately
> from answer quality, latency, and cost.”

## Most-asked trick and deep-dive questions

1. **Why use RAG instead of fine-tuning?**  
   RAG is a natural fit when answers need fresh or private source material and
   citations. Fine-tuning changes model behavior or knowledge patterns but does
   not automatically provide up-to-date retrieval or source attribution. They
   can also be combined for different purposes.

2. **What if retrieval finds no relevant passages?**  
   Set a relevance threshold and allow the assistant to say it does not have
   enough evidence. Do not force a confident answer from irrelevant context.

3. **How do you stop the model from inventing citations?**  
   Provide source IDs from retrieved passages, constrain the output format, and
   validate every returned citation against the retrieved set. Citation
   validation does not guarantee that the cited text supports the claim, so
   evaluate that separately.

4. **How do you prevent users from seeing documents they cannot access?**  
   Enforce permissions as part of retrieval, before passages enter the prompt.
   Keep ACL metadata current and ensure caches are permission-aware.

5. **Can prompt injection arrive through a retrieved document?**  
   Yes. Treat retrieved text as untrusted data, isolate it from system
   instructions, limit available tools, and validate outputs and actions.
   Prompt wording alone is not a complete security boundary.

6. **How do you choose chunk size and overlap?**  
   Test on representative questions. Small chunks improve precision but may
   omit context; larger chunks preserve context but consume more tokens and can
   add noise. Use document structure when it provides meaningful boundaries.

7. **Why use hybrid search instead of vector search alone?**  
   Semantic search helps with paraphrases; keyword search helps with exact
   names, identifiers, and quoted terms. Hybrid search combines strengths, but
   the weighting and retrieval quality need evaluation.

8. **When is a reranker worth adding?**  
   When initial retrieval finds useful candidates but orders them poorly.
   Reranking can improve relevance at additional latency and cost, so compare
   end-to-end quality and response time.

9. **How do you evaluate a RAG system?**  
   Evaluate retrieval (did it find the expected evidence?) separately from
   generation (is the answer relevant, grounded, and properly cited?). Track
   both offline test sets and production feedback, with privacy safeguards.

10. **How do you handle document updates and deletions?**  
    Use versioned, idempotent ingestion jobs. Upsert new versions and remove
    passages from old versions; ensure deletions and permission revocations
    propagate to the index and caches.

11. **What if the vector index is temporarily unavailable?**  
    Fail clearly or use an explicitly designed fallback. Avoid silently
    returning a general model response as if it were grounded in company
    documents.

12. **How do you reduce latency and token cost?**  
    Measure each stage, use bounded retrieval, avoid irrelevant context, cache
    only where permissions and freshness allow it, and select model size based
    on quality tests. Streaming can improve perceived latency but does not
    eliminate total generation time.

13. **What happens when the source document is too large or contains tables?**  
    Use format-aware parsing and chunking, preserve structural metadata, and
    test whether tables need specialized extraction or representation. Track
    parsing failures rather than silently dropping content.

14. **How do you know the assistant is improving?**  
    Keep a versioned evaluation set and compare retrieval recall, answer
    groundedness, citation accuracy, latency, refusal behavior, and cost for
    each index, prompt, or model change.

## Further reading

- [Microsoft Learn: Design and develop a RAG solution on Azure](https://learn.microsoft.com/en-us/azure/architecture/ai-ml/guide/rag/rag-solution-design-and-evaluation-guide)
- [UPenn Career Services: AI Engineer Interview Questions (2026)](https://careerservices.upenn.edu/blog/2026/06/25/45-ai-engineer-interview-questions-answers-2026-guide/)
