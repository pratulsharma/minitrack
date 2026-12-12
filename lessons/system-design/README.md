# System Design Interview Notes

These notes are written as interview walkthroughs: use the first-person prompts
to explain your decisions, then adapt them to the interviewer’s requirements.

## How to study

Do not reread a full design to memorize it. Interviewers grade a **blank
whiteboard plus talking**.

For each topic:

1. Draw the boxes from memory (2 minutes).
2. Speak the Q&A out loud with the answers covered (about 30–60 seconds each).
3. For every box, say **why not** the alternative (client→LB only, user-id
   header, counter in Postgres, counter in app memory).
4. Repeat on **day 1, day 3, and day 7**, not in one long sitting.

The full drill, closed-book prompts, and scoring live in
[system design concepts](./system-design-concepts.md#0-how-to-remember-this-before-interviews).
Use that method on every topic below.

9:00 pm recall cards:
[Nightly review](../../nightly%20review/nighly_review.md)

## Topics

- [System design concepts](./system-design-concepts.md) (API gateway, load balancer, identity, Redis quota)
- [URL shortener](./url-shortener-system-design.md)
- [Rate limiter](./rate-limiter-system-design.md)
- [News feed like Instagram or Facebook](./news-feed-system-design.md)
- [Chat or messaging like WhatsApp](./chat-messaging-system-design.md)
- [LLM inference batching](./llm-inference-batching-system-design.md)
- [RAG assistant](./rag-assistant-system-design.md)
