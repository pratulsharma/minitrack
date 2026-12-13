# TypeScript primer (MiniTrack)

Come back here when `:` vs `<>` vs `type` feels mixed up. This is not a full
language guide. It is the small set MiniTrack actually uses.

[tasks.ts](../frontend/app/lib/tasks.ts) · [types.ts](../frontend/app/lib/types.ts) · [PATCH route](../frontend/app/api/tasks/[id]/route.ts)

## Index

1. [One sentence](#1-one-sentence)
2. [Where a type can sit](#2-where-a-type-can-sit)
3. [`:` vs `<>`](#3--vs-)
4. [JS → TS: values](#4-js--ts-values)
5. [JS → TS: objects and `type`](#5-js--ts-objects-and-type)
6. [JS → TS: functions](#6-js--ts-functions)
7. [JS → TS: lists, null, async](#7-js--ts-lists-null-async)
8. [`type` vs `interface`](#8-type-vs-interface)
9. [`unknown` vs `any`](#9-unknown-vs-any)
10. [MiniTrack map](#10-minitrack-map)
11. [If you stall](#11-if-you-stall)

---

## 1. One sentence

JavaScript already has values. TypeScript adds a **label** so the editor can
reject the wrong value **before** you run.

```js
// JS — anything can go in
let title = "Buy milk";
title = 42; // allowed, then blows up later
```

```ts
// TS — title must stay text
let title: string = "Buy milk";
title = 42; // editor error
```

The extra bits (`: string`, `Promise<Task>`) are **erased** when the app runs.
Postgres and the browser never see them.

---

## 2. Where a type can sit

Only four places matter for now.

```ts
let title: string;                         // 1. a variable
function createTask(title: string) {}      // 2. an argument
function createTask(...): Promise<Task> {} // 3. a return
type Task = { id: string; title: string }; // 4. a named shape (reuse)
```

If you are not in one of those four, you probably do not need a type yet.

---

## 3. `:` vs `<>`

| You write | Meaning | Example |
|---|---|---|
| `:` | “This **name** is this type” | `title: string` |
| `<>` | “This **box** is filled with this type” | `Promise<Task>`, `query<TaskRow>` |

```text
createTask(title: string): Promise<Task>
             └ : argument     └ <> = Promise of Task

getPool().query<TaskRow>(sql, [id])
                └ <> = rows look like TaskRow
```

`<>` in a `.tsx` file can also be JSX (`<div>`). That is HTML-in-JS, not a type.

---

## 4. JS → TS: values

| JS | TS label |
|---|---|
| `"abc"` | `string` |
| `1` | `number` |
| `true` | `boolean` |
| `null` | `null` |
| `{ ... }` | an object type (give it a name) |

```js
// JS
function isValidId(id) {
  return id.length > 0;
}
```

```ts
// TS — only the argument needed a label
function isValidId(id: string): boolean {
  return id.length > 0;
}
```

---

## 5. JS → TS: objects and `type`

```js
// JS — no shape
const task = { id: "1", title: "Buy milk", done: false, created_at: "..." };
```

```ts
// TS — name the shape once, reuse it
type Task = {
  id: string;
  title: string;
  done: boolean;
  created_at: string; // ISO text after we convert the Date
};

const task: Task = {
  id: "1",
  title: "Buy milk",
  done: false,
  created_at: "2026-12-12T00:00:00.000Z",
};
```

MiniTrack keeps **one** `Task` in [types.ts](../frontend/app/lib/types.ts).
SQL rows are a second shape (`TaskRow`) because Postgres gives `created_at` as a
**Date**, and the API sends a **string**.

```ts
type TaskRow = {
  id: string;
  title: string;
  done: boolean;
  created_at: Date; // from Postgres
};
```

Same fields, different `created_at`. That is why there are two types, not one.

---

## 6. JS → TS: functions

```js
// JS
async function createTask(title) {
  // ...
  return task;
}
```

```ts
// TS
async function createTask(title: string): Promise<Task> {
  // ...
  return task;
}
```

Read it left to right:

1. `title: string` — input is text.
2. `Promise<Task>` — you must `await`; the value is a `Task`.
3. `async` always means the return is a Promise. You still write `Promise<...>`.

Arrow form (needs `const`):

```ts
export const createTask2 = async (title: string): Promise<Task> => {
  return task;
};
```

Not valid: `export createTask2 = async () => {}` (missing `const` or `function`).

---

## 7. JS → TS: lists, null, async

```ts
Task[]                 // list of tasks
Promise<Task[]>        // later, a list (listTasks)
Promise<Task | null>   // later, a task OR nothing (setDone when missing)
Promise<boolean>       // later, true/false (deleteTask)
```

`|` means **or**:

```ts
function setDone(done: boolean, id: string): Promise<Task | null>
```

- Found the row → `Task`
- No row → `null` (PATCH then returns 404)

```js
// JS — easy to forget the “not found” case
return row;
```

```ts
// TS — you must handle both
if (!row) return null;
return { ...row, created_at: row.created_at.toISOString() };
```

---

## 8. `type` vs `interface`

For MiniTrack, use **`type`**. That is what `Task`, `TaskRow`, and `RouteContext`
already are.

```ts
type Task = { id: string; title: string; done: boolean; created_at: string };
type RouteContext = { params: Promise<{ id: string }> };
```

`interface` also names an object shape:

```ts
interface Task {
  id: string;
  title: string;
}
```

**When you need `interface` later:** someone might **extend** the shape
(`interface AdminTask extends Task`). You are not doing that yet.

**Cheat:** object or union (`Task | null`) → `type`. Skip `interface` until a
lesson says otherwise.

---

## 9. `unknown` vs `any`

JSON from the network is untrusted.

```ts
const body: unknown = await request.json();
```

| | Meaning |
|---|---|
| `unknown` | “I do not know yet. Check before use.” |
| `any` | “Turn the checker off.” Avoid. |

```ts
if (!isRecord(body)) {
  return Response.json({ error: "Invalid request body" }, { status: 400 });
}
// only now is it safe to look at body.done / body.title
```

---

## 10. MiniTrack map

Copy this if you forget where things live.

| File | Type | Why it exists |
|---|---|---|
| `types.ts` | `Task` | What React and the API JSON share |
| `tasks.ts` | `TaskRow` | What Postgres actually returns |
| `tasks.ts` | `query<TaskRow>` | Tell `query` the row shape |
| `tasks.ts` | `Promise<Task>` | After we convert `Date` → string |
| `[id]/route.ts` | `RouteContext` | `{ params: Promise<{ id: string }> }` |
| `[id]/route.ts` | `unknown` body | JSON is not trusted |

Route `params` (inside out):

```text
{ params: Promise<{ id: string }> }
          └ wait     └ { id: "abc123" }
```

```ts
const { id } = await params; // id is string
```

---

## 11. If you stall

Ask, in order:

1. Is this a **value**? → `name: Type`
2. Is this a **box** (Promise, Array, query)? → `Box<Type>`
3. Will I reuse this object? → `type Name = { ... }`
4. Can it be missing? → `Type | null`
5. Did it come from the network? → `unknown`, then check

**Interview line:** “I label arguments and returns with `:`. I use `<>` when a
generic helper needs a type argument, like `Promise<Task>` or `query<TaskRow>`.
I name object shapes with `type`. I keep JSON as `unknown` until I validate.”
