# Learn React with Next.js — Step by Step (Steps 0–16)

You will build **one small app, a Task Manager**, and grow it step by step.
Each step introduces React ideas, gives you **complete, commented code**, and ends with **Q&A** and a small **exercise**.

> The original examples were reported tested with **Next.js 16.5**, **React 19.3**, **Tailwind CSS 4**, and **Node.js 22**
> (type-check, lint, production build, and in-browser click tests). The revised practice material and examples have not been fully retested; run the checks for each step in your own project.

> 📋 **Track your progress:** [REACT_SKILLS_CHECKLIST.md](./REACT_SKILLS_CHECKLIST.md) breaks React into 194 topics, each with example code and a checkbox, from beginner to expert. Use it alongside this guide.

---

## Table of contents

- [Roadmap and priorities](#roadmap-and-priorities)
- [How to use this guide](#how-to-use-this-guide)
- [Step 0 — Setup](#step-0--setup)
- [Step 1 — JSX, components, and props](#step-1--jsx-components-and-props)
- [Step 2 — Lists, keys, and conditional rendering](#step-2--lists-keys-and-conditional-rendering)
- [Step 3 — State, events, and forms (`useState`)](#step-3--state-events-and-forms-usestate)
- [Step 4 — Lifting state up and derived state](#step-4--lifting-state-up-and-derived-state)
- [Step 5 — Side effects (`useEffect`) and localStorage](#step-5--side-effects-useeffect-and-localstorage)
- [Step 6 — `useReducer` and custom hooks](#step-6--usereducer-and-custom-hooks)
- [Step 7 — Context (`useContext`) for a theme](#step-7--context-usecontext-for-a-theme)
- [Step 8 — Routing: pages, links, layouts, dynamic routes](#step-8--routing-pages-links-layouts-dynamic-routes)
- [Step 9 — Server Components, data fetching, Suspense, errors](#step-9--server-components-data-fetching-suspense-errors)
- [Step 10 — Server Actions and form hooks](#step-10--server-actions-and-form-hooks)
- [Final folder structure](#final-folder-structure)
- [Next.js 16 gotchas (vs. older tutorials)](#nextjs-16-gotchas-vs-older-tutorials)
- [Quick reference cheat sheet](#quick-reference-cheat-sheet)
- [Tailwind CSS cheat sheet](#tailwind-css-cheat-sheet)
- [What's next (Steps 11+)](#whats-next-steps-11)
- [Common React questions (Q&A)](#common-react-questions-qa)
- [Troubleshooting: fix the broken code](#troubleshooting-fix-the-broken-code)
- [Error message lookup table](#error-message-lookup-table)
- [Interview extension: Steps 11–16](#interview-extension-roadmap)

---

## Roadmap and priorities

Follow the steps in order when learning for the first time. The priorities
below show where to spend extra interview practice time, not which foundational
steps to skip. They are study recommendations, not measured interview-frequency
rankings.

| Step | Topic | What you can demonstrate | Interview priority | Practice time |
|---|---|---|---|---|
| [0](#step-0--setup) | Project setup | Run the app and explain the development tools | Prerequisite | 30–60 min |
| [1](#step-1--jsx-components-and-props) | JSX, components, props | Split UI into components with clear input contracts | Core | 1–2 h |
| [2](#step-2--lists-keys-and-conditional-rendering) | Lists, keys, conditional UI | Render changing lists while preserving record identity | Core | 1–2 h |
| [3](#step-3--state-events-and-forms-usestate) | State, events, forms | Build controlled inputs and immutable updates | Core | 2–3 h |
| [4](#step-4--lifting-state-up-and-derived-state) | State ownership and derived data | Share state without maintaining conflicting copies | Core | 1–2 h |
| [5](#step-5--side-effects-useeffect-and-localstorage) | Effects and external synchronization | Explain dependencies, cleanup, and client-only storage | Core | 2–3 h |
| [6](#step-6--usereducer-and-custom-hooks) | Reducers and custom hooks | Organize state transitions and reuse behavior | Important | 1–2 h |
| [7](#step-7--context-usecontext-for-a-theme) | Context | Share cross-tree values and explain update boundaries | Important | 1–2 h |
| [8](#step-8--routing-pages-links-layouts-dynamic-routes) | Next.js routing | Build routes, shared layouts, and dynamic pages | Next.js core | 1–2 h |
| [9](#step-9--server-components-data-fetching-suspense-errors) | Server/Client Components and data | Choose rendering boundaries and handle loading/errors | Next.js core | 2–3 h |
| [10](#step-10--server-actions-and-form-hooks) | Server Actions and pending forms | Explain server mutations, validation, and UI feedback | Next.js core | 2–3 h |
| [11](#step-11-interview-table) | Searchable, sortable, paginated table | Combine derived state and semantic UI independently | Core practical | 90–120 min |
| [12](#step-12-interview-async) | Async autocomplete | Handle debounce, cancellation, stale responses, and errors | Core practical | 2–3 h |
| [13](#step-13-interview-modal) | Accessible dialog and refs | Demonstrate validation, keyboard behavior, and focus return | Core practical | 90–120 min |
| [14](#step-14-interview-testing) | Component and integration tests | Test user behavior and deterministic async races | Core practical | 2–3 h |
| [15](#step-15-interview-performance) | Measured performance | Distinguish memoization, deferred rendering, and DOM bounds | Important | 90–120 min |
| [16](#step-16-interview-rebuild) | Independent timed rebuild | Clarify requirements, implement, test, and explain trade-offs | Essential review | 45–60 min per mock |

**Time budget:** roughly 25–40 focused hours for a first pass through Steps
0–15, then repeated rebuilds and mocks. These are estimates; beginners may
need longer, especially for JavaScript, TypeScript, promises, or browser APIs.
Do not treat finishing the reading as finishing interview preparation.

### How to prioritize review

1. **React foundations first:** revisit Steps 1–5 until you can explain props,
   state snapshots, keys, immutable updates, derived state, and effect cleanup
   without memorized definitions.
2. **Practice complete UI behavior:** rebuild Steps 11–14 without copying.
   Include loading, empty, error, keyboard, and race-condition cases, not just
   a successful click-through.
3. **Prepare the framework boundary:** for Next.js roles, practice Steps 8–10
   and distinguish framework routing/server behavior from general React.
4. **Add tools for a reason:** use reducers/context when state ownership
   calls for them; measure before adding performance hooks in Step 15.
5. **Prove independent ability:** use Step 16 mocks, then revisit the weakest
   concept rather than repeatedly rereading the easiest lesson.

The short **"What's next (Steps 11+)"** section later in the original material
is an optional product/infrastructure backlog. The implemented interview
continuation is [Steps 11–16](#interview-extension-roadmap); follow the numbered
table above for this guide's learning sequence.

For the API, SQL, authentication, and deployment side, use the
[backend interview guide](./BACKEND_INTERVIEW_PREP.md).

---

## How to use this guide

1. **Type the code yourself**; don't just copy and paste. Typing builds muscle memory.
2. After each step, **run the app** and do the "Check it works" list.
3. Read the **Q&A**, and try to answer each question *before* reading the answer.
4. Do the **exercise** before moving on. Struggling a little is how you learn.
5. Commit after each step (`git commit -m "step 3"`), so you can always go back.

When a step says **"Replace the file"**, replace the whole file with the code shown.
When it says **"Create"**, make a new file.

---

## Step 0 — Setup

### 0.1 Use Node.js 20.9 or newer

Next.js 16 needs **Node.js 20.9+**. Your machine's default is currently **Node 18**, but Node 22 is already installed through `nvm`:

```bash
node -v                  # shows v18.x → too old
nvm use 22               # switch to Node 22 in this terminal
nvm alias default 22     # (optional) make Node 22 the default for new terminals
node -v                  # should show v22.x
```

### 0.2 Create the project

From the `INTIU` folder:

```bash
cd /Users/psharma/LEARNREACT/INTIU
npx create-next-app@latest task-manager --ts --tailwind --eslint --app --no-src-dir --import-alias "@/*" --use-npm --no-react-compiler
cd task-manager
npm run dev
```

Open http://localhost:3000. You should see the Next.js welcome page.

**What the flags mean:**

| Flag | Meaning |
|---|---|
| `--ts` | Use TypeScript (`.tsx` files) |
| `--tailwind` | Use Tailwind CSS for styling (utility classes like `p-4`, `text-xl`) |
| `--eslint` | Add a linter that catches bugs, including React hook mistakes |
| `--app` | Use the **App Router** (the modern `app/` folder) |
| `--no-src-dir` | Put `app/` at the project root, not in `src/` |
| `--import-alias "@/*"` | Lets you write `@/components/X` instead of `../../components/X` |
| `--no-react-compiler` | Keep things simple while learning (you'll learn memoization manually first) |

### 0.3 What was generated

```
task-manager/
├── app/
│   ├── layout.tsx      ← Root layout: wraps every page (<html>, <body>)
│   ├── page.tsx        ← The home page ("/")
│   └── globals.css     ← Global styles (Tailwind is imported here)
├── public/             ← Static files (images, icons)
├── next.config.ts      ← Next.js settings
├── AGENTS.md           ← Notes for AI coding assistants (you can ignore it)
├── package.json        ← Dependencies and scripts
└── tsconfig.json       ← TypeScript settings
```

Open `next.config.ts`. You'll see `cacheComponents: true`. This is the new default in Next.js 16 and matters in Steps 8–10.

**Useful commands:**

| Command | What it does |
|---|---|
| `npm run dev` | Start the dev server with hot reload |
| `npm run lint` | Check code for problems |
| `npm run build` | Make a production build (also catches many errors) |
| `npm start` | Run the production build |

### Q&A — Setup

**Q: What is the difference between React and Next.js?**
A: **React** is a library for building UI out of components. It doesn't decide how you do routing, data fetching, or server rendering. **Next.js** is a **framework built on React** that adds file-based routing, server rendering, Server Components, Server Actions, image and font optimization, and a build system.

**Q: What is the App Router?**
A: The modern way to build Next.js apps using the `app/` folder. Folders become URLs, and special files (`page.tsx`, `layout.tsx`, `loading.tsx`, `error.tsx`) have special meanings. The older `pages/` folder ("Pages Router") still exists, but new projects should use the App Router. **When following tutorials, make sure they use the App Router.**

**Q: Why TypeScript?**
A: It catches mistakes (wrong prop names, missing fields) *while you type*, before you run the code. Almost all professional React work uses TypeScript.

**Q: Why does `npm run dev` say "Turbopack"?**
A: Turbopack is the fast bundler Next.js uses by default. It turns your `.tsx` files into JavaScript the browser can run.

---

## Step 1 — JSX, components, and props

### 🎯 Goal

Show a page with a title and three tasks, using your own `TaskItem` component.

### 📖 Concepts

**Component**: a JavaScript function that returns UI. Its name **must start with a capital letter**.

```tsx
function Greeting() {
  return <h1>Hello!</h1>;
}
```

**JSX**: HTML-like syntax inside JavaScript. It compiles to function calls. Key rules:
- Return **one root element**. Wrap siblings in a `<div>` or a fragment: `<>...</>`.
- Use `className` instead of `class`, and `htmlFor` instead of `for`.
- Close every tag: `<input />`, `<br />`.
- Use `{ }` to insert any JavaScript **expression**: `{userName}`, `{1 + 2}`, `{items.length}`.

**Props**: inputs passed to a component, like HTML attributes. Props are **read-only**.

```tsx
<TaskItem title="Learn JSX" />      // passing a prop
function TaskItem({ title }) { … }   // receiving it (destructuring)
```

**Server Component (default)**: In the App Router, every component is a **Server Component** unless the file starts with `"use client"`. Server Components run on the server and send HTML to the browser. They can't use state or click handlers (you'll learn Client Components in Step 3).

**Tailwind CSS (styling)**: Instead of writing CSS files, you add small **utility classes** to `className`. Each class does one thing:

```tsx
<p className="mb-4 text-xl font-bold text-blue-600">Hello</p>
//           ↑ margin  ↑ size   ↑ weight   ↑ color
```

How to read the class names:
- **Spacing** uses a scale where **1 = 4px**: `p-4` is 16px padding, `mb-2` is 8px margin below. Directions: `p` = all sides, `px` = left and right, `py` = top and bottom, `pt`/`pb`/`pl`/`pr` = one side. The same goes for margin (`m`, `mx`, `mt`, …).
- **Colors** are `name-shade`: `bg-gray-50` (very light) up to `bg-gray-950` (very dark). `bg-` = background, `text-` = text color, `border-` = border color.
- **Variants** are prefixes that apply a class only in a certain situation: `hover:underline` (mouse over), `disabled:opacity-50` (disabled), `dark:bg-gray-900` (dark mode), `md:flex` (screens 768px and wider).

The code in every step has comments explaining each new Tailwind class the first time it appears. There's a full [Tailwind cheat sheet](#tailwind-css-cheat-sheet) near the end of this guide.

> **Tip:** Install the **Tailwind CSS IntelliSense** extension in VS Code. Hover over any class to see the exact CSS it produces, and get autocomplete while typing.

### 🛠 Build it

**Plan for this step:** Clean up the starter files, create your first reusable component (`TaskItem`), and use it three times on the home page with different props.

**1. Replace** `app/globals.css`

**What we'll do:** Remove the starter styles and keep only Tailwind, so you start from a clean slate.

```css
/* Load Tailwind CSS. It gives us utility classes like p-4, text-xl, and bg-white. */
@import "tailwindcss";
```

**2. Replace** `app/layout.tsx`

**What we'll do:** The root layout is the frame around every page. We'll set the browser tab title, add the required `<html>` and `<body>` tags, and center the content in a narrow column.

```tsx
// Import the TypeScript type for page metadata (title, description).
import type { Metadata } from "next";
// Import the global CSS once here, so it applies to every page.
import "./globals.css";

// Next.js reads this object and turns it into <title> and <meta> tags.
export const metadata: Metadata = {
  title: "Task Manager",
  description: "Learning React step by step",
};

// The root layout wraps EVERY page in the app.
// `children` is the page currently being shown (for "/", that's app/page.tsx).
export default function RootLayout({
  children,
}: {
  children: React.ReactNode; // ReactNode = anything React can render
}) {
  return (
    // The root layout must contain the <html> and <body> tags.
    <html lang="en">
      {/* In JSX, use className instead of class. Each word is a Tailwind class:
          min-h-screen  → at least as tall as the browser window
          bg-gray-50    → very light gray background (50 = lightest … 950 = darkest)
          text-gray-900 → almost-black text color */}
      <body className="min-h-screen bg-gray-50 text-gray-900">
        {/* mx-auto  → equal automatic left/right margins, which centers the element
            max-w-xl → never wider than 36rem (576px)
            p-6      → padding of 1.5rem (24px) on all four sides */}
        <main className="mx-auto max-w-xl p-6">{children}</main>
      </body>
    </html>
  );
}
```

**3. Create** `components/TaskItem.tsx`

**What we'll do:** Create your first component, in a new `components` folder at the project root (next to `app/`). It receives a task title as a **prop** and shows it as a styled list item. Because the title comes from outside, you can reuse the component for any task.

```tsx
// Describe which props TaskItem accepts. TypeScript warns you
// if you forget a prop or pass the wrong type.
type TaskItemProps = {
  title: string;
};

// A component is a function that returns JSX. Its name must start with a capital letter.
// `{ title }` pulls the `title` prop out of the props object (this is called destructuring).
export default function TaskItem({ title }: TaskItemProps) {
  // Curly braces { } insert a JavaScript value into the JSX.
  // Tailwind classes on the <li>:
  //   rounded-lg → rounded corners          border → thin 1px border
  //   bg-white   → white background         p-3    → 12px padding inside
  //   shadow-sm  → small drop shadow under the card
  return <li className="rounded-lg border bg-white p-3 shadow-sm">{title}</li>;
}
```

**4. Replace** `app/page.tsx`

**What we'll do:** Build the home page (`/`). We'll show a heading, a welcome message that uses a variable, and three `TaskItem` components with different `title` props.

```tsx
// "@/" is a shortcut for the project root, so this means ./components/TaskItem.tsx.
import TaskItem from "@/components/TaskItem";

// app/page.tsx is the page for the "/" URL.
// It has no "use client", so it's a Server Component: it runs on the server.
export default function HomePage() {
  // A normal JavaScript variable that we display in the JSX below.
  const userName = "Priya";

  return (
    // A component must return ONE root element, so everything is wrapped in a <div>.
    <div>
      {/* mb-1 → small margin below (4px)   text-2xl → large text (24px)   font-bold → bold */}
      <h1 className="mb-1 text-2xl font-bold">My Tasks</h1>
      {/* {userName} is replaced by the variable's value: "Welcome, Priya!"
          mb-4 → margin below of 16px   text-gray-500 → medium gray text */}
      <p className="mb-4 text-gray-500">Welcome, {userName}!</p>

      {/* space-y-2 → 8px of vertical space between each child (each <li>) */}
      <ul className="space-y-2">
        {/* Use your component like an HTML tag, and pass data through props. */}
        <TaskItem title="Learn JSX" />
        <TaskItem title="Learn components" />
        <TaskItem title="Learn props" />
      </ul>
    </div>
  );
}
```

### ✅ Check it works

- The page shows "My Tasks", "Welcome, Priya!", and three white task cards.
- Change `userName`, save, and the page updates instantly (hot reload).

### 🔍 How it works

```
RootLayout (app/layout.tsx)       ← wraps every page
└── HomePage (app/page.tsx)       ← passed in as `children`
    ├── <h1>, <p>
    └── <ul>
        ├── TaskItem title="Learn JSX"
        ├── TaskItem title="Learn components"
        └── TaskItem title="Learn props"
```

### ⚠️ Common mistakes

- Lowercase component name (`<taskItem />`): React treats it as an HTML tag and nothing renders.
- Using `class` instead of `className`.
- Forgetting `export default`, which causes an "Element type is invalid" error.
- Returning two sibling elements without a wrapper.

### ❓ Q&A

**Q: What does JSX compile to?**
A: Function calls that create JavaScript objects describing the UI. `<h1 className="x">Hi</h1>` becomes roughly `jsx("h1", { className: "x", children: "Hi" })`. React uses these objects to update the real DOM.

**Q: Why must component names start with a capital letter?**
A: That's how JSX tells them apart. `<div>` is an HTML tag, while `<TaskItem>` is a variable that refers to your function.

**Q: Can a component change its own props?**
A: **No.** Props are read-only. To change data over time, use **state** (Step 3). Think of props as function arguments: the *parent* decides them.

**Q: What is `children`?**
A: A special prop holding whatever you put *between* a component's tags. In `RootLayout`, `children` is the current page. `<Card><p>Hi</p></Card>` passes `<p>Hi</p>` as `children`.

**Q: What does `{ title }: TaskItemProps` mean?**
A: `{ title }` **destructures** the props object (like `const title = props.title`). `: TaskItemProps` is the TypeScript type that says what props are allowed.

**Q: What does `export const metadata` do?**
A: It's a Next.js feature that sets the `<title>` and `<meta>` tags for SEO. It only works in Server Components (`layout.tsx`/`page.tsx`).

**Q: Is `HomePage` running in the browser?**
A: No. It's a **Server Component**, so it runs on the server (or at build time) and sends plain HTML. That's why it ships zero JavaScript for itself.

**Q: What can go inside `{ }` in JSX?**
A: Any **expression** (something that produces a value): variables, math, function calls, ternaries, `.map()`. *Statements* like `if` or `for` can't go there directly.

### 🏋️ Exercise

Add a `priority` prop (`"low" | "medium" | "high"`) to `TaskItem` and display it next to the title, like `Learn JSX (high)`.

---

## Step 2 — Lists, keys, and conditional rendering

### 🎯 Goal

Render tasks from an **array of data** instead of hardcoding each one, and show different UI depending on the data.

### 📖 Concepts

**Rendering lists with `.map()`**: turn each item of an array into JSX.

```tsx
{tasks.map((task) => <TaskItem key={task.id} task={task} />)}
```

**`key` prop**: each item in a list needs a **stable, unique** `key` so React can tell which item is which when the list changes. Use IDs from your data. **Avoid array indexes** when items can be added, removed, or reordered.

**Conditional rendering**, in three common patterns:

```tsx
{isDone && <span>Done</span>}                   // show or nothing
{count === 0 ? <Empty /> : <List />}            // either/or
if (!user) return <Login />;                    // early return
```

### 🛠 Build it

**Plan for this step:** Move the task data into an array, describe its shape with a TypeScript type, and render it with `.map()`. Finished tasks get a "Done" badge, and an empty list shows a friendly message.

**1. Create** `lib/types.ts`

**What we'll do:** Create a `lib` folder at the project root for non-UI code. In it, define the shape of a task in one place so every file agrees on it.

```ts
// A "type" describes the shape of an object.
// `export` lets other files import it.
export type Task = {
  id: string; // unique id, used as the React `key`
  title: string; // the text shown to the user
  done: boolean; // true when the task is finished
};
```

**2. Create** `lib/sample-tasks.ts`

**What we'll do:** Create some starter data: an array of three tasks.

```ts
// `import type` imports only the TypeScript type (no code runs).
import type { Task } from "./types";

// Task[] means "an array of Task objects".
export const sampleTasks: Task[] = [
  { id: "1", title: "Learn JSX", done: true },
  { id: "2", title: "Learn components and props", done: true },
  { id: "3", title: "Learn lists and keys", done: false },
];
```

**3. Replace** `components/TaskItem.tsx`

**What we'll do:** Instead of just a title, the component now receives a whole `task` object. Finished tasks are crossed out and get a green "Done" badge.

```tsx
import type { Task } from "@/lib/types";

type TaskItemProps = {
  task: Task; // the whole task object (id, title, done)
};

export default function TaskItem({ task }: TaskItemProps) {
  return (
    // New Tailwind classes:
    //   flex            → put children side by side in a row (flexbox)
    //   items-center    → center them vertically
    //   justify-between → push the first child to the left and the last to the right
    <li className="flex items-center justify-between rounded-lg border bg-white p-3 shadow-sm">
      {/* Ternary (condition ? a : b): choose the CSS classes based on task.done.
          text-gray-400 → light gray   line-through → a line through the text */}
      <span className={task.done ? "text-gray-400 line-through" : ""}>
        {task.title}
      </span>

      {/* `&&`: show the badge only when task.done is true; otherwise show nothing.
          Badge classes: rounded → slightly rounded corners
          bg-green-100 → light green background   text-green-700 → dark green text
          px-2 → 8px padding left and right       py-0.5 → 2px padding top and bottom
          text-xs → extra-small text (12px) */}
      {task.done && (
        <span className="rounded bg-green-100 px-2 py-0.5 text-xs text-green-700">
          Done
        </span>
      )}
    </li>
  );
}
```

**4. Replace** `app/page.tsx`

**What we'll do:** Loop over the tasks array with `.map()` to create one `TaskItem` per task. If the array is empty, show a message instead.

```tsx
import TaskItem from "@/components/TaskItem";
import { sampleTasks } from "@/lib/sample-tasks";

export default function HomePage() {
  const tasks = sampleTasks;

  return (
    <div>
      <h1 className="mb-4 text-2xl font-bold">My Tasks</h1>

      {/* Conditional rendering: show the empty message OR the list. */}
      {tasks.length === 0 ? (
        <p className="text-gray-500">No tasks yet. Enjoy your day! 🎉</p>
      ) : (
        <ul className="space-y-2">
          {/* .map() turns each task object into a <TaskItem> element.
              `key` must be unique and stable so React can tell the items apart. */}
          {tasks.map((task) => (
            <TaskItem key={task.id} task={task} />
          ))}
        </ul>
      )}
    </div>
  );
}
```

### ✅ Check it works

- Two tasks are crossed out with a green "Done" badge, and one is not.
- Temporarily change `const tasks = sampleTasks;` to `const tasks: Task[] = [];` (import the type). The empty message appears. Change it back afterward.

### ⚠️ Common mistakes

- **Missing `key`**: the browser console warns "Each child in a list should have a unique key prop."
- **Putting `key` inside the child**: `key` goes on the element *returned by `map`* (`<TaskItem key=…>`), not on the `<li>` inside `TaskItem`.
- **The `0 &&` trap**: `{tasks.length && <List />}` renders the number **0** when the list is empty. Use `tasks.length > 0 && …`.

### ❓ Q&A

**Q: Why does React need `key`?**
A: When a list changes, React compares old and new items. Keys let it match "this is the same task as before" and only update what changed. Without good keys, React may reuse the wrong DOM element, mixing up input values, checkbox states, or animations.

**Q: Why not use the array index as `key`?**
A: If you delete item #0, every item's index shifts, so React thinks every item changed and can attach state to the wrong item. An index is only OK for static lists that never reorder.

**Q: Is `key` available as a prop inside the component?**
A: No. `key` is used by React itself and is **not** passed to your component. If you need the ID inside, pass it separately (we pass the whole `task`).

**Q: `&&` vs. ternary: when should I use which?**
A: Use `&&` for "show this or nothing". Use the ternary `a ? b : c` for "show this *or* that".

**Q: Why put types in `lib/types.ts`?**
A: Several components share the `Task` type. Keeping it in one place means one change updates everything, and TypeScript will flag every place that needs fixing.

**Q: Can I use `if` statements in JSX?**
A: Not directly inside `{ }`, but you can use `if` *before* the `return`, or move logic into a variable or helper function.

### 🏋️ Exercise

Show a count above the list, like `3 tasks (2 done)`. *Hint:* `tasks.filter(t => t.done).length`.

---

## Step 3 — State, events, and forms (`useState`)

### 🎯 Goal

Make the app **interactive**: add new tasks with a form and delete tasks with a button.

### 📖 Concepts

**State** is data that changes over time and should update the UI when it does.

```tsx
const [count, setCount] = useState(0);
//      ↑ value  ↑ setter          ↑ initial value
```

- Calling the setter **re-renders** the component with the new value.
- **Never mutate state directly** (`tasks.push(x)` ❌). Always create a **new** array or object:

```tsx
setTasks([...tasks, newTask]);                    // add
setTasks(tasks.filter((t) => t.id !== id));       // remove
setTasks(tasks.map((t) => (t.id === id ? { ...t, done: true } : t))); // update
```

- **Functional updates** (`setTasks(prev => …)`) use the latest value. Prefer them when the new state depends on the old one.

**Events**: pass a function, don't call it.

```tsx
<button onClick={handleClick}>OK</button>          ✅
<button onClick={() => remove(id)}>Delete</button> ✅ (arrow function to pass args)
<button onClick={handleClick()}>OK</button>        ❌ (runs immediately on render)
```

**Controlled input**: React state is the single source of truth for an input's value.

```tsx
<input value={title} onChange={(e) => setTitle(e.target.value)} />
```

**`"use client"`**: Hooks like `useState` and event handlers like `onClick` only work in **Client Components**. Put `"use client"` at the **top of the file**. Everything that file imports also becomes client code.

**Passing functions as props (callbacks)**: a child can ask its parent to change state by calling a function the parent passed down, like `onAdd` or `onDelete`.

### 🛠 Build it

**Plan for this step:** Add a form to type new tasks and a Delete button on each task. For the list to change on screen, it must live in **state**. You'll build three pieces:
- `AddTaskForm`: the input and Add button
- `TaskItem`: updated with a Delete button
- `TaskApp`: a new component that owns the task list and the add/delete logic

**How to practice Steps 3–10:** Attempt the instructions without opening the solution. Open hints one at a time if stuck, then compare your work with the commented solution. Explain the concepts in your own words, complete the exercise, and return later to rebuild a small variation without looking. Share your attempt for feedback or ask for another hint before requesting the answer.

Open the Markdown preview in VS Code to click the hints and solutions; in the editor source the answers remain visible.

**1. Create** `components/AddTaskForm.tsx`

**Your challenge:**
1. Make a Client Component that accepts a function for adding a title.
2. Store the input text in state and keep the input synchronized as you type.
3. Disable Add for empty or whitespace-only text.
4. On form submission, prevent a page reload, trim the title, reject empty text, call the function prop, and clear the input.

<details>
<summary>Hint: connecting the input</summary>

An input is controlled when its value comes from state and its change handler updates that state. Handle submission on the form so Enter works too.

</details>

<details>
<summary>Show solution: AddTaskForm</summary>

```tsx
// This file uses a hook (useState) and events (onSubmit), so it must be a Client Component.
// "use client" must be the very first line of the file.
"use client";

import { useState } from "react";

type AddTaskFormProps = {
  // A function prop. The parent decides what happens when a task is added.
  onAdd: (title: string) => void;
};

export default function AddTaskForm({ onAdd }: AddTaskFormProps) {
  // `title` holds what the user has typed. Calling `setTitle` updates it and re-renders.
  // useState("") means it starts as an empty string.
  const [title, setTitle] = useState("");

  // Runs when the form is submitted (clicking Add or pressing Enter).
  function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    // Stop the browser's default behavior, which is to reload the page.
    event.preventDefault();
    const trimmed = title.trim(); // remove spaces at the start and end
    if (!trimmed) return; // ignore empty input
    onAdd(trimmed); // tell the parent about the new task
    setTitle(""); // clear the input
  }

  return (
    // flex → children in a row   gap-2 → 8px gap between them   mb-4 → 16px margin below
    <form onSubmit={handleSubmit} className="mb-4 flex gap-2">
      {/* Controlled input: `value` comes from state, and `onChange`
          updates the state on every keystroke.
          flex-1 → grow to fill all the leftover space in the row
          px-3 → 12px padding left/right   py-2 → 8px padding top/bottom */}
      <input
        value={title}
        onChange={(event) => setTitle(event.target.value)}
        placeholder="What needs to be done?"
        className="flex-1 rounded-lg border px-3 py-2"
      />
      {/* The button is disabled while the input is empty.
          bg-blue-600 → blue background   text-white → white text
          disabled:opacity-50 → a "variant": the part after "disabled:" applies
          ONLY while the button is disabled (50% see-through, so it looks faded). */}
      <button
        type="submit"
        disabled={!title.trim()}
        className="rounded-lg bg-blue-600 px-4 py-2 text-white disabled:opacity-50"
      >
        Add
      </button>
    </form>
  );
}
```

</details>

**2. Replace** `components/TaskItem.tsx`

**Your challenge:** Keep the task title and Done badge. Accept a delete callback and add a button that passes it the task's ID when clicked.

<details>
<summary>Hint: calling the parent</summary>

Pass the click handler a function that calls the callback later, not the result of calling the callback during render.

</details>

<details>
<summary>Show solution: TaskItem</summary>

```tsx
import type { Task } from "@/lib/types";

type TaskItemProps = {
  task: Task;
  onDelete: (id: string) => void; // called with the task's id when Delete is clicked
};

export default function TaskItem({ task, onDelete }: TaskItemProps) {
  return (
    <li className="flex items-center justify-between gap-2 rounded-lg border bg-white p-3 shadow-sm">
      <span className={task.done ? "text-gray-400 line-through" : ""}>
        {task.title}
      </span>
      <div className="flex items-center gap-2">
        {task.done && (
          <span className="rounded bg-green-100 px-2 py-0.5 text-xs text-green-700">
            Done
          </span>
        )}
        {/* Wrap the call in an arrow function so it runs on click, not during render.
            text-sm → small text (14px)   text-red-600 → red text
            hover:underline → underline only while the mouse is over the button */}
        <button
          onClick={() => onDelete(task.id)}
          className="text-sm text-red-600 hover:underline"
        >
          Delete
        </button>
      </div>
    </li>
  );
}
```

</details>

**3. Create** `components/TaskApp.tsx`

**Your challenge:**
1. Store the Step 2 sample tasks in state.
2. Add functions to append a new task with a unique ID and remove a task by ID, without mutating state.
3. Pass the functions to the form and task items.
4. Show an empty message or render the tasks with stable keys.

<details>
<summary>Hint: updating the list</summary>

Use a functional state update when the new list depends on the previous list. An array's filter method creates a new array.

</details>

<details>
<summary>Show solution: TaskApp</summary>

```tsx
"use client";

import { useState } from "react";
import AddTaskForm from "@/components/AddTaskForm";
import TaskItem from "@/components/TaskItem";
import { sampleTasks } from "@/lib/sample-tasks";
import type { Task } from "@/lib/types";

export default function TaskApp() {
  // The task list lives in state and starts with the sample tasks.
  // <Task[]> tells TypeScript that this state is an array of tasks.
  const [tasks, setTasks] = useState<Task[]>(sampleTasks);

  function addTask(title: string) {
    // crypto.randomUUID() creates a unique id (built into browsers).
    const newTask: Task = { id: crypto.randomUUID(), title, done: false };
    // Never change state directly (no tasks.push!). Make a NEW array instead:
    // [...prev, newTask] copies the old tasks and adds the new one at the end.
    // `prev` is the latest list, provided by React.
    setTasks((prev) => [...prev, newTask]);
  }

  function deleteTask(id: string) {
    // filter() returns a NEW array without the task that has this id.
    setTasks((prev) => prev.filter((task) => task.id !== id));
  }

  return (
    <div>
      {/* Pass addTask down. The form calls it when submitted. */}
      <AddTaskForm onAdd={addTask} />

      {tasks.length === 0 ? (
        <p className="text-gray-500">No tasks yet. Enjoy your day! 🎉</p>
      ) : (
        <ul className="space-y-2">
          {/* Each TaskItem gets its task plus the deleteTask function. */}
          {tasks.map((task) => (
            <TaskItem key={task.id} task={task} onDelete={deleteTask} />
          ))}
        </ul>
      )}
    </div>
  );
}
```

</details>

**4. Replace** `app/page.tsx`

**Your challenge:** Keep the page as a Server Component. Show a heading and render the interactive task app beneath it.

<details>
<summary>Hint: composing components</summary>

Import the task app and use it as a component inside the page.

</details>

<details>
<summary>Show solution: home page</summary>

```tsx
import TaskApp from "@/components/TaskApp";

// Still a Server Component. Only TaskApp (and the files it imports) runs in the browser.
export default function HomePage() {
  return (
    <div>
      <h1 className="mb-4 text-2xl font-bold">My Tasks</h1>
      <TaskApp />
    </div>
  );
}
```

</details>

### ✅ Check it works

- Type a task and press **Add** (or Enter). It appears at the bottom, and the input clears.
- The **Add** button is disabled while the input is empty.
- **Delete** removes a task.
- Refresh the page. Your changes disappear (state lives in memory; we fix this in Step 5).

### 🔍 How data flows

```
TaskApp  (owns: tasks state)
├── AddTaskForm   (owns: title state)  ──onAdd(title)──▶ TaskApp.addTask
└── TaskItem × N  (no state)           ──onDelete(id)──▶ TaskApp.deleteTask
```

Data flows **down** as props, and events flow **up** as callback calls. This is called **one-way data flow**.

### ⚠️ Common mistakes

- Forgetting `"use client"`, which causes the error *"useState only works in Client Components"*.
- `onClick={onDelete(task.id)}`: calls delete during render, which deletes everything or loops. Use `() => onDelete(task.id)`.
- Forgetting `event.preventDefault()`: the browser reloads the page on form submit.
- Mutating state: `tasks.push(t); setTasks(tasks)` won't re-render, because it's the same array reference.
- Reading state right after setting it: `setTitle("x"); console.log(title)` still logs the **old** value. The new value arrives on the next render.

### ❓ Q&A

**Q: Why doesn't `let count = 0; count++` work in a component?**
A: A component function runs again on every render, so local variables reset to `0`. Changing a normal variable also doesn't tell React to re-render. `useState` gives you a value that **persists between renders** and a setter that **triggers a re-render**.

**Q: Why must state be immutable?**
A: React decides whether something changed by comparing references (`oldTasks === newTasks`). If you mutate the same array, the reference is the same, so React may skip the update. New arrays and objects also make bugs easier to track.

**Q: When should I use `setX(prev => …)` instead of `setX(newValue)`?**
A: Whenever the new value depends on the old value. React may **batch** several updates, and `prev` is guaranteed to be the latest. For example, calling `setCount(count + 1)` three times adds 1, but `setCount(c => c + 1)` three times adds 3.

**Q: Controlled vs. uncontrolled inputs?**
A: **Controlled**: React state holds the value (`value` + `onChange`). Easy to validate, reset, or disable a button as you type. **Uncontrolled**: the DOM holds the value, and you read it on submit (`FormData` or a ref). Step 10 uses uncontrolled inputs with Server Actions.

**Q: Why is `TaskItem` using `onClick` without `"use client"`?**
A: `"use client"` marks a **boundary**. `TaskApp` has it, so everything it imports (`TaskItem`, `AddTaskForm`) is bundled as client code too. You only need the directive at the **entry point** of client code. (`AddTaskForm` has it anyway because it uses hooks and could be imported from a Server Component someday.)

**Q: What's the difference between a Server Component and a Client Component?**
A:

| | Server Component (default) | Client Component (`"use client"`) |
|---|---|---|
| Runs | On the server | On the server for the first HTML, then in the browser |
| `useState`, `useEffect`, `onClick` | ❌ | ✅ |
| `async`/`await` data directly | ✅ | ❌ (use hooks or libraries) |
| Access secrets or the database | ✅ | ❌ |
| JS sent to browser | None | Yes |

**Rule of thumb:** keep components on the server by default, and add `"use client"` only where you need interactivity, as far down the tree as possible.

**Q: Where does `crypto.randomUUID()` come from?**
A: It's built into modern browsers and Node.js. It creates a random unique ID string, which is perfect for `key`.

### Interview practice

Answer aloud before opening each explanation.

**1. What makes an input controlled?**

<details>
<summary>Show answer</summary>

React state supplies its value, and an event handler updates that state as the user types.

</details>

**2. Why use a functional update when adding a task?**

<details>
<summary>Show answer</summary>

The next list depends on the previous list. A functional update receives the latest pending state, including queued updates.

</details>

**3. What happens if a click handler calls the delete function during render?**

<details>
<summary>Show answer</summary>

It runs immediately instead of waiting for a click and can trigger unwanted updates or a render loop. Pass a function instead.

</details>

### 🏋️ Exercise

Add a **"Clear all"** button below the list that removes all tasks. Then show a `window.confirm("Are you sure?")` before clearing.

---

## Step 4 — Lifting state up and derived state

### 🎯 Goal

Add a checkbox to mark tasks done, a filter bar (All / Active / Done), and a "tasks left" counter.

### 📖 Concepts

**Lifting state up**: when two components need the same data, move the state to their **closest common parent** and pass it down. `FilterBar` and the task list both need `filter`, so `TaskApp` owns it.

**Derived state**: if a value can be **calculated** from existing state or props, **don't store it in state**. Compute it during render:

```tsx
const remaining = tasks.filter((t) => !t.done).length;  // ✅ derived
// const [remaining, setRemaining] = useState(0);        // ❌ duplicate state that can drift out of sync
```

**Minimal state**: store only what you can't compute. Here that's `tasks` and `filter`. Everything else (`visibleTasks`, `remaining`) is derived.

### 🛠 Build it

**Plan for this step:** Add a checkbox to mark tasks as done, filter buttons (All / Active / Done), and a "tasks left" counter. The selected filter becomes a new piece of state in `TaskApp`. The visible list and the counter are **calculated** from state, not stored.

**Practice first:**
1. Extend the shared types with the three permitted filters.
2. Build a filter bar that displays the choices and notifies its parent when one is selected.
3. Give each task a controlled checkbox and a callback for toggling it.
4. In the parent, store the chosen filter, update tasks immutably, and derive the visible list and remaining count.
5. Test each filter, including adding a task while Done is selected.

<details>
<summary>Hint 1: where does state belong?</summary>

The common parent owns the selected filter and the task list; the filter bar and task items receive values and callbacks.

</details>

<details>
<summary>Hint 2: calculating the display</summary>

Use the current tasks and filter to calculate the visible list during render. Count unfinished tasks from the complete list, not the filtered list.

</details>

**1. Replace** `lib/types.ts`

**What we'll do:** Add a `Filter` type that allows only three values, so typos like `"activ"` are caught by TypeScript.

<details>
<summary>Show solution: lib/types.ts</summary>

```ts
export type Task = {
  id: string;
  title: string;
  done: boolean;
};

// A "union type": a Filter can only be one of these three strings.
export type Filter = "all" | "active" | "done";
```

</details>

**2. Create** `components/FilterBar.tsx`

**What we'll do:** Show three filter buttons and highlight the selected one. Clicking a button calls `onChange` with that filter. `FilterBar` has no state of its own; the parent owns `filter`.

<details>
<summary>Show solution: components/FilterBar.tsx</summary>

```tsx
import type { Filter } from "@/lib/types";

// The buttons to show, in order.
const FILTERS: Filter[] = ["all", "active", "done"];

type FilterBarProps = {
  current: Filter; // the filter that is selected right now
  onChange: (filter: Filter) => void; // called when a button is clicked
};

export default function FilterBar({ current, onChange }: FilterBarProps) {
  return (
    <div className="mb-4 flex gap-2">
      {/* One button per filter. The selected one is blue; the others are gray.
          The className is a template string (backticks), so we can mix fixed classes
          with a ${...} part that changes:
            rounded-full → pill shape   px-3 py-1 → padding   capitalize → "all" shows as "All"
            bg-gray-200 → light gray background for unselected buttons */}
      {FILTERS.map((filter) => (
        <button
          key={filter}
          onClick={() => onChange(filter)}
          className={`rounded-full px-3 py-1 text-sm capitalize ${
            current === filter ? "bg-blue-600 text-white" : "bg-gray-200"
          }`}
        >
          {filter}
        </button>
      ))}
    </div>
  );
}
```

</details>

**3. Replace** `components/TaskItem.tsx`

**What we'll do:** Replace the "Done" badge with a checkbox. Checking it calls `onToggle(task.id)`. Wrapping the checkbox and title in a `<label>` makes the title clickable too.

<details>
<summary>Show solution: components/TaskItem.tsx</summary>

```tsx
import type { Task } from "@/lib/types";

type TaskItemProps = {
  task: Task;
  onToggle: (id: string) => void; // called when the checkbox is clicked
  onDelete: (id: string) => void; // called when Delete is clicked
};

export default function TaskItem({ task, onToggle, onDelete }: TaskItemProps) {
  return (
    <li className="flex items-center justify-between gap-2 rounded-lg border bg-white p-3 shadow-sm">
      {/* Clicking anywhere in a <label> also clicks the checkbox inside it.
          flex-1 → take the free space (pushing Delete to the right)
          cursor-pointer → show the hand cursor on hover, so it looks clickable */}
      <label className="flex flex-1 cursor-pointer items-center gap-2">
        {/* Controlled checkbox: `checked` comes from the task data. */}
        <input
          type="checkbox"
          checked={task.done}
          onChange={() => onToggle(task.id)}
        />
        <span className={task.done ? "text-gray-400 line-through" : ""}>
          {task.title}
        </span>
      </label>
      <button
        onClick={() => onDelete(task.id)}
        className="text-sm text-red-600 hover:underline"
      >
        Delete
      </button>
    </li>
  );
}
```

</details>

**4. Replace** `components/TaskApp.tsx`

**What we'll do:** Add `filter` state and a `toggleTask` function. Then compute two **derived values**: `visibleTasks` (tasks that match the filter) and `remaining` (the number of unfinished tasks). They're recalculated on every render, so they're always correct.

<details>
<summary>Show solution: components/TaskApp.tsx</summary>

```tsx
"use client";

import { useState } from "react";
import AddTaskForm from "@/components/AddTaskForm";
import FilterBar from "@/components/FilterBar";
import TaskItem from "@/components/TaskItem";
import { sampleTasks } from "@/lib/sample-tasks";
import type { Filter, Task } from "@/lib/types";

export default function TaskApp() {
  // Two pieces of state: the tasks, and which filter is selected.
  const [tasks, setTasks] = useState<Task[]>(sampleTasks);
  const [filter, setFilter] = useState<Filter>("all");

  // Derived values: calculated during render, never stored in state.
  // Keep only the tasks that match the current filter.
  const visibleTasks = tasks.filter((task) => {
    if (filter === "active") return !task.done;
    if (filter === "done") return task.done;
    return true; // "all"
  });
  // Count the tasks that are not done.
  const remaining = tasks.filter((task) => !task.done).length;

  function addTask(title: string) {
    const newTask: Task = { id: crypto.randomUUID(), title, done: false };
    setTasks((prev) => [...prev, newTask]);
  }

  function toggleTask(id: string) {
    // map() returns a NEW array. For the matching task, return a NEW object
    // with `done` flipped ({ ...task } copies all its fields). Return other tasks unchanged.
    setTasks((prev) =>
      prev.map((task) =>
        task.id === id ? { ...task, done: !task.done } : task,
      ),
    );
  }

  function deleteTask(id: string) {
    setTasks((prev) => prev.filter((task) => task.id !== id));
  }

  return (
    <div>
      <AddTaskForm onAdd={addTask} />
      {/* setFilter has exactly the shape onChange expects, so pass it directly. */}
      <FilterBar current={filter} onChange={setFilter} />

      {/* Render visibleTasks (the filtered list), not tasks. */}
      {visibleTasks.length === 0 ? (
        <p className="text-gray-500">Nothing to show here.</p>
      ) : (
        <ul className="space-y-2">
          {visibleTasks.map((task) => (
            <TaskItem
              key={task.id}
              task={task}
              onToggle={toggleTask}
              onDelete={deleteTask}
            />
          ))}
        </ul>
      )}

      {/* Use "task" or "tasks" depending on the count.
          mt-4 → 16px margin above (mt = margin-top, mb = margin-bottom) */}
      <p className="mt-4 text-sm text-gray-500">
        {remaining} {remaining === 1 ? "task" : "tasks"} left
      </p>
    </div>
  );
}
```

</details>

### ✅ Check it works

- Checking or unchecking a box crosses out the task and updates "X tasks left".
- **Active** shows only unfinished tasks, **Done** shows only finished ones, and **All** shows everything.
- Add a task while on "Done". It's added (you'll see it under "All" or "Active").

### ⚠️ Common mistakes

- Storing `visibleTasks` or `remaining` in state and trying to keep them in sync with `useEffect`. Just compute them.
- Mutating inside `map`: `task.done = !task.done; return task;` ❌. Return a **new object**: `{ ...task, done: !task.done }` ✅.
- Using `onClick` on a checkbox instead of `onChange` (React warns about a controlled checkbox without `onChange`).

### ❓ Q&A

**Q: What does "lifting state up" mean?**
A: Moving state from a child to a parent so siblings can share it. The parent becomes the **single source of truth** and passes the value plus a setter or callback down.

**Q: How do I decide where state should live?**
A: Find every component that reads or changes it, then put the state in their **closest common ancestor**. If only one component uses it, keep it there (like `title` in `AddTaskForm`).

**Q: Isn't filtering on every render slow?**
A: Not for normal list sizes. Filtering 1,000 items takes well under a millisecond. Optimize only when you measure a problem (`useMemo` is the tool, covered later).

**Q: What does `{ ...task, done: !task.done }` do?**
A: The **spread operator** copies all fields of `task` into a new object, then overrides `done`. The original object is unchanged.

**Q: Why can we pass `setFilter` directly to `onChange`?**
A: `onChange` expects `(filter: Filter) => void`, and `setFilter` has exactly that shape. No wrapper function is needed.

**Q: What's the difference between props and state?**
A: **Props** come from the parent and are read-only in the child. **State** is owned by the component and changes over time. A parent's state often becomes a child's props.

### Interview practice

**1. Where should shared state live?**

<details>
<summary>Show answer</summary>

In the closest common ancestor that needs to coordinate the components using it.

</details>

**2. Why derive the remaining count instead of storing it?**

<details>
<summary>Show answer</summary>

It can be calculated from tasks during render, so there is no duplicate state to keep synchronized.

</details>

**3. How do you update one task without mutating state?**

<details>
<summary>Show answer</summary>

Create a new array and a new object for the changed task, leaving the original array and object untouched.

</details>

### 🏋️ Exercise

Add a **"Clear completed"** button that deletes all done tasks. Show it only when at least one task is done.

---

## Step 5 — Side effects (`useEffect`) and localStorage

### 🎯 Goal

Save tasks in the browser's **localStorage** so they survive a page refresh, keep the **tab title** in sync, and sync tasks **between tabs**.

### 📖 Concepts

**Side effect**: anything that reaches *outside* React, such as the browser tab title, localStorage, timers, subscriptions, or network connections.

**`useEffect`** runs code **after** React has rendered and updated the screen:

```tsx
useEffect(() => {
  // effect: sync with an external system
  return () => {
    // cleanup (optional): undo the effect
  };
}, [dependencies]);
```

| Dependency array | When the effect runs |
|---|---|
| `[a, b]` | After the first render and whenever `a` or `b` changes |
| `[]` | Once after the first render (mount) |
| *(omitted)* | After **every** render (rarely what you want) |

**Cleanup** runs before the effect re-runs and when the component is removed (unmounted). Use it to remove listeners, clear timers, or close connections.

**The golden rule (from react.dev): "You Might Not Need an Effect."** Effects are for **synchronizing with external systems**. Don't use them to:
- compute derived values (Step 4: compute during render), or
- respond to user clicks (put that code in the event handler).

**Lazy initial state**: `useState(loadTasks)` (passing the function itself, **not** `loadTasks()`) runs `loadTasks` **only on the first render**.

**Why `ssr: false`?** Client Components still render on the **server** first to produce HTML. The server has no `localStorage`, so `loadTasks()` would crash there. `next/dynamic` with `ssr: false` tells Next.js to render `TaskApp` **only in the browser**.

### 🛠 Build it

**Plan for this step:** Save tasks in the browser's localStorage so they survive a refresh. You'll:
1. Write small helper functions to load and save tasks.
2. Make `TaskApp` render only in the browser, because the server has no localStorage.
3. Add three effects to `TaskApp`: save tasks, update the tab title, and sync with other tabs.

**Practice first:**
1. Create helpers to load and save the task array as JSON in browser storage.
2. Make a browser-only wrapper for the task app so its initial storage read does not run on the server.
3. Initialize the task state from storage and synchronize changes back to storage.
4. Synchronize the tab title and listen for changes from other tabs; clean up the listener.
5. Check refresh, title updates, and synchronization in two tabs.

<details>
<summary>Hint 1: where can browser APIs run?</summary>

Client Components can still render on the server. In this example, a browser-only dynamic wrapper makes the initial storage read possible.

</details>

<details>
<summary>Hint 2: effects and cleanup</summary>

Effects synchronize with external systems. List the values each effect uses, and remove the storage event listener in its cleanup.

</details>

**1. Create** `lib/storage.ts`

**What we'll do:** Write two helpers. `loadTasks` reads the saved tasks, or returns the sample tasks if nothing is saved or the saved data is broken. `saveTasks` writes the tasks. localStorage can only store strings, so we convert with JSON.

<details>
<summary>Show solution: lib/storage.ts</summary>

```ts
import { sampleTasks } from "./sample-tasks";
import type { Task } from "./types";

// The name our data is saved under in localStorage.
export const STORAGE_KEY = "tasks";

export function loadTasks(): Task[] {
  // try/catch: if the saved text isn't valid JSON, fall back instead of crashing.
  try {
    const saved = localStorage.getItem(STORAGE_KEY); // a string, or null if nothing is saved
    // JSON.parse turns the saved text back into an array of tasks.
    return saved ? (JSON.parse(saved) as Task[]) : sampleTasks;
  } catch {
    return sampleTasks;
  }
}

export function saveTasks(tasks: Task[]) {
  // JSON.stringify turns the array into text so localStorage can store it.
  localStorage.setItem(STORAGE_KEY, JSON.stringify(tasks));
}
```

</details>

**2. Create** `components/ClientTaskApp.tsx`

**What we'll do:** Make a small wrapper that loads `TaskApp` **only in the browser**. Without it, Next.js would also render `TaskApp` on the server, where `localStorage` doesn't exist, and it would crash.

<details>
<summary>Show solution: components/ClientTaskApp.tsx</summary>

```tsx
// `ssr: false` is only allowed inside a Client Component.
"use client";

import dynamic from "next/dynamic";

// dynamic() loads a component lazily.
// ssr: false = skip rendering on the server; render only in the browser.
const ClientTaskApp = dynamic(() => import("@/components/TaskApp"), {
  ssr: false,
  // Shown while TaskApp's code is loading in the browser.
  loading: () => <p className="text-gray-500">Loading tasks…</p>,
});

export default ClientTaskApp;
```

</details>

**3. Replace** `components/TaskApp.tsx`

**What we'll do:** Load the first tasks from localStorage, then add three `useEffect`s for things that live outside React: saving to localStorage, the browser tab title, and listening for changes from other tabs.

<details>
<summary>Show solution: components/TaskApp.tsx</summary>

```tsx
"use client";

import { useEffect, useState } from "react";
import AddTaskForm from "@/components/AddTaskForm";
import FilterBar from "@/components/FilterBar";
import TaskItem from "@/components/TaskItem";
import { loadTasks, saveTasks, STORAGE_KEY } from "@/lib/storage";
import type { Filter, Task } from "@/lib/types";

export default function TaskApp() {
  // Lazy initializer: pass the function itself (loadTasks), not loadTasks().
  // React calls it only on the first render.
  const [tasks, setTasks] = useState<Task[]>(loadTasks);
  const [filter, setFilter] = useState<Filter>("all");

  // Derived values: calculated during render, never stored in state.
  const visibleTasks = tasks.filter((task) => {
    if (filter === "active") return !task.done;
    if (filter === "done") return task.done;
    return true;
  });
  const remaining = tasks.filter((task) => !task.done).length;

  // Effect 1: save to localStorage whenever tasks change.
  // [tasks] is the dependency array: run again only when `tasks` changes.
  useEffect(() => {
    saveTasks(tasks);
  }, [tasks]);

  // Effect 2: keep the browser tab title in sync, e.g. "(2) Task Manager".
  useEffect(() => {
    document.title = `(${remaining}) Task Manager`;
  }, [remaining]);

  // Effect 3: subscribe to changes from other tabs, and clean up on unmount.
  // [] = run only once, after the first render.
  useEffect(() => {
    // The browser fires a "storage" event when ANOTHER tab changes localStorage.
    function handleStorage(event: StorageEvent) {
      if (event.key === STORAGE_KEY) setTasks(loadTasks());
    }
    window.addEventListener("storage", handleStorage);
    // Cleanup: React calls this when the component is removed, so the listener doesn't leak.
    return () => window.removeEventListener("storage", handleStorage);
  }, []);

  function addTask(title: string) {
    const newTask: Task = { id: crypto.randomUUID(), title, done: false };
    setTasks((prev) => [...prev, newTask]);
  }

  function toggleTask(id: string) {
    setTasks((prev) =>
      prev.map((task) =>
        task.id === id ? { ...task, done: !task.done } : task,
      ),
    );
  }

  function deleteTask(id: string) {
    setTasks((prev) => prev.filter((task) => task.id !== id));
  }

  return (
    <div>
      <AddTaskForm onAdd={addTask} />
      <FilterBar current={filter} onChange={setFilter} />

      {visibleTasks.length === 0 ? (
        <p className="text-gray-500">Nothing to show here.</p>
      ) : (
        <ul className="space-y-2">
          {visibleTasks.map((task) => (
            <TaskItem
              key={task.id}
              task={task}
              onToggle={toggleTask}
              onDelete={deleteTask}
            />
          ))}
        </ul>
      )}

      <p className="mt-4 text-sm text-gray-500">
        {remaining} {remaining === 1 ? "task" : "tasks"} left
      </p>
    </div>
  );
}
```

</details>

**4. Replace** `app/page.tsx`

**What we'll do:** Render the browser-only wrapper instead of `TaskApp` directly.

<details>
<summary>Show solution: app/page.tsx</summary>

```tsx
import ClientTaskApp from "@/components/ClientTaskApp";

export default function HomePage() {
  return (
    <div>
      <h1 className="mb-4 text-2xl font-bold">My Tasks</h1>
      {/* The heading renders on the server; the task list loads in the browser. */}
      <ClientTaskApp />
    </div>
  );
}
```

</details>

### ✅ Check it works

- Add a task and **refresh**. It's still there.
- The browser tab title shows e.g. `(2) Task Manager` and updates as you check tasks.
- Open the app in **two tabs**, then add a task in one. It appears in the other.
- DevTools → **Application** → **Local Storage** → `http://localhost:3000` shows a `tasks` key with JSON.
- To reset: delete the `tasks` key in DevTools, then refresh.

### ⚠️ Common mistakes

- **`localStorage is not defined`**: the code ran on the server. Only touch browser APIs in effects, event handlers, or components rendered with `ssr: false`.
- **Missing dependencies**: an effect using `remaining` must list `[remaining]`. The ESLint `react-hooks/exhaustive-deps` rule warns you.
- **Infinite loop**: an effect that sets state it depends on, e.g. `useEffect(() => setCount(count + 1), [count])`.
- **`setState` directly inside an effect body**: the React ESLint rule `react-hooks/set-state-in-effect` flags this. Older tutorials load localStorage like `useEffect(() => setTasks(load()), [])`. Use a **lazy initializer** instead, as shown here.
- **No cleanup**: adding an event listener without removing it causes duplicate listeners and memory leaks.
- `useState(loadTasks())` (with parentheses) calls `loadTasks` on **every** render. Pass the function itself: `useState(loadTasks)`.

### ❓ Q&A

**Q: When does `useEffect` run?**
A: **After** React commits the render to the screen. It never blocks painting. It re-runs only when a dependency changes (compared with `Object.is`).

**Q: Why do my effects run twice in development?**
A: React **Strict Mode** (on by default in Next.js dev) mounts, unmounts, and re-mounts components once to help you find missing cleanups. It does **not** happen in production. If double-running breaks your app, your effect is missing a cleanup.

**Q: What is the cleanup function for?**
A: Undoing what the effect did, like removing listeners, clearing `setInterval`, or closing sockets. React calls it before re-running the effect and when the component unmounts.

**Q: When should I *not* use `useEffect`?**
A: (1) Calculating values from props or state: do it during render. (2) Handling user actions: do it in the event handler. (3) Fetching data in Next.js: prefer Server Components (Step 9). (4) Resetting state when a prop changes: use a `key` instead.

**Q: Why doesn't Effect 1 run in a loop when Effect 3 calls `setTasks`?**
A: The `storage` event only fires in **other** tabs, not the tab that wrote the value. Saving in tab A triggers the event in tab B, which loads and saves the **same** data, and nothing fires back in A for an unchanged value.

**Q: What does `dynamic(..., { ssr: false })` cost?**
A: That part of the page isn't in the initial HTML, so users briefly see "Loading tasks…" and search engines don't see the tasks. That's fine for private, per-user data like this. For public content, render on the server (Step 9).

**Q: What's the difference between `useEffect` and `useLayoutEffect`?**
A: `useLayoutEffect` runs **before** the browser paints, so it blocks visual updates. Use it only to measure layout (like element sizes) and avoid flicker. Default to `useEffect`.

### Interview practice

**1. When is an effect appropriate?**

<details>
<summary>Show answer</summary>

Use an effect to synchronize with an external system, such as a browser event listener or storage, not merely to calculate values from state.

</details>

**2. When does React run an effect's cleanup?**

<details>
<summary>Show answer</summary>

Before rerunning that effect with changed dependencies and when the component unmounts. Development Strict Mode may also run an extra setup and cleanup cycle.

</details>

**3. Why is the task app rendered only in the browser in this example?**

<details>
<summary>Show answer</summary>

Its state initializer reads browser storage, which is unavailable during server rendering. The dynamic wrapper disables server rendering for that component.

</details>

### 🏋️ Exercise

Save the **filter** to localStorage too, so it's remembered after refresh. *Hint:* a second storage key, a lazy initializer, and one more effect.

---

## Step 6 — `useReducer` and custom hooks

### 🎯 Goal

Move all task logic out of the component into a reusable `useTasks()` hook, powered by a **reducer**. The app looks and behaves exactly the same; the code is just cleaner.

### 📖 Concepts

**`useReducer`** is an alternative to `useState` for state with many kinds of updates:

```tsx
const [state, dispatch] = useReducer(reducer, initialArg, init?);
dispatch({ type: "added", id: crypto.randomUUID(), title: "Buy milk" });
```

- The **reducer** is a **pure function** `(state, action) => newState`. No side effects, no mutation, same input gives the same output.
- **Actions** describe *what happened* (`"added"`, `"toggled"`), not *how* to change state.
- Benefits: all update logic is in one place, easy to test without React, and readable.

**Custom hooks**: functions whose name starts with **`use`** and that call other hooks. They let you **reuse stateful logic** (not state itself: each call gets its own state).

**Rules of Hooks:**
1. Only call hooks at the **top level**, never inside `if`, loops, or nested functions.
2. Only call hooks from **React components or other hooks**.

React relies on hooks being called in the **same order** every render.

### 🛠 Build it

**Plan for this step:** Clean up the code without changing what the app does (this is called **refactoring**). All the ways tasks can change move into one **reducer** function, and the task state plus its effects move into a custom hook, `useTasks()`. `TaskApp` becomes much shorter.

**Practice first:**
1. Describe the actions for adding, toggling, deleting, and replacing tasks.
2. Write a pure reducer that returns the new task list for each action. Generate new IDs before dispatching, not inside the reducer.
3. Move task state and storage synchronization into a custom hook.
4. Replace the component's task management with the hook; keep filtering and the title there.
5. Recheck all behaviors from Steps 3 through 5.

<details>
<summary>Hint 1: actions</summary>

Each action describes what happened and carries the data the reducer needs. An added action can carry the already-generated ID and title.

</details>

<details>
<summary>Hint 2: hook responsibilities</summary>

The hook can return convenient add, toggle, and delete functions while keeping dispatch and storage effects inside.

</details>

**1. Create** `lib/tasks-reducer.ts`

**What we'll do:** Write a pure function that takes the current tasks and an **action** (a description of what happened) and returns the new tasks. All four kinds of change are in one place.

<details>
<summary>Show solution: lib/tasks-reducer.ts</summary>

```ts
import type { Task } from "./types";

// Every action has a `type` saying what happened, plus the data it needs.
// The `|` means "one of these shapes".
export type TaskAction =
  | { type: "added"; id: string; title: string }
  | { type: "toggled"; id: string }
  | { type: "deleted"; id: string }
  | { type: "replaced"; tasks: Task[] };

// A reducer: (current state, action) => new state.
// It must be "pure": no side effects, no changing the old array, always return a new value.
export function tasksReducer(tasks: Task[], action: TaskAction): Task[] {
  switch (action.type) {
    case "added":
      return [...tasks, { id: action.id, title: action.title, done: false }];
    case "toggled":
      return tasks.map((task) =>
        task.id === action.id ? { ...task, done: !task.done } : task,
      );
    case "deleted":
      return tasks.filter((task) => task.id !== action.id);
    case "replaced":
      // Swap in a whole new list (used when another tab changes the tasks).
      return action.tasks;
  }
}
```

</details>

**2. Create** `hooks/useTasks.ts`

**What we'll do:** Create a `hooks` folder at the project root. In it, write a custom hook that owns the task state (using `useReducer`), saves to localStorage, syncs with other tabs, and returns the tasks plus simple functions. Any component can now call `useTasks()`.

<details>
<summary>Show solution: hooks/useTasks.ts</summary>

```ts
"use client";

import { useEffect, useReducer } from "react";
import { loadTasks, saveTasks, STORAGE_KEY } from "@/lib/storage";
import { tasksReducer } from "@/lib/tasks-reducer";

// A custom hook is a function whose name starts with "use" and that calls other hooks.
export function useTasks() {
  // useReducer(reducer, initialArg, init) returns the state and a `dispatch` function.
  // The 3rd argument is a lazy initializer, just like useState(loadTasks).
  const [tasks, dispatch] = useReducer(tasksReducer, undefined, loadTasks);

  // Save whenever tasks change (moved here from TaskApp).
  useEffect(() => {
    saveTasks(tasks);
  }, [tasks]);

  // Sync with other tabs (moved here from TaskApp).
  useEffect(() => {
    function handleStorage(event: StorageEvent) {
      if (event.key === STORAGE_KEY) {
        dispatch({ type: "replaced", tasks: loadTasks() });
      }
    }
    window.addEventListener("storage", handleStorage);
    return () => window.removeEventListener("storage", handleStorage);
  }, []);

  // Components get simple functions, so they don't need to know about actions.
  // dispatch(action) sends the action to the reducer, and React re-renders with the result.
  return {
    tasks,
    // Generate the ID before dispatch so the reducer stays pure.
    addTask: (title: string) => dispatch({ type: "added", id: crypto.randomUUID(), title }),
    toggleTask: (id: string) => dispatch({ type: "toggled", id }),
    deleteTask: (id: string) => dispatch({ type: "deleted", id }),
  };
}
```

</details>

**3. Replace** `components/TaskApp.tsx`

**What we'll do:** Replace all the old task logic with one line: `useTasks()`. The component now focuses only on the UI: filtering, the tab title, and rendering.

<details>
<summary>Show solution: components/TaskApp.tsx</summary>

```tsx
"use client";

import { useEffect, useState } from "react";
import AddTaskForm from "@/components/AddTaskForm";
import FilterBar from "@/components/FilterBar";
import TaskItem from "@/components/TaskItem";
import { useTasks } from "@/hooks/useTasks";
import type { Filter } from "@/lib/types";

export default function TaskApp() {
  // Everything about tasks now comes from the custom hook.
  const { tasks, addTask, toggleTask, deleteTask } = useTasks();
  // The filter is only used by this component, so its state stays here.
  const [filter, setFilter] = useState<Filter>("all");

  const visibleTasks = tasks.filter((task) => {
    if (filter === "active") return !task.done;
    if (filter === "done") return task.done;
    return true;
  });
  const remaining = tasks.filter((task) => !task.done).length;

  useEffect(() => {
    document.title = `(${remaining}) Task Manager`;
  }, [remaining]);

  return (
    <div>
      <AddTaskForm onAdd={addTask} />
      <FilterBar current={filter} onChange={setFilter} />

      {visibleTasks.length === 0 ? (
        <p className="text-gray-500">Nothing to show here.</p>
      ) : (
        <ul className="space-y-2">
          {visibleTasks.map((task) => (
            <TaskItem
              key={task.id}
              task={task}
              onToggle={toggleTask}
              onDelete={deleteTask}
            />
          ))}
        </ul>
      )}

      <p className="mt-4 text-sm text-gray-500">
        {remaining} {remaining === 1 ? "task" : "tasks"} left
      </p>
    </div>
  );
}
```

</details>

### ✅ Check it works

Everything from Steps 3–5 still works: adding, toggling, deleting, filtering, persistence, and tab sync. **Refactoring means the behavior stays the same.**

### ⚠️ Common mistakes

- Mutating inside the reducer (`tasks.push(...)`). Reducers must return new values.
- Side effects inside the reducer (calling `localStorage` or `fetch`). Keep those in effects or event handlers.
- Naming a hook without `use` (`getTasks()`). The lint rules and React won't treat it as a hook.
- Calling a hook conditionally: `if (x) useTasks()` ❌.
- Forgetting a `case`. TypeScript helps here: because `TaskAction` is a union, `action.title` only exists in the `"added"` case.

### ❓ Q&A

**Q: When should I use `useReducer` instead of `useState`?**
A: Use `useState` for simple, independent values (a string, a boolean). Use `useReducer` when there are **many ways to update** the same state, when updates depend on each other, or when you want to **test** the logic separately. Both are equally "correct".

**Q: Why must reducers be pure?**
A: React may call them more than once (for example in Strict Mode) and expects the same result every time. Pure functions are predictable and easy to test: `tasksReducer([], { type: "added", id: "1", title: "x" })` needs no React at all. Generate random IDs before dispatching so the reducer gives the same result for the same inputs.

**Q: If two components call `useTasks()`, do they share the same tasks?**
A: **No.** Each call has its **own** state. Custom hooks share *logic*, not *state*. (Here both would load from the same localStorage, but in-memory updates aren't shared. To share state, use Context (Step 7) or a store library.)

**Q: Why do hooks have to be called in the same order?**
A: React stores hook values in a list per component and matches them by **call order**. If a hook is skipped on one render, every later hook would read the wrong value.

**Q: What is `TaskAction` in TypeScript?**
A: A **discriminated union**: several object shapes that share a `type` field. Checking `action.type` narrows the type, so TypeScript knows which other fields exist.

**Q: What is a "dispatch"?**
A: The function that sends an action to the reducer. React calls `reducer(currentState, action)` and re-renders with the result. `dispatch` is stable (the same function every render).

### Interview practice

**1. What does a reducer do?**

<details>
<summary>Show answer</summary>

It is a pure function that receives current state and an action and returns the next state without mutating its inputs.

</details>

**2. Why generate an ID before dispatch rather than inside the reducer?**

<details>
<summary>Show answer</summary>

Generating a random ID in the reducer would produce different results for the same inputs. Generate it in the event path and include it in the action.

</details>

**3. Do two calls to the same custom hook share state?**

<details>
<summary>Show answer</summary>

No. They share logic, but each call has its own state unless they use an explicitly shared store or context.

</details>

### 🏋️ Exercise

Add an `"edited"` action (`{ type: "edited"; id: string; title: string }`) and an `editTask(id, title)` function in the hook. You'll use it in the next exercise.

---

## Step 7 — Context (`useContext`) for a theme

### 🎯 Goal

Add a light/dark **theme toggle** that any component can read without passing props through every level.

### 📖 Concepts

**Prop drilling**: passing a prop through many components that don't use it, just to reach a deep child. It's tedious and fragile.

**Context** lets a parent provide a value that **any descendant** can read directly:

```tsx
const ThemeContext = createContext<Value | null>(null);    // 1. create
<ThemeContext value={...}>{children}</ThemeContext>         // 2. provide (React 19 syntax)
const value = useContext(ThemeContext);                     // 3. consume (any depth)
```

When the provided value changes, **every component that reads it re-renders**.

A common pattern is to wrap `useContext` in a custom hook (`useTheme()`) that throws a clear error if used outside the provider.

**Server and client composition**: `layout.tsx` is a Server Component, but it can render the `ThemeProvider` Client Component and pass Server Components into it as `children`. Those children **stay Server Components**.

### 🛠 Build it

**Plan for this step:** Add a light/dark theme. You'll create a **Context** that holds the theme and a toggle function, wrap the app in its provider in the layout, and add a toggle button that reads the context. Then you'll add `dark:` styles to the existing components.

**Practice first:**
1. Configure Tailwind's dark variant to respond to a dark class.
2. Create a theme context, a provider that owns the theme, and a hook for consuming it.
3. Build a toggle that reads the context and wrap the app with the provider.
4. Add dark styles to the task item, form, and filter bar.
5. Toggle both ways and check what happens after refresh.

<details>
<summary>Hint 1: shared state</summary>

The provider stores the theme and shares both the current value and a toggle function with descendants.

</details>

<details>
<summary>Hint 2: theme styles</summary>

Place the dark class on an ancestor of the styled components; the custom Tailwind variant can then apply dark styles to descendants.

</details>

**1. Replace** `app/globals.css`

**What we'll do:** Tell Tailwind that `dark:` classes should apply when a parent element has the `dark` class. By default, Tailwind follows the operating system's setting instead, and we want a button to control it.

<details>
<summary>Show solution: app/globals.css</summary>

```css
/* Load Tailwind CSS. */
@import "tailwindcss";

/* Make `dark:` classes apply when a parent element has the "dark" class. */
@custom-variant dark (&:where(.dark, .dark *));
```

</details>

**2. Create** `context/ThemeContext.tsx`

**What we'll do:** Create a `context` folder at the project root. This file contains three things: the context itself, a `ThemeProvider` component that stores the theme in state and shares it, and a `useTheme()` hook for reading it safely.

<details>
<summary>Show solution: context/ThemeContext.tsx</summary>

```tsx
// Context and state only work in Client Components.
"use client";

import { createContext, useContext, useState } from "react";

type Theme = "light" | "dark";

// What the context shares: the current theme and a function to switch it.
type ThemeContextValue = {
  theme: Theme;
  toggleTheme: () => void;
};

// 1. Create the context. `null` is the default, used if there's no provider above.
const ThemeContext = createContext<ThemeContextValue | null>(null);

// 2. The provider: holds the state and shares it with every component inside it.
export function ThemeProvider({ children }: { children: React.ReactNode }) {
  const [theme, setTheme] = useState<Theme>("light");

  function toggleTheme() {
    setTheme((prev) => (prev === "light" ? "dark" : "light"));
  }

  return (
    // In React 19, the context itself works as the provider.
    // Everything inside can read `value` with useContext.
    <ThemeContext value={{ theme, toggleTheme }}>
      {/* Add the "dark" class so Tailwind's dark: styles turn on. */}
      <div className={theme === "dark" ? "dark" : ""}>
        {/* The page background and text color moved here from <body>.
            dark:bg-gray-900 → near-black background, but ONLY in dark mode
            dark:text-gray-100 → near-white text, but ONLY in dark mode
            Pattern: normal class for light mode + dark: version for dark mode. */}
        <div className="min-h-screen bg-gray-50 text-gray-900 dark:bg-gray-900 dark:text-gray-100">
          {children}
        </div>
      </div>
    </ThemeContext>
  );
}

// 3. A custom hook for reading the context.
export function useTheme() {
  const context = useContext(ThemeContext);
  // If there's no provider above, show a clear error instead of a confusing crash.
  if (!context) {
    throw new Error("useTheme must be used inside <ThemeProvider>");
  }
  return context;
}
```

</details>

**3. Create** `components/ThemeToggle.tsx`

**What we'll do:** Make a button that reads the theme from context and switches it. It doesn't need any props.

<details>
<summary>Show solution: components/ThemeToggle.tsx</summary>

```tsx
"use client";

import { useTheme } from "@/context/ThemeContext";

export default function ThemeToggle() {
  // Read the shared values directly from context; no props needed.
  const { theme, toggleTheme } = useTheme();

  return (
    // border → thin border   dark:border-gray-600 → a softer gray border in dark mode
    <button
      onClick={toggleTheme}
      className="rounded-lg border px-3 py-1 text-sm dark:border-gray-600"
    >
      {/* Show the theme you'll switch TO. */}
      {theme === "light" ? "🌙 Dark" : "☀️ Light"}
    </button>
  );
}
```

</details>

**4. Replace** `app/layout.tsx`

**What we'll do:** Wrap everything in `ThemeProvider` so any component can use the theme, and show the toggle button at the top of every page.

<details>
<summary>Show solution: app/layout.tsx</summary>

```tsx
import type { Metadata } from "next";
import ThemeToggle from "@/components/ThemeToggle";
import { ThemeProvider } from "@/context/ThemeContext";
import "./globals.css";

export const metadata: Metadata = {
  title: "Task Manager",
  description: "Learning React step by step",
};

// The layout is still a Server Component. It can render Client Components
// (ThemeProvider, ThemeToggle), and the pages passed as `children` stay Server Components.
export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body>
        {/* Everything inside ThemeProvider can call useTheme(). */}
        <ThemeProvider>
          <main className="mx-auto max-w-xl p-6">
            <div className="mb-4 flex justify-end">
              <ThemeToggle />
            </div>
            {children}
          </main>
        </ThemeProvider>
      </body>
    </html>
  );
}
```

</details>

**5. Replace** `components/TaskItem.tsx`

**What we'll do:** Same as Step 4; only the `<li>` gets `dark:` classes so the card turns dark.

<details>
<summary>Show solution: components/TaskItem.tsx</summary>

```tsx
import type { Task } from "@/lib/types";

type TaskItemProps = {
  task: Task;
  onToggle: (id: string) => void;
  onDelete: (id: string) => void;
};

export default function TaskItem({ task, onToggle, onDelete }: TaskItemProps) {
  return (
    // dark:... classes apply only when a parent has the "dark" class.
    // dark:border-gray-700 → darker border   dark:bg-gray-800 → dark gray card
    <li className="flex items-center justify-between gap-2 rounded-lg border bg-white p-3 shadow-sm dark:border-gray-700 dark:bg-gray-800">
      <label className="flex flex-1 cursor-pointer items-center gap-2">
        <input
          type="checkbox"
          checked={task.done}
          onChange={() => onToggle(task.id)}
        />
        <span className={task.done ? "text-gray-400 line-through" : ""}>
          {task.title}
        </span>
      </label>
      <button
        onClick={() => onDelete(task.id)}
        className="text-sm text-red-600 hover:underline"
      >
        Delete
      </button>
    </li>
  );
}
```

</details>

**6. Replace** `components/AddTaskForm.tsx`

**What we'll do:** Same as Step 3; only the `<input>` gets `dark:` classes.

<details>
<summary>Show solution: components/AddTaskForm.tsx</summary>

```tsx
"use client";

import { useState } from "react";

type AddTaskFormProps = {
  onAdd: (title: string) => void;
};

export default function AddTaskForm({ onAdd }: AddTaskFormProps) {
  const [title, setTitle] = useState("");

  function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const trimmed = title.trim();
    if (!trimmed) return;
    onAdd(trimmed);
    setTitle("");
  }

  return (
    <form onSubmit={handleSubmit} className="mb-4 flex gap-2">
      {/* New: dark:border-gray-600 dark:bg-gray-800 */}
      <input
        value={title}
        onChange={(event) => setTitle(event.target.value)}
        placeholder="What needs to be done?"
        className="flex-1 rounded-lg border px-3 py-2 dark:border-gray-600 dark:bg-gray-800"
      />
      <button
        type="submit"
        disabled={!title.trim()}
        className="rounded-lg bg-blue-600 px-4 py-2 text-white disabled:opacity-50"
      >
        Add
      </button>
    </form>
  );
}
```

</details>

**7. Replace** `components/FilterBar.tsx`

**What we'll do:** Same as Step 4; only the unselected buttons get a `dark:` background.

<details>
<summary>Show solution: components/FilterBar.tsx</summary>

```tsx
import type { Filter } from "@/lib/types";

const FILTERS: Filter[] = ["all", "active", "done"];

type FilterBarProps = {
  current: Filter;
  onChange: (filter: Filter) => void;
};

export default function FilterBar({ current, onChange }: FilterBarProps) {
  return (
    <div className="mb-4 flex gap-2">
      {/* New: dark:bg-gray-700 on the unselected buttons. */}
      {FILTERS.map((filter) => (
        <button
          key={filter}
          onClick={() => onChange(filter)}
          className={`rounded-full px-3 py-1 text-sm capitalize ${
            current === filter ? "bg-blue-600 text-white" : "bg-gray-200 dark:bg-gray-700"
          }`}
        >
          {filter}
        </button>
      ))}
    </div>
  );
}
```

</details>

### ✅ Check it works

- Click **🌙 Dark**. The whole app turns dark, including task cards, the input, and filter buttons.
- Click **☀️ Light** to switch back.
- Refresh. The theme resets to light (that's the exercise).

### 🔍 How it works

```
RootLayout (Server)
└── ThemeProvider (Client)  ← owns `theme` state, provides { theme, toggleTheme }
    └── <main>
        ├── ThemeToggle (Client)  ← useTheme() reads context directly, with no props
        └── {children} = HomePage (still a Server Component!)
```

### ⚠️ Common mistakes

- Using `useContext` **outside** the provider, which returns the default (`null`). Our `useTheme()` throws a helpful error instead.
- Putting `createContext` in a Server Component file, which fails. Context only works in Client Components (`"use client"`).
- Using context for **everything**. Every consumer re-renders when the value changes, so use it for low-frequency, app-wide values (theme, current user, language), not rapidly changing data.

### ❓ Q&A

**Q: What problem does Context solve?**
A: **Prop drilling.** Without it, `theme` would have to pass through `layout → page → TaskApp → TaskItem` even though only the leaves need it.

**Q: Is Context a state management library?**
A: No. Context only **delivers** a value down the tree. The state still lives in `useState` or `useReducer` inside the provider. "Context + useReducer" is a common lightweight global-state pattern. Libraries like Zustand add performance features (subscribing to just a slice).

**Q: Why `<ThemeContext value={…}>` and not `<ThemeContext.Provider value={…}>`?**
A: React 19 lets you render the context itself as the provider. `.Provider` still works but is the older style, and you'll see it in older tutorials.

**Q: If `ThemeProvider` is a Client Component, does the whole app become client-side?**
A: **No.** Components passed as `children` are rendered by their *parent* (the Server Component layout), so they stay Server Components. A client boundary only affects components **imported** by the client file.

**Q: Why throw an error in `useTheme`?**
A: It turns a confusing bug ("cannot read property theme of null") into a clear message telling you exactly what's wrong.

**Q: When does a component re-render?**
A: When (1) its **state** changes, (2) its **parent** re-renders, or (3) a **context** it reads changes.

### Interview practice

**1. What does Context provide?**

<details>
<summary>Show answer</summary>

It makes a value available to descendants without passing it through every intermediate component. State still needs an owner, such as the provider.

</details>

**2. What happens when a context value changes?**

<details>
<summary>Show answer</summary>

Consumers of that context receive the new value and re-render. Split unrelated contexts when that helps limit unnecessary updates.

</details>

**3. Why can a Server Component be passed as children to a Client Component provider?**

<details>
<summary>Show answer</summary>

The server parent constructs those children and passes them into the client boundary; the provider does not import and convert their server modules.

</details>

### 🏋️ Exercise

1. Show the current theme name on the **About** page. *Hint:* `app/about/page.tsx` is a Server Component, so create a small Client Component (for example `CurrentTheme.tsx`) that calls `useTheme()`, and render it from the About page.
2. **Bonus:** add a third theme, `"system"`, that follows the operating system setting. *Hint:* `window.matchMedia("(prefers-color-scheme: dark)")`.

---

## Step 8 — Routing: pages, links, layouts, dynamic routes

### 🎯 Goal

Add a **nav bar**, an **About** page, and a **task detail** page at `/tasks/<id>`. Each task title becomes a link.

### 📖 Concepts

**File-based routing**: folders inside `app/` become URL segments, and `page.tsx` makes a segment publicly visitable:

| File | URL |
|---|---|
| `app/page.tsx` | `/` |
| `app/about/page.tsx` | `/about` |
| `app/tasks/[id]/page.tsx` | `/tasks/1`, `/tasks/abc`, … |

**Dynamic segments**: square brackets `[id]` match any value. The page receives it in `params`. In Next.js 15+, **`params` is a Promise**, so you must `await` it:

```tsx
export default async function Page({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
}
```

**`<Link>`**: use it instead of `<a>` for internal navigation. It switches pages **without a full reload** and **prefetches** pages in the background.

**Layouts**: `layout.tsx` wraps all pages below it and **stays mounted** while you navigate, so the nav bar and theme state persist.

**Special files**: `loading.tsx` shows instantly while a route segment loads (it's a Suspense boundary). You'll use more special files in Step 9.

**`usePathname()`**: a client hook that returns the current URL path, used to highlight the active link.

**Cache Components and `<Suspense>`**: with `cacheComponents: true`, Next.js **prerenders** as much as possible. Anything that depends on the **request URL** (like `await params` on a dynamic route, or `usePathname()` there) needs a `<Suspense>` fallback (or `loading.tsx`), so Next.js can show the static parts instantly and stream the rest. If you forget, the build tells you exactly what to wrap.

### 🛠 Build it

**Plan for this step:** Add more pages and navigation:
- a nav bar that highlights the current page
- an **About** page at `/about`
- a **detail page** for each task at `/tasks/<id>`, with each task title becoming a link

**Practice first:**
1. Build navigation links that highlight the current path, then place them and the theme toggle in a shared navigation bar.
2. Add the navigation bar to the layout and create an About page.
3. Build a task detail component that finds and toggles a task or shows a not-found message.
4. Create a browser-only detail wrapper, a dynamic route, and its loading fallback.
5. Link task titles to their detail pages and test navigation and the production build.

<details>
<summary>Hint 1: dynamic routes</summary>

The route folder uses square brackets around the parameter name, and the server page awaits its params before passing the ID onward.

</details>

<details>
<summary>Hint 2: client-only data</summary>

The task data is in browser storage. The detail component uses the same browser-only wrapper pattern as the task list.

</details>

**1. Create** `components/NavLinks.tsx`

**What we'll do:** Show the navigation links and highlight the one for the current page. Reading the current URL needs the browser, so this is a small Client Component.

<details>
<summary>Show solution: components/NavLinks.tsx</summary>

```tsx
"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

// `export type` lets NavBar reuse this type.
export type NavLink = { href: string; label: string };

export default function NavLinks({ links }: { links: NavLink[] }) {
  // The current URL path, e.g. "/" or "/about".
  const pathname = usePathname();

  return (
    <div className="flex gap-4">
      {/* <Link> navigates without a full page reload.
          The link for the current page is blue and bold.
          font-semibold → slightly less heavy than font-bold
          hover:text-gray-900 → darker text on mouse-over
          dark:hover:text-gray-100 → variants can be stacked: dark mode AND hover */}
      {links.map((link) => (
        <Link
          key={link.href}
          href={link.href}
          className={
            pathname === link.href
              ? "font-semibold text-blue-600"
              : "text-gray-500 hover:text-gray-900 dark:hover:text-gray-100"
          }
        >
          {link.label}
        </Link>
      ))}
    </div>
  );
}
```

</details>

**2. Create** `components/NavBar.tsx`

**What we'll do:** Build the nav bar as a Server Component. It shows `NavLinks` and the theme button. `NavLinks` reads the URL, so we wrap it in `<Suspense>` with plain links as a fallback. On dynamic pages, Next.js needs this so it can show the page instantly.

<details>
<summary>Show solution: components/NavBar.tsx</summary>

```tsx
import Link from "next/link";
import { Suspense } from "react";
import NavLinks, { type NavLink } from "@/components/NavLinks";
import ThemeToggle from "@/components/ThemeToggle";

// The pages in the nav bar. Add a line here to add a link.
const LINKS: NavLink[] = [
  { href: "/", label: "My Tasks" },
  { href: "/about", label: "About" },
];

export default function NavBar() {
  return (
    // border-b → a border on the bottom edge only (b = bottom; also t, l, r)
    // pb-3 → 12px padding at the bottom, so the line isn't touching the links
    // justify-between → links on the left, theme button on the right
    <nav className="mb-6 flex items-center justify-between border-b pb-3 dark:border-gray-700">
      {/* usePathname() reads the URL, so it needs a Suspense fallback on dynamic routes.
          The fallback is the same links without highlighting. */}
      <Suspense
        fallback={
          <div className="flex gap-4 text-gray-500">
            {LINKS.map((link) => (
              <Link key={link.href} href={link.href}>
                {link.label}
              </Link>
            ))}
          </div>
        }
      >
        <NavLinks links={LINKS} />
      </Suspense>
      <ThemeToggle />
    </nav>
  );
}
```

</details>

**3. Replace** `app/layout.tsx`

**What we'll do:** Replace the standalone toggle button with the new `NavBar`, which includes the toggle. Because it's in the layout, the nav bar appears on every page.

<details>
<summary>Show solution: app/layout.tsx</summary>

```tsx
import type { Metadata } from "next";
import NavBar from "@/components/NavBar";
import { ThemeProvider } from "@/context/ThemeContext";
import "./globals.css";

export const metadata: Metadata = {
  title: "Task Manager",
  description: "Learning React step by step",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body>
        <ThemeProvider>
          <main className="mx-auto max-w-xl p-6">
            {/* The layout stays on screen while you navigate, so the nav bar and theme persist. */}
            <NavBar />
            {children}
          </main>
        </ThemeProvider>
      </body>
    </html>
  );
}
```

</details>

**4. Create** `app/about/page.tsx`

**What we'll do:** Create a new page. The folder name `about` becomes the URL `/about`, and `page.tsx` is what it shows.

<details>
<summary>Show solution: app/about/page.tsx</summary>

```tsx
import type { Metadata } from "next";

// Each page can set its own browser tab title.
export const metadata: Metadata = {
  title: "About | Task Manager",
};

export default function AboutPage() {
  return (
    <div className="space-y-2">
      <h1 className="text-2xl font-bold">About</h1>
      <p>This Task Manager is built step by step to learn React with Next.js.</p>
    </div>
  );
}
```

</details>

**5. Create** `components/TaskDetail.tsx`

**What we'll do:** Show one task's details. The component receives the task `id`, finds the matching task with `useTasks()`, and lets you mark it done or not done. If no task matches, it shows "Task not found."

<details>
<summary>Show solution: components/TaskDetail.tsx</summary>

```tsx
"use client";

import Link from "next/link";
import { useTasks } from "@/hooks/useTasks";

export default function TaskDetail({ id }: { id: string }) {
  // Reuse the custom hook from Step 6 to read and update tasks.
  const { tasks, toggleTask } = useTasks();
  // find() returns the first matching task, or undefined if there isn't one.
  const task = tasks.find((t) => t.id === id);

  // Early return: if no task matches, show a message and stop here.
  if (!task) {
    return (
      <div className="space-y-2">
        <p>Task not found.</p>
        <Link href="/" className="text-blue-600 hover:underline">
          ← Back to tasks
        </Link>
      </div>
    );
  }

  return (
    // space-y-4 → 16px of vertical space between each child
    <div className="space-y-4">
      <h1 className="text-2xl font-bold">{task.title}</h1>
      <p>
        Status: <strong>{task.done ? "Done ✅" : "Not done yet"}</strong>
      </p>
      <button
        onClick={() => toggleTask(task.id)}
        className="rounded-lg bg-blue-600 px-4 py-2 text-white"
      >
        Mark as {task.done ? "not done" : "done"}
      </button>
      <p>
        <Link href="/" className="text-blue-600 hover:underline">
          ← Back to tasks
        </Link>
      </p>
    </div>
  );
}
```

</details>

**6. Create** `components/ClientTaskDetail.tsx`

**What we'll do:** Same idea as `ClientTaskApp` in Step 5. `TaskDetail` reads localStorage, so it must render only in the browser.

<details>
<summary>Show solution: components/ClientTaskDetail.tsx</summary>

```tsx
"use client";

import dynamic from "next/dynamic";

// Render TaskDetail only in the browser, because it uses localStorage.
const ClientTaskDetail = dynamic(() => import("@/components/TaskDetail"), {
  ssr: false,
  loading: () => <p className="text-gray-500">Loading task…</p>,
});

export default ClientTaskDetail;
```

</details>

**7. Create** `app/tasks/[id]/page.tsx`

**What we'll do:** Create a **dynamic route**. The folder is literally named `[id]`, with square brackets, so it matches any value: `/tasks/1`, `/tasks/abc`, and so on. The page reads the `id` from the URL and passes it to `ClientTaskDetail`.

<details>
<summary>Show solution: app/tasks/[id]/page.tsx</summary>

```tsx
import ClientTaskDetail from "@/components/ClientTaskDetail";

// `async` lets us use `await` inside this Server Component.
export default async function TaskPage({
  params,
}: {
  // params holds the URL values. It's a Promise in Next.js 15+, so we must await it.
  params: Promise<{ id: string }>;
}) {
  // For /tasks/abc, id is "abc".
  const { id } = await params;
  return <ClientTaskDetail id={id} />;
}
```

</details>

**8. Create** `app/tasks/[id]/loading.tsx`

**What we'll do:** Add a loading screen for the detail page. `loading.tsx` is a special file name: Next.js shows it instantly while the page is getting ready. It's required here because the page waits for `params`.

<details>
<summary>Show solution: app/tasks/[id]/loading.tsx</summary>

```tsx
// Next.js shows this automatically while app/tasks/[id]/page.tsx is loading.
export default function Loading() {
  return <p className="text-gray-500">Loading task…</p>;
}
```

</details>

**9. Replace** `components/TaskItem.tsx`

**What we'll do:** Turn each task title into a link to its detail page.

<details>
<summary>Show solution: components/TaskItem.tsx</summary>

```tsx
import Link from "next/link";
import type { Task } from "@/lib/types";

type TaskItemProps = {
  task: Task;
  onToggle: (id: string) => void;
  onDelete: (id: string) => void;
};

export default function TaskItem({ task, onToggle, onDelete }: TaskItemProps) {
  return (
    <li className="flex items-center justify-between gap-2 rounded-lg border bg-white p-3 shadow-sm dark:border-gray-700 dark:bg-gray-800">
      <label className="flex flex-1 cursor-pointer items-center gap-2">
        <input
          type="checkbox"
          checked={task.done}
          onChange={() => onToggle(task.id)}
        />
        {/* The title is now a link. The backticks build the URL, e.g. /tasks/1. */}
        <Link
          href={`/tasks/${task.id}`}
          className={task.done ? "text-gray-400 line-through" : "hover:underline"}
        >
          {task.title}
        </Link>
      </label>
      <button
        onClick={() => onDelete(task.id)}
        className="text-sm text-red-600 hover:underline"
      >
        Delete
      </button>
    </li>
  );
}
```

</details>

`ThemeToggle.tsx` is unchanged. It's now rendered inside `NavBar` instead of directly in the layout.

### ✅ Check it works

- The nav bar shows **My Tasks** and **About**. The current page's link is blue and bold.
- Navigating between pages is instant (no white flash), and the **theme stays** because the layout doesn't re-mount.
- Click a task title to open `/tasks/<id>`, where you can mark it done or not done, then go back.
- Visit `/tasks/does-not-exist` to see "Task not found."
- Run `npm run build`. The output lists `/`, `/about`, and `/tasks/[id]`.

### ⚠️ Common mistakes

- Forgetting `await params`. In Next.js 15+, it's a Promise, so `params.id` is `undefined` (TypeScript will complain).
- Using `<a href="/about">` for internal links, which causes a full page reload and loses client state. Use `<Link>`.
- Importing `useRouter` from `next/router` (old Pages Router). In the App Router, it's **`next/navigation`**.
- A build error saying request data (like `params` or `usePathname()`) was accessed **outside of `<Suspense>`**: add `loading.tsx`, or wrap the part that reads request data in `<Suspense>`. The error message lists the fixes.

### ❓ Q&A

**Q: What's the difference between `page.tsx` and `layout.tsx`?**
A: `page.tsx` is the **unique content** of a route. `layout.tsx` is **shared UI** that wraps pages below it, persists across navigation, and doesn't re-render when you move between its child pages.

**Q: Why is `params` a Promise?**
A: So Next.js can start rendering the static parts of a page **before** the dynamic values are known, and stream the rest. Awaiting it marks exactly where the page depends on the request.

**Q: Why did we split `NavBar` (server) and `NavLinks` (client)?**
A: Only the active-link logic needs the browser (`usePathname`). Keeping `NavBar` on the server means less JavaScript, and lets us wrap only the URL-dependent part in `<Suspense>`. **Push `"use client"` as far down the tree as possible.**

**Q: What does `<Link>` prefetching do?**
A: When a link becomes visible, Next.js loads that page's code and static parts in the background, so the click feels instant.

**Q: How do I navigate in code (after a form submit, say)?**
A: In a Client Component, use `const router = useRouter()` from `next/navigation`, then `router.push("/about")`. On the server, use `redirect("/about")` from `next/navigation`.

**Q: What's `loading.tsx`?**
A: A special file that Next.js wraps around `page.tsx` as a `<Suspense>` fallback. It shows **instantly** while the page renders.

**Q: How do I make a nested layout?**
A: Add `layout.tsx` inside a folder, e.g. `app/tasks/layout.tsx`. It wraps only `/tasks/...` pages and sits **inside** the root layout.

**Q: Why does the detail page still need `ssr: false`?**
A: Tasks live in this browser's localStorage, which the server can't read. In Step 9 you'll see the server-side alternative: data the server *can* read.

### Interview practice

**1. How do pages and layouts differ in the App Router?**

<details>
<summary>Show answer</summary>

A page supplies route-specific content. A layout wraps routes beneath it and can persist across navigation between them.

</details>

**2. How is a task ID obtained from a dynamic route in this guide?**

<details>
<summary>Show answer</summary>

The route folder declares the ID as a dynamic segment; the server page awaits its params and reads the ID.

</details>

**3. Why use Next.js Link for internal navigation?**

<details>
<summary>Show answer</summary>

It supports client-side navigation and prefetching, allowing shared layouts to remain mounted between routes.

</details>

### 🏋️ Exercise

1. Add a **"Back"** link component you can reuse.
2. Add an **edit form** on the detail page that uses your `editTask` from the Step 6 exercise.
3. Add `app/not-found.tsx` with a friendly custom 404 page, then visit `/nonsense` to see it.

---

## Step 9 — Server Components, data fetching, Suspense, errors

### 🎯 Goal

Create a **Server Tasks** page that loads tasks **on the server** (from a fake database), shows a **skeleton** while loading, and shows a friendly **error UI** if loading fails.

### 📖 Concepts

**Async Server Components**: a Server Component can be an `async` function and simply `await` data. There's no `useEffect`, no `useState`, and no loading flags:

```tsx
export default async function List() {
  const tasks = await getTasks();   // runs on the server (DB, API, files, secrets OK)
  return <ul>{tasks.map(…)}</ul>;
}
```

**Streaming with `<Suspense>`**: wrap a slow component in `<Suspense fallback={…}>`. The page shell (heading, nav) is sent **immediately**, the fallback (skeleton) appears in its place, and the real content **streams in** when ready.

**`connection()`**: tells Next.js "wait for a real user request before running the code below". Use it for data that must be **fresh** on every request (instead of being prerendered at build time). It must be inside `<Suspense>`.

**`error.tsx`**: a special file that becomes an **error boundary** for its route segment. If anything below throws, this UI is shown instead of crashing the whole app. It must be a Client Component, and receives `error` plus a `retry()` function.

### 🛠 Build it

**Plan for this step:** Create a new `/server-tasks` page whose data comes from the **server** instead of localStorage. You'll make:
- a fake database
- an async Server Component that reads it
- a skeleton shown while loading
- an error screen for when loading fails
- a link in the nav bar

**Practice first:**
1. Create a fake server-side data source with a short delay.
2. Write an async server component that waits for a request, loads tasks, and renders them.
3. Make a skeleton and place the list inside a Suspense boundary on a new page.
4. Add a route error boundary and a navigation link.
5. Test loading, a deliberately triggered error, and the production build.

<details>
<summary>Hint 1: loading states</summary>

Put the slow component inside Suspense; place the heading outside so the shell can render independently.

</details>

<details>
<summary>Hint 2: errors</summary>

The route's error boundary is a Client Component. It receives the error and a way to retry the segment.

</details>

**1. Create** `lib/db.ts`

**What we'll do:** Make a pretend database that lives in the server's memory. `getServerTasks()` waits 1 second, like a real database would, so you can see the loading state.

<details>
<summary>Show solution: lib/db.ts</summary>

```ts
import type { Task } from "./types";

// A fake in-memory "database" that only exists on the server.
// Stored on globalThis so it survives hot reloads in development.
const globalForDb = globalThis as unknown as { serverTasks?: Task[] };

// `??=` means "use the existing list if there is one; otherwise create this one".
const serverTasks = (globalForDb.serverTasks ??= [
  { id: "s1", title: "Read the Next.js docs", done: false },
  { id: "s2", title: "Understand Server Components", done: false },
  { id: "s3", title: "Practice Suspense", done: true },
]);

// A helper that waits for `ms` milliseconds, to pretend the database is slow.
function delay(ms: number) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

// `async` functions return a Promise. Callers use `await` to get the result.
export async function getServerTasks(): Promise<Task[]> {
  await delay(1000);
  return [...serverTasks]; // return a copy, so callers can't change the "database"
}
```

</details>

**2. Create** `components/ServerTaskList.tsx`

**What we'll do:** Make an **async Server Component** (no `"use client"`). It awaits the data directly, with no `useState` and no `useEffect`, then renders the list.

<details>
<summary>Show solution: components/ServerTaskList.tsx</summary>

```tsx
import { connection } from "next/server";
import { getServerTasks } from "@/lib/db";

// Server Components can be async and await data directly.
export default async function ServerTaskList() {
  // Wait for a real request: always read fresh data, never at build time.
  await connection();
  // This runs on the server, so it could safely use a real database or secret keys.
  const tasks = await getServerTasks();

  return (
    <ul className="space-y-2">
      {tasks.map((task) => (
        <li
          key={task.id}
          className="rounded-lg border bg-white p-3 shadow-sm dark:border-gray-700 dark:bg-gray-800"
        >
          <span className={task.done ? "text-gray-400 line-through" : ""}>
            {task.title}
          </span>
        </li>
      ))}
    </ul>
  );
}
```

</details>

**3. Create** `components/TaskListSkeleton.tsx`

**What we'll do:** Make a "skeleton": three gray pulsing bars that look like the list, shown while the real data loads.

<details>
<summary>Show solution: components/TaskListSkeleton.tsx</summary>

```tsx
// A placeholder that looks like the list while the real data loads.
export default function TaskListSkeleton() {
  return (
    <ul className="space-y-2">
      {/* animate-pulse is a Tailwind class that makes the bars fade in and out.
          h-12 → fixed height of 48px, about the height of a real task card */}
      {[1, 2, 3].map((n) => (
        <li
          key={n}
          className="h-12 animate-pulse rounded-lg bg-gray-200 dark:bg-gray-700"
        />
      ))}
    </ul>
  );
}
```

</details>

**4. Create** `app/server-tasks/page.tsx`

**What we'll do:** Create the `/server-tasks` page. The heading shows immediately, and the slow list is wrapped in `<Suspense>`, so the skeleton shows until the data arrives.

<details>
<summary>Show solution: app/server-tasks/page.tsx</summary>

```tsx
import type { Metadata } from "next";
import { Suspense } from "react";
import ServerTaskList from "@/components/ServerTaskList";
import TaskListSkeleton from "@/components/TaskListSkeleton";

export const metadata: Metadata = {
  title: "Server Tasks | Task Manager",
};

export default function ServerTasksPage() {
  return (
    <div>
      {/* This part is shown right away. */}
      <h1 className="mb-1 text-2xl font-bold">Server Tasks</h1>
      <p className="mb-4 text-gray-500">
        These tasks are loaded on the server, not from localStorage.
      </p>

      {/* While ServerTaskList is waiting for data, show the skeleton.
          When the data is ready, the real list replaces it. */}
      <Suspense fallback={<TaskListSkeleton />}>
        <ServerTaskList />
      </Suspense>
    </div>
  );
}
```

</details>

**5. Create** `app/server-tasks/error.tsx`

**What we'll do:** Add an error screen. `error.tsx` is a special file name: if anything on this page throws an error, Next.js shows this component instead of crashing the whole app. The **Try again** button reloads the page's data.

<details>
<summary>Show solution: app/server-tasks/error.tsx</summary>

```tsx
"use client"; // Error boundaries must be Client Components

export default function ServerTasksError({
  error,
  retry,
}: {
  error: unknown; // whatever was thrown
  retry: () => void; // call this to load the page again
}) {
  // `error` could be anything, so check that it's an Error before reading .message.
  const message = error instanceof Error ? error.message : "Unknown error";

  return (
    // A red "alert box": border-red-300 → light red border, bg-red-50 → very light
    // red background, text-red-800 → dark red text. Same color family, different shades.
    <div className="space-y-2 rounded-lg border border-red-300 bg-red-50 p-4 text-red-800">
      <h2 className="font-semibold">Could not load server tasks</h2>
      <p className="text-sm">{message}</p>
      <button
        onClick={() => retry()}
        className="rounded bg-red-600 px-3 py-1 text-white"
      >
        Try again
      </button>
    </div>
  );
}
```

</details>

**6. Replace** `components/NavBar.tsx`

**What we'll do:** Add a "Server Tasks" link to the `LINKS` list. Nothing else changes.

<details>
<summary>Show solution: components/NavBar.tsx</summary>

```tsx
import Link from "next/link";
import { Suspense } from "react";
import NavLinks, { type NavLink } from "@/components/NavLinks";
import ThemeToggle from "@/components/ThemeToggle";

const LINKS: NavLink[] = [
  { href: "/", label: "My Tasks" },
  { href: "/server-tasks", label: "Server Tasks" }, // new
  { href: "/about", label: "About" },
];

export default function NavBar() {
  return (
    <nav className="mb-6 flex items-center justify-between border-b pb-3 dark:border-gray-700">
      {/* usePathname() reads the URL, so it needs a Suspense fallback on dynamic routes. */}
      <Suspense
        fallback={
          <div className="flex gap-4 text-gray-500">
            {LINKS.map((link) => (
              <Link key={link.href} href={link.href}>
                {link.label}
              </Link>
            ))}
          </div>
        }
      >
        <NavLinks links={LINKS} />
      </Suspense>
      <ThemeToggle />
    </nav>
  );
}
```

</details>

### ✅ Check it works

- Click **Server Tasks**. The heading appears **immediately**, then gray pulsing skeleton bars, then the three tasks about 1 second later.
- **View page source** (right-click → View Page Source) on `/server-tasks`. The task titles are in the HTML (server-rendered), unlike the localStorage tasks on `/`.
- **Test the error UI:** in `lib/db.ts`, add `throw new Error("Database is offline");` right after `await delay(1000);` inside `getServerTasks`. Reload to see the red error box. Remove the line and click **Try again**.
- Run `npm run build`. `/server-tasks` is marked **◐ Partial Prerender**: the static shell is prerendered, and the list is streamed per request.

### 🔍 How streaming works

```
Request /server-tasks
 │
 ├─▶ immediately sent:  nav + "Server Tasks" heading + <TaskListSkeleton/>   (static shell)
 │
 └─▶ ~1s later streamed: <ServerTaskList/> HTML replaces the skeleton
```

### ⚠️ Common mistakes

- Adding `"use client"` to an `async` component. Client Components **can't be async**.
- Using `useEffect` + `fetch` for data the server could load directly. That's slower (it waits for JS, then makes another round trip).
- Missing `<Suspense>` around request-time data. The build error tells you to add it.
- Forgetting `"use client"` in `error.tsx`.
- Importing server-only code (database, secrets) into a Client Component. It would be bundled for the browser. Keep it in Server Components and Server Actions.

### ❓ Q&A

**Q: Why fetch data in Server Components instead of `useEffect`?**
A: (1) **Faster**: data loads during the first request, with no "load JS → then fetch" waterfall. (2) **Safer**: database credentials and API keys never reach the browser. (3) **Smaller**: the data-fetching code isn't shipped as JavaScript. (4) **SEO**: the content is in the HTML.

**Q: What does `<Suspense>` actually do?**
A: It defines a **loading boundary**. While any child is still waiting, React shows the `fallback`. When the child is ready, React swaps it in. With streaming, the server sends the fallback first and the real HTML later, in the same response.

**Q: `loading.tsx` vs. `<Suspense>`, which should I use?**
A: `loading.tsx` wraps the **whole page** automatically. `<Suspense>` lets you choose **exactly which part** waits, so the rest of the page shows immediately. Prefer `<Suspense>` close to the slow data. Use `loading.tsx` as a simple page-level fallback.

**Q: What does `connection()` do, and why do we need it here?**
A: Our fake DB is just memory, so Next.js could otherwise run it **once at build time** and serve that stale result forever. `await connection()` says "this needs a real request", so the list is always fresh. With a real `fetch()` or database driver, you either cache it (with the `"use cache"` directive) or stream it fresh inside `<Suspense>`.

**Q: What does the error boundary catch?**
A: Errors thrown while **rendering** components below it (including in Server Components and while awaiting data). It does **not** catch errors inside event handlers. Handle those with `try/catch`.

**Q: In production, the error message says "Minified React error…" instead of "Database is offline". Why?**
A: For **security**, Next.js hides the real message of errors thrown in Server Components in production (it could leak secrets). You see the real message in development. Log the details on the server instead.

**Q: `retry()` vs. `reset()` in `error.tsx`?**
A: `retry()` (current) **re-fetches and re-renders** the segment, which is what you usually want. Older tutorials use `reset()`, which only re-renders without fetching again. It still exists for special cases.

**Q: Why store the fake DB on `globalThis`?**
A: In development, hot reload re-runs modules, which would reset a normal module variable. `globalThis` survives reloads. (A real database doesn't have this problem.)

**Q: What are Partial Prerendering (◐) and the "static shell"?**
A: Next.js prerenders everything it can (nav, heading, skeleton) into static HTML at build time. That's the **shell**, served instantly. Only the parts inside `<Suspense>` that need request-time data are rendered per request and streamed in.

### Interview practice

**1. Why fetch data in a Server Component?**

<details>
<summary>Show answer</summary>

It can access server-only services directly and begin loading during server rendering, without shipping the data-access code to the browser.

</details>

**2. What does Suspense contribute to streaming?**

<details>
<summary>Show answer</summary>

It defines a boundary with a fallback, allowing the surrounding UI to be sent while the slow content is still being prepared.

</details>

**3. What kinds of errors does a route error boundary not catch?**

<details>
<summary>Show answer</summary>

It does not catch ordinary event-handler errors or arbitrary asynchronous callbacks outside rendering; handle those in the relevant code.

</details>

### 🏋️ Exercise

Create a second slow component, e.g. a "Server stats" box that `await`s a 2-second delay and shows the count of server tasks. Wrap it in **its own** `<Suspense>`. Notice the list (1 s) and the stats (2 s) appear **independently**.

---

## Step 10 — Server Actions and form hooks

### 🎯 Goal

Let users **add, complete, and delete** server tasks. The code runs on the server, with **validation**, **pending states**, and **no API routes**.

### 📖 Concepts

**Server Actions** (Server Functions) are `async` functions marked with `"use server"` that run **on the server** but can be called from your components, often via a form's `action`:

```tsx
// actions.ts
"use server";
export async function createTask(formData: FormData) { /* runs on the server */ }

// component
<form action={createTask}>…</form>
```

Next.js creates a secure endpoint behind the scenes, so there's no `fetch` or API route to write.

**`refresh()`** (from `next/cache`): after changing data, re-renders the current page so the UI shows the new data.

**`useActionState`** (React 19): wraps an action to keep its **last result** (like validation errors):

```tsx
const [state, formAction, isPending] = useActionState(action, initialState);
// the action receives (previousState, formData) and returns the new state
```

**`useFormStatus`** (React DOM): lets a component **inside a `<form>`** know if that form is submitting (`pending`). It's perfect for a reusable submit button.

**`.bind(null, id)`**: creates a new function with the first argument pre-filled, so a form can call `deleteTask(id)`.

**Progressive enhancement**: forms with Server Actions **work even before JavaScript loads**.

### 🛠 Build it

**Plan for this step:** Let users add, complete, and delete server tasks using **Server Actions**. You'll:
1. Add functions that change the fake database.
2. Create the Server Actions that call them.
3. Build a form with server-side validation and a loading button.
4. Add Done/Undo and Delete buttons to the server list.
5. Put the form on the page.

**Practice first:**
1. Add server-side functions to create, toggle, and delete tasks in the fake data store.
2. Create server actions that validate input, call those functions, and refresh the view.
3. Build an add form that displays validation errors and a pending submit state.
4. Connect toggle and delete forms to each server task, then add the form to the page.
5. Test invalid and valid submissions, pending feedback, toggling, deletion, and refresh.

<details>
<summary>Hint 1: form results</summary>

The form-state hook stores the action's returned validation result. The action receives the previous state and submitted form data.

</details>

<details>
<summary>Hint 2: pending state and task IDs</summary>

The form-status hook reads a parent form, so use it in a child component. Bind a task ID to each task-specific action.

</details>

**1. Replace** `lib/db.ts`

**What we'll do:** Keep everything from Step 9 and add three functions at the end that add, toggle, and delete tasks in the fake database.

<details>
<summary>Show solution: lib/db.ts</summary>

```ts
import type { Task } from "./types";

// A fake in-memory "database" that only exists on the server.
// Stored on globalThis so it survives hot reloads in development.
const globalForDb = globalThis as unknown as { serverTasks?: Task[] };

const serverTasks = (globalForDb.serverTasks ??= [
  { id: "s1", title: "Read the Next.js docs", done: false },
  { id: "s2", title: "Understand Server Components", done: false },
  { id: "s3", title: "Practice Suspense", done: true },
]);

function delay(ms: number) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

export async function getServerTasks(): Promise<Task[]> {
  await delay(1000);
  return [...serverTasks];
}

// New: these change the "database" directly. That's fine here because this is
// pretend database storage on the server, not React state.
export async function addServerTask(title: string) {
  await delay(500);
  serverTasks.push({ id: crypto.randomUUID(), title, done: false });
}

export async function toggleServerTask(id: string) {
  await delay(300);
  const task = serverTasks.find((t) => t.id === id);
  if (task) task.done = !task.done;
}

export async function deleteServerTask(id: string) {
  await delay(300);
  // findIndex returns -1 if no task matches.
  const index = serverTasks.findIndex((t) => t.id === id);
  if (index !== -1) serverTasks.splice(index, 1); // remove 1 item at that position
}
```

</details>

**2. Create** `app/server-tasks/actions.ts`

**What we'll do:** Create the Server Actions: functions that run on the server but can be called from forms in the browser. `createTask` checks the title and returns an error message if it's too short. After each change, `refresh()` reloads the page's data so the list updates.

<details>
<summary>Show solution: app/server-tasks/actions.ts</summary>

```ts
// Every function exported from this file is a Server Action: it always runs on the server.
"use server";

import { refresh } from "next/cache";
import { addServerTask, deleteServerTask, toggleServerTask } from "@/lib/db";

// What createTask returns to the form: an error message, or null if all went well.
export type FormState = {
  error: string | null;
};

// Used with useActionState, so it receives (previous state, form data).
export async function createTask(
  _prevState: FormState, // not used here; the underscore says "intentionally unused"
  formData: FormData,
): Promise<FormState> {
  // Read the input with name="title". `?? ""` uses an empty string if it's missing.
  const title = String(formData.get("title") ?? "").trim();

  // Always validate on the server: anyone can call a Server Action.
  if (title.length < 3) {
    return { error: "Title must be at least 3 characters." };
  }

  await addServerTask(title);
  refresh(); // re-render the page with the new data
  return { error: null };
}

export async function toggleTask(id: string) {
  await toggleServerTask(id);
  refresh();
}

export async function deleteTask(id: string) {
  await deleteServerTask(id);
  refresh();
}
```

</details>

**3. Create** `components/ServerAddTaskForm.tsx`

**What we'll do:** Build the "add task" form. `useActionState` connects the form to `createTask` and keeps the last result, so we can show the error message. A separate `SubmitButton` uses `useFormStatus` to show "Adding…" while the server is working.

<details>
<summary>Show solution: components/ServerAddTaskForm.tsx</summary>

```tsx
"use client";

import { useActionState } from "react";
import { useFormStatus } from "react-dom";
import { createTask, type FormState } from "@/app/server-tasks/actions";

// The state before the form has ever been submitted.
const initialState: FormState = { error: null };

// A separate component, because useFormStatus only works INSIDE a <form>.
function SubmitButton() {
  // Reads the status of the parent <form>. `pending` is true while the action runs.
  const { pending } = useFormStatus();

  return (
    <button
      type="submit"
      disabled={pending}
      className="rounded-lg bg-blue-600 px-4 py-2 text-white disabled:opacity-50"
    >
      {pending ? "Adding…" : "Add"}
    </button>
  );
}

export default function ServerAddTaskForm() {
  // state = the last value returned by createTask (starts as initialState).
  // formAction = what we give to <form action>. It calls createTask for us.
  const [state, formAction] = useActionState(createTask, initialState);

  return (
    // No onSubmit or preventDefault needed: React handles the submission.
    <form action={formAction} className="mb-4 space-y-2">
      <div className="flex gap-2">
        {/* No useState: the action reads the value from FormData using name="title". */}
        <input
          name="title"
          placeholder="Add a task on the server"
          className="flex-1 rounded-lg border px-3 py-2 dark:border-gray-600 dark:bg-gray-800"
        />
        <SubmitButton />
      </div>
      {/* Show the error returned by the server, if there is one.
          text-sm text-red-600 → small red text, a common style for form errors */}
      {state.error && (
        <p role="alert" className="text-sm text-red-600">
          {state.error}
        </p>
      )}
    </form>
  );
}
```

</details>

**4. Replace** `components/ServerTaskList.tsx`

**What we'll do:** Add **Done/Undo** and **Delete** buttons to each server task. Each button sits in a tiny form whose action is a Server Action. It's still a Server Component, with no `"use client"`.

<details>
<summary>Show solution: components/ServerTaskList.tsx</summary>

```tsx
import { connection } from "next/server";
import { deleteTask, toggleTask } from "@/app/server-tasks/actions";
import { getServerTasks } from "@/lib/db";

export default async function ServerTaskList() {
  // Wait for a real request: always read fresh data, never at build time.
  await connection();
  const tasks = await getServerTasks();

  if (tasks.length === 0) {
    return <p className="text-gray-500">No server tasks yet.</p>;
  }

  return (
    <ul className="space-y-2">
      {tasks.map((task) => (
        <li
          key={task.id}
          className="flex items-center justify-between gap-2 rounded-lg border bg-white p-3 shadow-sm dark:border-gray-700 dark:bg-gray-800"
        >
          <span className={task.done ? "text-gray-400 line-through" : ""}>
            {task.title}
          </span>
          <div className="flex gap-3 text-sm">
            {/* .bind() pre-fills the first argument (the task id).
                Clicking the button submits the form, which runs the action on the server. */}
            <form action={toggleTask.bind(null, task.id)}>
              <button className="text-blue-600 hover:underline">
                {task.done ? "Undo" : "Done"}
              </button>
            </form>
            <form action={deleteTask.bind(null, task.id)}>
              <button className="text-red-600 hover:underline">Delete</button>
            </form>
          </div>
        </li>
      ))}
    </ul>
  );
}
```

</details>

**5. Replace** `app/server-tasks/page.tsx`

**What we'll do:** Put the new form above the list. The form is outside `<Suspense>`, so it appears right away while the list loads.

<details>
<summary>Show solution: app/server-tasks/page.tsx</summary>

```tsx
import type { Metadata } from "next";
import { Suspense } from "react";
import ServerAddTaskForm from "@/components/ServerAddTaskForm";
import ServerTaskList from "@/components/ServerTaskList";
import TaskListSkeleton from "@/components/TaskListSkeleton";

export const metadata: Metadata = {
  title: "Server Tasks | Task Manager",
};

export default function ServerTasksPage() {
  return (
    <div>
      <h1 className="mb-1 text-2xl font-bold">Server Tasks</h1>
      <p className="mb-4 text-gray-500">
        These tasks are loaded on the server, not from localStorage.
      </p>

      {/* New: the add form. It shows immediately, before the list loads. */}
      <ServerAddTaskForm />

      <Suspense fallback={<TaskListSkeleton />}>
        <ServerTaskList />
      </Suspense>
    </div>
  );
}
```

</details>

### ✅ Check it works

- Type `ab` and click **Add**. The red message "Title must be at least 3 characters." appears (validated **on the server**).
- Type a real title and click **Add**. The button says **"Adding…"** and is disabled, then the task appears and the input clears.
- **Done** / **Undo** and **Delete** work.
- Refresh, or open the page in **another browser**. Server tasks are the **same everywhere** (unlike the localStorage tasks).
- Stop and restart `npm run dev`. Server tasks reset (the "DB" is in memory; a real DB would persist).
- Open DevTools → **Network** and add a task. You'll see a `POST` to `/server-tasks`. That's the Server Action call.

### 🔍 What happens when you click Add

```
Browser                                   Server
───────                                   ──────
<form action={formAction}> submit ──POST──▶ createTask(prevState, formData)
useFormStatus → pending = true              validate → addServerTask() → refresh()
                                  ◀──────── new state { error } + re-rendered page
useActionState → state updated
list shows the new task, input resets
```

### ⚠️ Common mistakes

- Forgetting `"use server"` at the top of `actions.ts`. The function would run in the browser and fail to import the DB.
- **Trusting the client.** Server Actions are public HTTP endpoints, so **always validate input and check permissions** inside the action, even if the form already validates.
- Using `useFormStatus` in the **same** component that renders the `<form>`. It only works in a component **inside** the form (that's why `SubmitButton` is separate).
- Forgetting `refresh()` (or `revalidatePath`). The data changes, but the page shows the old list until you reload.
- The action signature mismatch: with `useActionState`, the action receives **`(prevState, formData)`**, not just `formData`.

### ❓ Q&A

**Q: What is a Server Action, really?**
A: An `async` function that runs only on the server. Next.js gives it a hidden ID and an endpoint, and when you call it from the client (via a form or directly), Next.js sends a `POST` request with the arguments and returns the result.

**Q: Server Actions vs. API routes (`route.ts`)?**
A: Use **Server Actions** for mutations triggered by your own UI (forms, buttons). Use **Route Handlers** (`app/api/.../route.ts`) when **other** clients need an HTTP API (mobile apps, webhooks, third parties).

**Q: Why is the form's input uncontrolled (no `useState`)?**
A: The action reads values from `FormData` by the input's `name`. It's simpler, and works before JavaScript loads. When the action finishes, React **resets** the form automatically. This can also clear the text after a validation error, which Exercise 1 below fixes.

**Q: `useActionState` vs. `useFormStatus`?**
A: `useActionState` lives in the component that **owns** the form and gives you the action's **returned state** (errors, messages) plus `isPending`. `useFormStatus` is for **child** components inside a `<form>` that only need to know "is it submitting?"

**Q: What does `toggleTask.bind(null, task.id)` do?**
A: It creates a new function where the first argument is already `task.id`, so the form calls `toggleTask(task.id)`. The bound value is securely encoded by Next.js.

**Q: `refresh()` vs. `revalidatePath()` vs. `updateTag()`?**
A: `refresh()` re-renders the current page with fresh **uncached** data (our case). `revalidatePath("/x")` / `revalidateTag("tag")` clear **cached** data (from `"use cache"`) for a path or tag. `updateTag()` expires a tag and reads fresh data immediately (read-your-own-writes).

**Q: How would I make the UI update *instantly* before the server responds?**
A: Use React's **`useOptimistic`** hook. It shows the expected result immediately, then reconciles with the server result. It's a great next step after this one.

**Q: Does this work without JavaScript?**
A: Yes. Because these are real `<form>` elements with server actions, submitting works even if JS hasn't loaded yet. That's **progressive enhancement**.

### Interview practice

**1. Why must a Server Action validate and authorize on the server?**

<details>
<summary>Show answer</summary>

An action can be invoked through a network request. Client-side checks are not a security boundary, so validate data and check permissions on the server.

</details>

**2. How do action state and form status differ?**

<details>
<summary>Show answer</summary>

Action state tracks an action's returned result and pending status. Form status lets a descendant read the status of its parent form.

</details>

**3. Why refresh or revalidate after a mutation?**

<details>
<summary>Show answer</summary>

The displayed data can otherwise be stale. Choose refresh for the current view's uncached data or an appropriate revalidation mechanism for cached data.

</details>

### 🏋️ Exercise

1. Return the submitted title in `FormState` on error, and use it as the input's `defaultValue` so the user's text isn't lost after a validation error.
2. Add a **max length** (e.g. 80 characters) validation.
3. **Bonus:** use `useOptimistic` to show a new task immediately with a "saving…" label.

---

## Final folder structure

After Step 10, your project should look like this:

```
task-manager/
├── app/
│   ├── layout.tsx                 Root layout: ThemeProvider + NavBar
│   ├── page.tsx                   "/"  → localStorage tasks
│   ├── globals.css                Tailwind + dark variant
│   ├── about/
│   │   └── page.tsx               "/about"
│   ├── tasks/
│   │   └── [id]/
│   │       ├── page.tsx           "/tasks/:id"
│   │       └── loading.tsx
│   └── server-tasks/
│       ├── page.tsx               "/server-tasks"
│       ├── actions.ts             Server Actions ("use server")
│       └── error.tsx              Error boundary
├── components/
│   ├── AddTaskForm.tsx            Client: controlled input
│   ├── ClientTaskApp.tsx          Client: dynamic(ssr:false) wrapper
│   ├── ClientTaskDetail.tsx       Client: dynamic(ssr:false) wrapper
│   ├── FilterBar.tsx
│   ├── NavBar.tsx                 Server: nav + Suspense
│   ├── NavLinks.tsx               Client: usePathname
│   ├── ServerAddTaskForm.tsx      Client: useActionState + useFormStatus
│   ├── ServerTaskList.tsx         Server: async data + action forms
│   ├── TaskApp.tsx                Client: main task UI
│   ├── TaskDetail.tsx             Client: task detail
│   ├── TaskItem.tsx
│   ├── TaskListSkeleton.tsx
│   └── ThemeToggle.tsx            Client: useTheme
├── context/
│   └── ThemeContext.tsx           Client: createContext + provider + hook
├── hooks/
│   └── useTasks.ts                Custom hook: useReducer + effects
└── lib/
    ├── db.ts                      Fake server "database"
    ├── sample-tasks.ts
    ├── storage.ts                 localStorage helpers
    ├── tasks-reducer.ts           Pure reducer
    └── types.ts
```

---

## Next.js 16 gotchas (vs. older tutorials)

Many tutorials online were written for older versions. If something from a tutorial doesn't work, check this table:

| Older tutorials say… | Next.js 16 / React 19 (what this guide uses) |
|---|---|
| `pages/` folder, `getServerSideProps`, `getStaticProps` | `app/` folder, async Server Components |
| `const { id } = params` | `const { id } = await params` (it's a Promise) |
| `import { useRouter } from "next/router"` | `import { useRouter } from "next/navigation"` |
| `<Context.Provider value={…}>` | `<Context value={…}>` (both work) |
| `useFormState` (react-dom) | `useActionState` (react) |
| `error.tsx` with `reset()` | `error.tsx` with `retry()` (`reset` still exists) |
| `useEffect(() => setX(load()), [])` | Lazy initializer, or Server Components for data. The `react-hooks/set-state-in-effect` lint rule flags this. |
| `export const dynamic = "force-dynamic"` | Cache Components: `<Suspense>` + `connection()`, or `"use cache"` |
| `middleware.ts` | `proxy.ts` (renamed in Next.js 16) |
| `forwardRef` needed to pass `ref` | `ref` is a normal prop in React 19 |
| Node 18 works | Node **20.9+** required |

The official docs for your exact version are inside your project at `node_modules/next/dist/docs/`.

---

## Quick reference cheat sheet

```tsx
// ── Component + props ──────────────────────────────────────
type Props = { title: string; onClick: () => void };
export default function Button({ title, onClick }: Props) {
  return <button onClick={onClick}>{title}</button>;
}

// ── State ──────────────────────────────────────────────────
const [value, setValue] = useState(initial);
setValue((prev) => prev + 1);                   // functional update
setItems((prev) => [...prev, item]);            // add
setItems((prev) => prev.filter((i) => i.id !== id));  // remove
setItems((prev) => prev.map((i) => (i.id === id ? { ...i, done: true } : i))); // update

// ── Effect ─────────────────────────────────────────────────
useEffect(() => {
  const id = setInterval(tick, 1000);
  return () => clearInterval(id);               // cleanup
}, [/* dependencies */]);

// ── Reducer ────────────────────────────────────────────────
const [state, dispatch] = useReducer(reducer, initialState);
dispatch({ type: "added", title });

// ── Context ────────────────────────────────────────────────
const Ctx = createContext<Value | null>(null);
<Ctx value={value}>{children}</Ctx>
const v = useContext(Ctx);

// ── Next.js routing ────────────────────────────────────────
<Link href="/about">About</Link>
const pathname = usePathname();                 // client
const router = useRouter(); router.push("/");   // client
const { id } = await params;                    // server page

// ── Server data ────────────────────────────────────────────
export default async function List() { const data = await getData(); … }
<Suspense fallback={<Skeleton />}><List /></Suspense>

// ── Server Action ──────────────────────────────────────────
"use server";
export async function save(prev: State, formData: FormData) { …; refresh(); return state; }
const [state, formAction, isPending] = useActionState(save, initial);
<form action={formAction}>…</form>
```

**Which hook do I need?**

| I want to… | Use |
|---|---|
| Remember a value that changes the UI | `useState` |
| Manage many kinds of updates to one piece of state | `useReducer` |
| Sync with something outside React (DOM, storage, timers) | `useEffect` |
| Share a value deeply without props | `createContext` + `useContext` |
| Keep a value without re-rendering / access a DOM node | `useRef` |
| Reuse stateful logic | A custom hook `useSomething()` |
| Load data in Next.js | An async Server Component + `<Suspense>` |
| Change server data from a form | Server Action + `useActionState` |

---

## Tailwind CSS cheat sheet

Every Tailwind class used in this guide, grouped by what it does. **Spacing scale: 1 unit = 0.25rem = 4px.**

### Layout (flexbox)

| Class | What it does | CSS |
|---|---|---|
| `flex` | Put children in a row | `display: flex` |
| `flex-col` | Put children in a column instead | `flex-direction: column` |
| `flex-1` | Grow to fill the leftover space | `flex: 1 1 0%` |
| `items-center` | Center children vertically (in a row) | `align-items: center` |
| `justify-between` | First child left, last child right, space between | `justify-content: space-between` |
| `justify-end` | Push children to the right | `justify-content: flex-end` |
| `gap-2` / `gap-3` / `gap-4` | Gap between flex children (8 / 12 / 16px) | `gap: …` |
| `space-y-2` / `space-y-4` | Vertical space between stacked children (8 / 16px) | margin between children |

### Spacing

| Class | What it does |
|---|---|
| `p-3`, `p-4`, `p-6` | Padding on all sides (12, 16, 24px) |
| `px-2`, `px-3`, `px-4` | Padding left and right (8, 12, 16px) |
| `py-0.5`, `py-1`, `py-2` | Padding top and bottom (2, 4, 8px) |
| `pb-3` | Padding bottom only (12px) |
| `mb-1`, `mb-4`, `mb-6` | Margin bottom (4, 16, 24px) |
| `mt-4` | Margin top (16px) |
| `mx-auto` | Automatic left and right margin, which centers a block |

### Sizing

| Class | What it does |
|---|---|
| `max-w-xl` | Maximum width 36rem (576px) |
| `min-h-screen` | At least the full height of the browser window |
| `h-12` | Height 3rem (48px) |
| `w-full` | Full width of the parent |

### Typography

| Class | What it does |
|---|---|
| `text-xs` / `text-sm` / `text-base` / `text-xl` / `text-2xl` | Font size 12 / 14 / 16 / 20 / 24px |
| `font-semibold` / `font-bold` | Font weight 600 / 700 |
| `line-through` | Line through the text |
| `underline` | Underlined text |
| `capitalize` | First letter of each word in uppercase |

### Colors

Pattern: `{property}-{color}-{shade}`. Shades go from `50` (very light) to `950` (very dark).

| Class | What it does |
|---|---|
| `bg-white`, `bg-gray-50`, `bg-blue-600` | Background color |
| `text-white`, `text-gray-500`, `text-red-600` | Text color |
| `border-red-300`, `border-gray-700` | Border color |

**Tip:** for "badge" or "alert" styles, use one color family with a light background and a dark text color, e.g. `bg-green-100 text-green-700` or `bg-red-50 text-red-800`.

### Borders, corners, shadows, effects

| Class | What it does |
|---|---|
| `border` | 1px border on all sides |
| `border-b` | Border on the bottom only (also `border-t`, `border-l`, `border-r`) |
| `rounded` / `rounded-lg` / `rounded-full` | Small / large / pill-shaped rounded corners |
| `shadow-sm` | Small drop shadow |
| `opacity-50` | 50% see-through |
| `cursor-pointer` | Hand cursor on hover |
| `animate-pulse` | Gently fade in and out (used for loading skeletons) |

### Variants (prefixes)

A variant applies a class **only in a certain situation**. You can stack them, e.g. `dark:hover:text-gray-100`.

| Prefix | Applies when… | Example |
|---|---|---|
| `hover:` | The mouse is over the element | `hover:underline` |
| `focus:` | The element has keyboard focus | `focus:outline-blue-500` |
| `disabled:` | The element is disabled | `disabled:opacity-50` |
| `dark:` | Dark mode is on (in this guide: a parent has the `dark` class) | `dark:bg-gray-900` |
| `sm:` / `md:` / `lg:` | The screen is at least 640 / 768 / 1024px wide | `md:flex-row` |

**Responsive example:** `flex flex-col md:flex-row` stacks items vertically on phones and puts them in a row on screens 768px or wider. Tailwind is **mobile-first**: classes without a prefix apply to all sizes, and prefixed classes override them on larger screens.

### Conditional classes in React

```tsx
// Ternary: choose between two sets of classes
<span className={task.done ? "text-gray-400 line-through" : ""}>…</span>

// Template string: fixed classes + a part that changes
<button className={`rounded-full px-3 py-1 ${isActive ? "bg-blue-600 text-white" : "bg-gray-200"}`}>
```

> **Important:** always write **complete** class names. Tailwind scans your files for class names, so a built string like `` `text-${color}-600` `` won't work. Write `color === "red" ? "text-red-600" : "text-blue-600"` instead.

Full docs: [tailwindcss.com/docs](https://tailwindcss.com/docs)

---

## What's next (Steps 11+)

When you're comfortable with Steps 1–10, continue with:

11. **Forms at scale**: React Hook Form + Zod validation (shared between client and server)
12. **`useRef` and `useOptimistic`**: focus management and instant UI
13. **Performance**: React DevTools Profiler, `memo` / `useMemo` / `useCallback`, React Compiler
14. **A real database**: Prisma or Drizzle with SQLite or Postgres instead of `lib/db.ts`
15. **Caching**: `"use cache"`, `cacheLife`, `cacheTag`, `revalidateTag`
16. **Authentication**: protecting pages and actions
17. **Testing**: Vitest + React Testing Library for components and the reducer, Playwright for end-to-end tests
18. **Global state libraries**: Zustand, and TanStack Query for client-side server state
19. **Deployment**: Vercel, environment variables

---

## Common React questions (Q&A)

These are the questions that come up most often in day-to-day React work, code reviews, and team discussions. Try to answer each one yourself before reading the answer.

### A. Fundamentals

**1. What is React, and why use it?**
A JavaScript **library for building user interfaces** from reusable **components**. You describe *what* the UI should look like for a given state (declarative), and React figures out *how* to update the DOM efficiently. Its benefits are reusable components, a predictable one-way data flow, and a huge ecosystem.

**2. What is the Virtual DOM, and what is reconciliation?**
The Virtual DOM is a lightweight JavaScript description of the UI (the objects JSX creates). On every render, React builds a new tree and **diffs** it against the previous one. This is **reconciliation**. It then applies only the minimal changes to the real DOM. Two rules make diffing fast: different element **types** produce different trees, and **keys** identify list items.

**3. What is JSX? Is it required?**
A syntax extension that looks like HTML and compiles to `jsx()` function calls that create element objects. It's not strictly required, but almost everyone uses it.

**4. Props vs. state?**
| Props | State |
|---|---|
| Passed **from the parent** | Owned **by the component** |
| Read-only for the child | Changed with a setter |
| Like function arguments | Like the component's memory |

**5. Controlled vs. uncontrolled components?**
**Controlled**: React state holds the value (`value` + `onChange`). **Uncontrolled**: the DOM holds the value, and you read it via a `ref` or `FormData`. Use controlled when you need live validation or formatting. Use uncontrolled for simple forms and Server Actions.

**6. Why are keys important in lists? Why not use the index?**
Keys let React match old and new list items. Index keys break when items are inserted, removed, or reordered, because state and DOM nodes get attached to the wrong item (see [Bug 7](#bug-7-wrong-input-text-after-deleting-a-row)).

**7. What is a Fragment?**
`<>...</>` (or `<Fragment key={…}>`) groups children **without adding an extra DOM element**. Use the long form when you need a `key`.

**8. What is one-way data flow?**
Data flows **down** from parent to child via props. Children communicate **up** by calling callback functions passed as props. This makes data changes predictable and easy to trace.

**9. Class components vs. function components?**
Modern React uses **function components + hooks**. Class components still work but are legacy. Lifecycle mapping:
| Class | Hooks |
|---|---|
| `componentDidMount` | `useEffect(() => {…}, [])` |
| `componentDidUpdate` | `useEffect(() => {…}, [deps])` |
| `componentWillUnmount` | the cleanup function returned from `useEffect` |
| `this.state` / `setState` | `useState` / `useReducer` |
| `shouldComponentUpdate` | `React.memo` |

The one exception: **Error Boundaries** must still be class components in plain React (Next.js gives you `error.tsx` instead).

### B. Hooks

**10. What are the Rules of Hooks?**
(1) Call hooks only at the **top level** (not in conditions, loops, or nested functions). (2) Call them only from **components or custom hooks**. React tracks hooks by **call order**.

**11. Is `setState` synchronous?**
No. The new value is used on the **next render**; the current render's variable never changes. React also **batches** multiple updates in the same event into one re-render. Use `setX(prev => …)` when the new value depends on the old one.

**12. Explain the `useEffect` dependency array.**
`[a, b]` re-runs when `a` or `b` changes (compared with `Object.is`). `[]` runs once after mount. No array runs after every render. Every reactive value the effect uses must be listed, which the `exhaustive-deps` lint rule enforces.

**13. What is the cleanup function in `useEffect`?**
The function you return from the effect. React runs it **before the effect re-runs** and **on unmount**, to remove listeners, clear timers, cancel requests, or close sockets.

**14. `useEffect` vs. `useLayoutEffect`?**
`useEffect` runs **after the browser paints** (non-blocking, the default). `useLayoutEffect` runs **before paint**, so it blocks. Use it only to measure the DOM and avoid a visual flicker.

**15. `useRef` vs. `useState`?**
Both persist across renders. Changing `ref.current` does **not** re-render; changing state does. Use refs for DOM nodes, timer IDs, and previous values, and state for anything shown on screen.

```tsx
const inputRef = useRef<HTMLInputElement>(null);
<input ref={inputRef} />
<button onClick={() => inputRef.current?.focus()}>Focus</button>
```

**16. `useMemo` vs. `useCallback` vs. `React.memo`?**
- `useMemo(() => compute(a), [a])` **caches a computed value**.
- `useCallback(fn, [deps])` **caches a function reference** (same as `useMemo(() => fn, deps)`).
- `React.memo(Component)` **skips re-rendering** a component if its props are shallowly equal.

They work together: `memo` on a child is useless if the parent passes a new function every render, which is why `useCallback` exists. **Don't use them everywhere**: measure first. The **React Compiler** can add this memoization automatically.

**17. What is a custom hook?**
A function starting with `use` that calls other hooks, used to **share stateful logic** (not state) between components, e.g. `useTasks()`, `useDebounce()`, `useLocalStorage()`.

**18. When do you use `useReducer`?**
When state has **many update types** or the next state depends on complex logic. The reducer is a pure, testable `(state, action) => newState` function.

**19. What's the performance problem with Context?**
**Every** component that reads a context re-renders when its value changes, even if it uses only one field. Fixes: split contexts (e.g. `ThemeContext` and `UserContext`), memoize the value, or use a store library with selectors (Zustand, Redux).

**20. What do `useTransition` and `useDeferredValue` do?**
They mark updates as **non-urgent**, so typing stays responsive while a slow list re-renders.
```tsx
const [isPending, startTransition] = useTransition();
startTransition(() => setFilter(value));       // slow update, low priority

const deferredQuery = useDeferredValue(query);  // lags behind on purpose
```

**21. What are `useId` and `use()`?**
`useId()` generates stable unique IDs that match on the server and client (for `htmlFor`/`aria-*`). `use(promise)` or `use(context)` reads a promise (suspending until it resolves) or a context. Unlike other hooks, `use` can be called inside conditions.

### C. Rendering and architecture

**22. When does a component re-render?**
When (1) its **state** changes, (2) its **parent** re-renders, or (3) a **context** it reads changes. Props changing is a consequence of the parent re-rendering. Re-rendering is **not** the same as updating the DOM: React only touches the DOM where output differs.

**23. Why do effects run twice in development?**
**Strict Mode** intentionally mounts, unmounts, and re-mounts to reveal missing cleanups and impure renders. It happens only in development.

**24. What is hydration?**
The server sends HTML, then React in the browser **attaches event handlers and state** to that existing HTML. If the browser's first render differs from the server HTML, you get a **hydration mismatch** error (see [Bug 9](#bug-9-hydration-mismatch)).

**25. What is an Error Boundary? What doesn't it catch?**
A component that catches errors **during rendering** in its children and shows a fallback. It **doesn't** catch errors in event handlers, in async code outside rendering (like `setTimeout`), or in itself. Use `try/catch` there.

**26. What is Suspense?**
A boundary that shows a `fallback` while children are **waiting**, on lazy-loaded code (`React.lazy`) or data (`use()`, async Server Components). It enables **streaming** in Next.js.

**27. What is code splitting / lazy loading?**
Loading code only when needed, to shrink the initial bundle: `React.lazy(() => import("./Chart"))` plus `<Suspense>`, or `next/dynamic` in Next.js.

**28. What is a Portal?**
`createPortal(children, document.body)` renders children into a **different DOM node** (great for modals, tooltips, and toasts) while keeping React context and event bubbling.

**29. How do you avoid prop drilling?**
Use **composition** (pass components as `children`), **Context**, or a **state library** (Zustand, Redux Toolkit). Try composition first.

**30. HOCs vs. render props vs. hooks?**
All three share logic. **HOC**: `withAuth(Component)` returns a wrapped component. **Render props**: `<Mouse render={(pos) => …} />`. **Hooks** replaced both in most cases because they're simpler and avoid "wrapper hell".

**31. How do you optimize a slow React app?**
1. **Measure** with the React DevTools Profiler.
2. Keep state **local** and close to where it's used.
3. Avoid unnecessary re-renders (`memo`, stable props, split context).
4. **Virtualize** long lists (`@tanstack/react-virtual`).
5. **Code-split** heavy components.
6. **Debounce** expensive input handlers.
7. In Next.js, keep work in **Server Components** to ship less JavaScript.

### D. Next.js

**32. CSR vs. SSR vs. SSG vs. ISR vs. streaming?**
| | Where HTML is made | When |
|---|---|---|
| **CSR** (client-side rendering) | Browser | After JS loads |
| **SSR** (server-side rendering) | Server | Every request |
| **SSG** (static generation) | Server | At build time |
| **ISR** (incremental static regeneration) | Server | Build time, then periodically refreshed |
| **Streaming / PPR** | Server | A static shell instantly, with dynamic parts streamed in |

**33. Server Components vs. Client Components?**
Server Components (the default) run only on the server, can be `async`, can access databases and secrets, and ship **no JS**. Client Components (`"use client"`) support state, effects, and event handlers. Use Server by default and Client only for interactivity.

**34. What is a Server Action?**
An `async` function marked `"use server"` that runs on the server and can be called from forms or event handlers. It's a public endpoint, so **always validate and authorize** inside it.

**35. How do environment variables work in Next.js?**
Variables in `.env.local` are available on the **server** via `process.env.X`. Only variables prefixed with **`NEXT_PUBLIC_`** are inlined into browser code. **Never** prefix secrets with `NEXT_PUBLIC_`.

**36. `<Link>` vs. `<a>`?**
`<Link>` does client-side navigation (no full reload, so layouts and state persist) and **prefetches**. Use `<a>` only for external sites.

### E. "What will this print?" questions

**37. Batching and stale values**
```tsx
const [count, setCount] = useState(0);

function handleClick() {
  setCount(count + 1);
  setCount(count + 1);
  setCount(count + 1);
  console.log(count);
}
```
<details>
<summary>Show answer</summary>

It logs **`0`**, and after the click `count` is **`1`** (not 3). Each call uses the same `count` (0) from this render, and the log reads the old value. With `setCount(c => c + 1)` three times, it becomes **3** (but still logs `0`).
</details>

**38. Render and effect order**
```tsx
function Child() {
  console.log("child render");
  useEffect(() => console.log("child effect"));
  return null;
}

function Parent() {
  console.log("parent render");
  useEffect(() => console.log("parent effect"));
  return <Child />;
}
```
<details>
<summary>Show answer</summary>

In production:
```
parent render
child render
child effect
parent effect
```
Rendering goes **top-down**; effects run **bottom-up** (children first). In development Strict Mode, you'll see extra logs from the double render and double effect.
</details>

**39. Refs don't re-render**
```tsx
function Counter() {
  const clicks = useRef(0);
  return (
    <button onClick={() => { clicks.current++; }}>
      Clicked {clicks.current} times
    </button>
  );
}
```
<details>
<summary>Show answer</summary>

The button always shows **"Clicked 0 times"**. `clicks.current` does increase, but changing a ref doesn't trigger a re-render. Use `useState` for values shown on screen.
</details>

**40. Setting the same value**
```tsx
const [name, setName] = useState("Ana");
console.log("render");
// ...a button calls: setName("Ana")
```
<details>
<summary>Show answer</summary>

Clicking usually logs **nothing new**. If the new value is identical (`Object.is`), React **bails out** of re-rendering. (With objects, `setUser({ ...user })` is a *new* object, so it **does** re-render.)
</details>

---

## Troubleshooting: fix the broken code

Each challenge shows a **symptom** and **broken code**. Find the bug first, then open **Show answer**.

### Bug 1: Counter only goes up by 1

**Symptom:** Clicking "+3" adds only 1.

```tsx
function Counter() {
  const [count, setCount] = useState(0);

  function addThree() {
    setCount(count + 1);
    setCount(count + 1);
    setCount(count + 1);
  }

  return <button onClick={addThree}>{count} (+3)</button>;
}
```

<details>
<summary>Show answer</summary>

**Why:** `count` is a snapshot from this render. All three calls compute `0 + 1`.

**Fix:** use functional updates.
```tsx
function addThree() {
  setCount((c) => c + 1);
  setCount((c) => c + 1);
  setCount((c) => c + 1);
}
```
</details>

### Bug 2: The list doesn't update when adding an item

**Symptom:** You click Add and nothing appears, but the item shows up later when something else re-renders.

```tsx
const [items, setItems] = useState<string[]>([]);

function addItem(text: string) {
  items.push(text);
  setItems(items);
}
```

<details>
<summary>Show answer</summary>

**Why:** `push` **mutates** the same array. `setItems(items)` passes the same reference, so React sees no change and skips the render.

**Fix:** create a new array.
```tsx
function addItem(text: string) {
  setItems((prev) => [...prev, text]);
}
```
Also avoid `sort()`, `reverse()`, and `splice()` on state. Use `toSorted()`, `toReversed()`, and `filter()`, or copy first: `[...prev].sort()`.
</details>

### Bug 3: "Too many re-renders"

**Symptom:** Error *"Too many re-renders. React limits the number of renders to prevent an infinite loop."*

```tsx
function Toggle() {
  const [on, setOn] = useState(false);
  return <button onClick={setOn(!on)}>{on ? "ON" : "OFF"}</button>;
}
```

<details>
<summary>Show answer</summary>

**Why:** `onClick={setOn(!on)}` **calls** `setOn` during render, and that state change triggers a render, which calls it again, forever.

**Fix:** pass a function.
```tsx
<button onClick={() => setOn((prev) => !prev)}>{on ? "ON" : "OFF"}</button>
```
</details>

### Bug 4: The effect fetches in an endless loop

**Symptom:** The Network tab shows the same request firing non-stop, or *"Maximum update depth exceeded"*.

```tsx
function UserProfile({ userId }: { userId: string }) {
  const [user, setUser] = useState<User | null>(null);
  const options = { id: userId };

  useEffect(() => {
    fetchUser(options).then(setUser);
  }, [options]);

  return <p>{user?.name}</p>;
}
```

<details>
<summary>Show answer</summary>

**Why:** `options` is a **new object every render**, so the dependency always "changes". The effect runs, `setUser` re-renders, a new `options` is created, and the effect runs again, forever. There's also a **race condition**: if `userId` changes quickly, an older, slower response can overwrite the newer one.

**Fix:** depend on the primitive `userId`, and ignore stale responses.
```tsx
useEffect(() => {
  let ignore = false;
  fetchUser({ id: userId }).then((data) => {
    if (!ignore) setUser(data);
  });
  return () => {
    ignore = true;
  };
}, [userId]);
```
**Even better in Next.js:** fetch in a Server Component (Step 9), or use TanStack Query on the client.
</details>

### Bug 5: The timer speeds up every time

**Symptom:** A clock ticks faster and faster after navigating back and forth, or ticks twice per second in development.

```tsx
function Clock() {
  const [seconds, setSeconds] = useState(0);

  useEffect(() => {
    setInterval(() => setSeconds((s) => s + 1), 1000);
  }, []);

  return <p>{seconds}s</p>;
}
```

<details>
<summary>Show answer</summary>

**Why:** No cleanup, so every mount creates another interval that is **never cleared**. Strict Mode mounts twice in development, which reveals it immediately.

**Fix:**
```tsx
useEffect(() => {
  const id = setInterval(() => setSeconds((s) => s + 1), 1000);
  return () => clearInterval(id);
}, []);
```
</details>

### Bug 6: The timer is stuck at 1

**Symptom:** The counter goes 0 → 1 and then stays at 1 forever.

```tsx
useEffect(() => {
  const id = setInterval(() => setCount(count + 1), 1000);
  return () => clearInterval(id);
}, []);
```

<details>
<summary>Show answer</summary>

**Why:** a **stale closure**. The interval callback was created in the first render, where `count` is `0`. Because deps are `[]`, it's never recreated, so it sets `0 + 1` every second.

**Fix:** functional update (no dependency needed).
```tsx
const id = setInterval(() => setCount((c) => c + 1), 1000);
```
</details>

### Bug 7: Wrong input text after deleting a row

**Symptom:** You type notes in each row, delete the first row, and the **text stays in the wrong rows**.

```tsx
{rows.map((row, index) => (
  <div key={index}>
    {row.label} <input placeholder="notes" />
    <button onClick={() => remove(row.id)}>x</button>
  </div>
))}
```

<details>
<summary>Show answer</summary>

**Why:** with `key={index}`, after deleting row 0 the old row 1 becomes index 0. React thinks it's the **same** element and keeps its DOM input (with the old text).

**Fix:** use a stable ID.
```tsx
<div key={row.id}>
```
</details>

### Bug 8: A stray "0" appears on the page

**Symptom:** When the cart is empty, a lonely **0** shows up.

```tsx
{cart.length && <CartSummary items={cart} />}
```

<details>
<summary>Show answer</summary>

**Why:** `0 && …` evaluates to `0`, and React renders numbers (it doesn't render `false`, `null`, or `undefined`).

**Fix:**
```tsx
{cart.length > 0 && <CartSummary items={cart} />}
```
</details>

### Bug 9: Hydration mismatch

**Symptom:** *"Hydration failed because the server rendered text didn't match the client."*

```tsx
"use client";

export default function Greeting() {
  const hour = new Date().getHours();
  return <p>{hour < 12 ? "Good morning" : "Good evening"}</p>;
}
```

<details>
<summary>Show answer</summary>

**Why:** the component renders on the **server** (server time or timezone) and again in the **browser** (user's time or timezone). The outputs differ. The same happens with `Math.random()`, `Date.now()`, `window`/`localStorage` checks, or invalid HTML nesting like `<div>` inside `<p>`.

**Fixes (choose one):**
1. Render it **only in the browser** with `next/dynamic` and `{ ssr: false }` (as in Step 5).
2. For tiny, harmless text differences such as timestamps, add `suppressHydrationWarning` to that element:
   ```tsx
   <p suppressHydrationWarning>{hour < 12 ? "Good morning" : "Good evening"}</p>
   ```
3. Make it deterministic: compute it on the server (pass it as a prop), or use the user's timezone from a cookie.

Also check for **invalid HTML nesting** and **browser extensions** that modify the page.
</details>

### Bug 10: "useState only works in Client Components"

**Symptom:** Build or dev error mentioning `useState`, or *"This React Hook only works in a Client Component."*

```tsx
// components/LikeButton.tsx
import { useState } from "react";

export default function LikeButton() {
  const [likes, setLikes] = useState(0);
  return <button onClick={() => setLikes(likes + 1)}>♥ {likes}</button>;
}
```

<details>
<summary>Show answer</summary>

**Why:** in the App Router, files are **Server Components** by default, and hooks and event handlers need the browser.

**Fix:** add the directive as the **first line** of the file.
```tsx
"use client";

import { useState } from "react";
// ...
```
</details>

### Bug 11: "Event handlers cannot be passed to Client Component props"

**Symptom:** Error when rendering a page.

```tsx
// app/page.tsx (Server Component)
import LikeButton from "@/components/LikeButton"; // a "use client" component

export default function Page() {
  function handleLike() {
    console.log("liked");
  }
  return <LikeButton onLike={handleLike} />;
}
```

<details>
<summary>Show answer</summary>

**Why:** props from a Server Component to a Client Component must be **serializable** (strings, numbers, plain objects, arrays, JSX, Promises). Regular functions can't be sent over the network. The same error happens with `<button onClick={…}>` written directly in a Server Component.

**Fixes:**
1. Move the handler **into the Client Component** (most common).
2. If the function must run on the **server**, make it a **Server Action** (`"use server"`), which *can* be passed as a prop.
</details>

### Bug 12: Async Client Component

**Symptom:** Error such as *"async/await is not yet supported in Client Components"*, or the component never renders.

```tsx
"use client";

export default async function Posts() {
  const posts = await fetch("https://api.example.com/posts").then((r) => r.json());
  return <ul>{posts.map((p: Post) => <li key={p.id}>{p.title}</li>)}</ul>;
}
```

<details>
<summary>Show answer</summary>

**Why:** Client Components **can't be `async`**.

**Fix:** remove `"use client"` and make it a Server Component (if it doesn't need hooks or events):
```tsx
export default async function Posts() {
  const posts: Post[] = await fetch("https://api.example.com/posts").then((r) => r.json());
  return <ul>{posts.map((p) => <li key={p.id}>{p.title}</li>)}</ul>;
}
```
Wrap it in `<Suspense>` where it's used. If interactivity is also needed, fetch on the server and **pass the data as props** to a small Client Component.
</details>

### Bug 13: `params.id` is undefined

**Symptom:** The dynamic page shows nothing for the ID, or TypeScript complains about `params.id`.

```tsx
// app/products/[id]/page.tsx
export default function ProductPage({ params }: { params: { id: string } }) {
  return <h1>Product {params.id}</h1>;
}
```

<details>
<summary>Show answer</summary>

**Why:** since Next.js 15, `params` (and `searchParams`) are **Promises**.

**Fix:**
```tsx
export default async function ProductPage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = await params;
  return <h1>Product {id}</h1>;
}
```
Add a `loading.tsx` or `<Suspense>` if the build asks for one (Cache Components). In a Client Component, use `useParams()` instead.
</details>

### Bug 14: Updating one field erases the others

**Symptom:** After typing a new name, the user's email disappears.

```tsx
const [user, setUser] = useState({ name: "Ana", email: "ana@mail.com" });

<input
  value={user.name}
  onChange={(e) => setUser({ name: e.target.value })}
/>
```

<details>
<summary>Show answer</summary>

**Why:** unlike old class `setState`, the `useState` setter **replaces** the whole value; it doesn't merge. (TypeScript would also flag the missing `email`.)

**Fix:** spread the previous object.
```tsx
onChange={(e) => setUser((prev) => ({ ...prev, name: e.target.value }))}
```
</details>

### Bug 15: "A component is changing an uncontrolled input to be controlled"

**Symptom:** A console warning appears when you start typing.

```tsx
const [email, setEmail] = useState<string>();

<input value={email} onChange={(e) => setEmail(e.target.value)} />
```

<details>
<summary>Show answer</summary>

**Why:** the initial value is `undefined`, so React treats the input as **uncontrolled**. Once you type, it gets a string and becomes **controlled**.

**Fix:** always start with a defined value.
```tsx
const [email, setEmail] = useState("");
```
</details>

### Bug 16: The form ignores the new user

**Symptom:** You pick another user in a list, but the edit box still shows the **previous** user's name.

```tsx
function EditName({ initialName }: { initialName: string }) {
  const [name, setName] = useState(initialName);
  return <input value={name} onChange={(e) => setName(e.target.value)} />;
}

// parent
<EditName initialName={selectedUser.name} />
```

<details>
<summary>Show answer</summary>

**Why:** `useState(initialName)` uses the argument **only on the first render**. Later prop changes are ignored.

**Fix:** give the component a `key`. A new key makes React create a **fresh** instance with fresh state.
```tsx
<EditName key={selectedUser.id} initialName={selectedUser.name} />
```
Avoid "syncing" the prop into state with `useEffect`.
</details>

### Bug 17: "Rendered more hooks than during the previous render"

**Symptom:** It crashes when `isLoggedIn` changes.

```tsx
function Profile({ isLoggedIn }: { isLoggedIn: boolean }) {
  if (!isLoggedIn) return <p>Please log in</p>;

  const [tab, setTab] = useState("info");
  return <Tabs value={tab} onChange={setTab} />;
}
```

<details>
<summary>Show answer</summary>

**Why:** the early `return` means `useState` is called on some renders but not others, which breaks the hook order.

**Fix:** call all hooks **before** any early return.
```tsx
function Profile({ isLoggedIn }: { isLoggedIn: boolean }) {
  const [tab, setTab] = useState("info");
  if (!isLoggedIn) return <p>Please log in</p>;
  return <Tabs value={tab} onChange={setTab} />;
}
```
</details>

### Bug 18: Context value is always the default

**Symptom:** `useContext` returns `null` or the default even though you "set it up".

```tsx
// app/layout.tsx
<body>
  <Header />            {/* uses useTheme() */}
  <ThemeProvider>
    {children}
  </ThemeProvider>
</body>
```

<details>
<summary>Show answer</summary>

**Why:** `Header` is **outside** the provider. Context only reaches components **inside** it.

**Fix:**
```tsx
<body>
  <ThemeProvider>
    <Header />
    {children}
  </ThemeProvider>
</body>
```
A `useTheme()` hook that throws when the context is `null` (like Step 7) makes this bug obvious.
</details>

### Bug 19: The submit button never shows "Saving…"

**Symptom:** `pending` from `useFormStatus` is always `false`.

```tsx
"use client";
import { useFormStatus } from "react-dom";

export default function ContactForm({ action }: { action: (fd: FormData) => Promise<void> }) {
  const { pending } = useFormStatus();
  return (
    <form action={action}>
      <input name="email" />
      <button disabled={pending}>{pending ? "Saving…" : "Save"}</button>
    </form>
  );
}
```

<details>
<summary>Show answer</summary>

**Why:** `useFormStatus` reads the status of a **parent** `<form>`. Here it's called in the component that *renders* the form, so there's no parent form.

**Fix:** move it into a child component.
```tsx
function SubmitButton() {
  const { pending } = useFormStatus();
  return <button disabled={pending}>{pending ? "Saving…" : "Save"}</button>;
}

export default function ContactForm({ action }: { action: (fd: FormData) => Promise<void> }) {
  return (
    <form action={action}>
      <input name="email" />
      <SubmitButton />
    </form>
  );
}
```
Alternatively, use the `isPending` value from `useActionState`.
</details>

### Bug 20: The API key is `undefined` in the browser

**Symptom:** `process.env.WEATHER_API_KEY` works in a Server Component but is `undefined` in a Client Component.

```tsx
"use client";

export default function Weather() {
  const key = process.env.WEATHER_API_KEY; // undefined
  // fetch(`https://api.weather.com?key=${key}`) ...
}
```

<details>
<summary>Show answer</summary>

**Why:** Next.js exposes to the browser **only** variables prefixed with `NEXT_PUBLIC_`. This is a security feature.

**Fix:** **don't** rename a secret to `NEXT_PUBLIC_`, because that would leak it to every visitor. Call the API on the **server** (a Server Component, Server Action, or Route Handler) and send only the result to the client. Use `NEXT_PUBLIC_` only for values that are safe to be public (like an analytics site ID).
</details>

### Bug 21: The page reloads when submitting

**Symptom:** The page flashes and all state resets on submit.

```tsx
function Search({ onSearch }: { onSearch: (q: string) => void }) {
  const [q, setQ] = useState("");
  return (
    <form onSubmit={() => onSearch(q)}>
      <input value={q} onChange={(e) => setQ(e.target.value)} />
    </form>
  );
}
```

<details>
<summary>Show answer</summary>

**Why:** a normal HTML form submission **navigates and reloads** the page.

**Fix:**
```tsx
<form
  onSubmit={(e) => {
    e.preventDefault();
    onSearch(q);
  }}
>
```
(With `<form action={serverAction}>`, React handles this for you.)
</details>

### Bug 22: Data is stored twice and gets out of sync

**Symptom:** "Total" sometimes shows an old number.

```tsx
const [items, setItems] = useState<Item[]>([]);
const [total, setTotal] = useState(0);

useEffect(() => {
  setTotal(items.reduce((sum, i) => sum + i.price, 0));
}, [items]);
```

<details>
<summary>Show answer</summary>

**Why:** `total` is **derived** from `items`. Storing it causes an extra render (with a stale total for one frame) and can drift out of sync. The lint rule `react-hooks/set-state-in-effect` also flags it.

**Fix:** calculate it during render.
```tsx
const [items, setItems] = useState<Item[]>([]);
const total = items.reduce((sum, i) => sum + i.price, 0);
```
If it's truly expensive, wrap it: `useMemo(() => …, [items])`.
</details>

---

## Error message lookup table

| Error / warning | Usual cause | Fix |
|---|---|---|
| `Too many re-renders` | Calling `setState` during render, e.g. `onClick={fn()}` | Pass a function: `onClick={() => fn()}` ([Bug 3](#bug-3-too-many-re-renders)) |
| `Maximum update depth exceeded` | An effect sets state that is also its dependency, or an object/array dependency | Fix dependencies, use primitives ([Bug 4](#bug-4-the-effect-fetches-in-an-endless-loop)) |
| `Each child in a list should have a unique "key" prop` | Missing `key` in `.map()` | `key={item.id}` |
| `Objects are not valid as a React child` | Rendering an object: `{user}` | Render a field (`{user.name}`) or `JSON.stringify(user)` |
| `Cannot read properties of undefined (reading 'map')` | Data not loaded yet, or wrong shape | Default to `[]`, use `data?.map`, check the API response |
| `Rendered more/fewer hooks than during the previous render` | Hook inside a condition or after an early return | Hooks at the top level ([Bug 17](#bug-17-rendered-more-hooks-than-during-the-previous-render)) |
| `A component is changing an uncontrolled input to be controlled` | `value` starts as `undefined` | Initialize with `""` ([Bug 15](#bug-15-a-component-is-changing-an-uncontrolled-input-to-be-controlled)) |
| `Hydration failed…` / `Text content does not match` | Server and client render differently (dates, random, `window`, invalid HTML) | [Bug 9](#bug-9-hydration-mismatch) |
| `You're importing a component that needs useState…` | Hook in a Server Component | Add `"use client"` ([Bug 10](#bug-10-usestate-only-works-in-client-components)) |
| `Event handlers cannot be passed to Client Component props` / `Functions cannot be passed directly to Client Components` | Passing a function from server to client | [Bug 11](#bug-11-event-handlers-cannot-be-passed-to-client-component-props) |
| `async/await is not yet supported in Client Components` | `async` component with `"use client"` | [Bug 12](#bug-12-async-client-component) |
| `localStorage is not defined` / `window is not defined` | Browser API used during server rendering | Use it in effects or handlers, or `dynamic(…, { ssr: false })` (Step 5) |
| Build error about data accessed **outside of `<Suspense>`** | Request data (`params`, `cookies()`, `connection()`, `usePathname()` on dynamic routes) without a boundary | Add `<Suspense>` or `loading.tsx` (Step 8) |
| `Module not found: Can't resolve '@/components/X'` | Wrong path, file-name case mismatch, or missing file | Check spelling and case (`TaskItem` ≠ `taskItem`) |
| `Element type is invalid… got: undefined` | Default vs. named import mismatch | `import X from` for `export default`; `import { X } from` for named exports |
| `useRouter` errors / `NextRouter was not mounted` | Imported from `next/router` in the App Router | `import { useRouter } from "next/navigation"` |
| `Calling setState synchronously within an effect` (lint) | Deriving or initializing state inside `useEffect` | Compute during render, use a lazy initializer, or use a `key` ([Bug 22](#bug-22-data-is-stored-twice-and-gets-out-of-sync)) |
| Changes don't show after a Server Action | No refresh or revalidation | Call `refresh()` or `revalidatePath()` in the action (Step 10) |

### General debugging checklist

1. **Read the full error.** Next.js shows the file and line in the browser overlay and terminal.
2. Check the **browser console** *and* the **terminal running `npm run dev`**. Server Component errors appear in the terminal.
3. Use **React DevTools** (browser extension) to inspect props, state, and why a component rendered.
4. Add `console.log` **before** the `return` to see values per render.
5. Run `npm run lint`. The hooks rules catch many bugs before you run the code.
6. Run `npm run build`. It catches type errors and missing `<Suspense>` boundaries.
7. Reduce the problem: comment out parts until the bug disappears, and the last thing removed is the culprit.
8. Restart the dev server or delete `.next/` if something looks impossibly stale.

Happy coding! 🚀:w
:

---

<a id="interview-extension-roadmap"></a>
## Interview extension: Steps 11-16

**Everything above is preserved.** These appended lessons close the practical
interview gaps without rewriting Steps 0-10. The earlier "What's next" list is
an optional product/infrastructure backlog, not the numbering of this extension.

Work in the **same learner app you used for Steps 0-10**. All paths below are
relative to that app's root, not relative to this Markdown file. The examples
use `app/` without `src/`, as in Step 0. If your scaffold uses `src/`, put these
app files under `src/app/` instead.

We add an isolated `/interview-lab` route; do not replace the Task Manager's
home page, existing task model, actions, or storage. These lessons describe
files for **you** to create progressively; reading this document does not
change the running app.

| Step | Observable interview skill | Approximate practice time |
|---|---|---|
| [11: searchable table](#step-11-interview-table) | Own minimal state; derive filtering, sorting, pagination | 90-120 min |
| [12: async autocomplete](#step-12-interview-async) | Handle debounce, cancellation, stale results, errors and keyboard input | 2-3 hours |
| [13: accessible modal](#step-13-interview-modal) | Manage focus, validation, Escape and native browser behavior | 90-120 min |
| [14: tests](#step-14-interview-testing) | Test behavior, async races, and real keyboard interaction | 2-3 hours |
| [15: measured performance](#step-15-interview-performance) | Profile before optimizing; distinguish memoization and deferral | 90-120 min |
| [16: independent rebuild](#step-16-interview-rebuild) | Build without a template and defend decisions aloud | Several 45-60 min mocks |

These are **React interview lessons inside a Next.js host**. React handles
components/state/effects; Next.js supplies routes and a local HTTP fixture.
No database or authentication is being taught by these mock endpoints. Real
persistence, authorization, deployment, and infrastructure remain separate
follow-on work from the earlier optional backlog.

### Before starting: JavaScript and browser prerequisites

Be able to explain `map`, `filter`, immutable array updates, destructuring,
closures, promise rejection, `async`/`await`, and the difference between HTTP
errors and network failures. `fetch` does not reject merely because the server
returned 500: check `response.ok`.

**Interview memory pattern:** "Define the contract, choose the state, derive
the view, connect external systems, handle failure, test observable behavior."

<a id="step-11-interview-table"></a>
## Step 11 - Build a searchable, sortable, paginated table

**Starting point:** Steps 0-10 work in your app.
**Goal:** Build a table from a blank component rather than copy another task form.

[Roadmap](#interview-extension-roadmap) |
[Previous: Step 10](#step-10--server-actions-and-form-hooks) |
[Next: Step 12](#step-12-interview-async)

### Learning objectives and concepts

- Separate **source data**, user-controlled state, and derived values.
- Preserve stable row identity during sorting and filtering.
- Reset pagination when the result set changes.
- Use semantic table markup, associated labels, and disabled boundary controls.

**What:** the user can search titles, sort by title, and page through 3, 5, or
10 rows. **Why:** this combines several interview fundamentals in one small UI.
**How:** keep only query, sort direction, page size, and requested page in state.
The visible rows and counts are calculations, not a second source of truth.

**Pattern to remember:** `source -> filter -> copy/sort -> slice -> render`.
Do not store `filteredRows`, `totalPages`, or `visibleRows` in state.

```mermaid
flowchart LR
    Data[Source rows] --> Filter[Filter by query]
    Query[Query state] --> Filter
    Filter --> Sort[Sort a copy]
    Direction[Sort state] --> Sort
    Sort --> Slice[Slice current page]
    Page[Page and size state] --> Slice
    Slice --> UI[Semantic table]
```

### Practice before the solution

1. Write a type with ID, title, and completion fields.
2. Derive search results during render and use IDs as keys.
3. Sort without mutating the source array.
4. Compute the final page boundary, including zero matches.
5. Change the search while on page two: the next view must start at page one.

<details>
<summary>Hint 1: the calculation boundary</summary>

Extract a pure helper so filtering/sorting/pagination can be tested without
mounting React. Return an explicit page count and a valid page number.

</details>
<details>
<summary>Hint 2: empty results</summary>

Use one empty UI page even when there are zero rows. Disable both page controls
and show "No tasks match"; don't display a negative page or "page 1 of 0".

</details>
<details>
<summary>Solution: app/interview-lab/table-model.ts</summary>

```ts
export type LabTask = { id: string; title: string; done: boolean };
export type Direction = "asc" | "desc";

export const initialLabTasks: LabTask[] = [
  { id: "l1", title: "Learn React state", done: false },
  { id: "l2", title: "Practice effects", done: true },
  { id: "l3", title: "Write component tests", done: false },
  { id: "l4", title: "Build accessible forms", done: false },
  { id: "l5", title: "Review TypeScript", done: true },
  { id: "l6", title: "Profile a React list", done: false },
  { id: "l7", title: "Explain derived state", done: true },
];

export function getTaskPage(
  tasks: readonly LabTask[],
  query: string,
  direction: Direction,
  page: number,
  pageSize: number,
) {
  if (!Number.isInteger(page) || page < 1 ||
      !Number.isInteger(pageSize) || pageSize < 1) {
    throw new RangeError("Page and page size must be positive integers");
  }
  const needle = query.trim().toLowerCase();
  const ordered = tasks
    .filter((task) => task.title.toLowerCase().includes(needle))
    .sort((a, b) => {
      const byTitle = a.title.localeCompare(b.title) || a.id.localeCompare(b.id);
      return direction === "asc" ? byTitle : -byTitle;
    });
  const pageCount = Math.max(1, Math.ceil(ordered.length / pageSize));
  const currentPage = Math.min(page, pageCount);
  const start = (currentPage - 1) * pageSize;
  return {
    rows: ordered.slice(start, start + pageSize),
    total: ordered.length,
    currentPage,
    pageCount,
  };
}
```

</details>
<details>
<summary>Solution: app/interview-lab/TaskTable.tsx</summary>

```tsx
"use client";

import { useState } from "react";
import { getTaskPage, initialLabTasks, type Direction } from "./table-model";

export default function TaskTable() {
  const [query, setQuery] = useState("");
  const [direction, setDirection] = useState<Direction>("asc");
  const [page, setPage] = useState(1);
  const [pageSize, setPageSize] = useState(3);
  const view = getTaskPage(initialLabTasks, query, direction, page, pageSize);

  return (
    <section aria-labelledby="table-heading">
      <h2 id="table-heading">Task table</h2>
      <label htmlFor="table-search">Filter task titles</label>
      <input
        id="table-search"
        value={query}
        onChange={(event) => {
          setQuery(event.target.value);
          setPage(1);
        }}
      />
      <label htmlFor="page-size">Rows per page</label>
      <select
        id="page-size"
        value={pageSize}
        onChange={(event) => {
          setPageSize(Number(event.target.value));
          setPage(1);
        }}
      >
        {[3, 5, 10].map((size) => <option key={size}>{size}</option>)}
      </select>
      <p role="status">{view.total} matching tasks</p>
      <div style={{ overflowX: "auto" }}>
        <table>
          <caption>Interview practice tasks</caption>
          <thead>
            <tr>
              <th scope="col" aria-sort={direction === "asc" ? "ascending" : "descending"}>
                <button
                  type="button"
                  onClick={() => {
                    setDirection((old) => old === "asc" ? "desc" : "asc");
                    setPage(1);
                  }}
                >
                  Sort by title
                </button>
              </th>
              <th scope="col">Status</th>
            </tr>
          </thead>
          <tbody>
            {view.rows.map((task) => (
              <tr key={task.id}>
                <td>{task.title}</td>
                <td>{task.done ? "Done" : "Open"}</td>
              </tr>
            ))}
            {view.total === 0 && (
              <tr><td colSpan={2}>No tasks match.</td></tr>
            )}
          </tbody>
        </table>
      </div>
      <nav aria-label="Task pages">
        <button
          type="button"
          disabled={view.currentPage === 1}
          onClick={() => setPage(view.currentPage - 1)}
        >Previous</button>
        <span> Page {view.currentPage} of {view.pageCount} </span>
        <button
          type="button"
          disabled={view.currentPage === view.pageCount}
          onClick={() => setPage(view.currentPage + 1)}
        >Next</button>
      </nav>
    </section>
  );
}
```

</details>

Create `app/interview-lab/page.tsx` to mount the first exercise. This page
imports a Client Component; the page itself need not have `"use client"`.

```tsx
import TaskTable from "./TaskTable";

export default function InterviewLabPage() {
  return <main><h1>React interview lab</h1><TaskTable /></main>;
}
```

```mermaid
sequenceDiagram
    participant U as User
    participant C as Table component
    participant M as Pure model
    U->>C: Change filter on page two
    C->>C: Update query and reset page to one
    C->>M: Calculate filtered sorted page
    M-->>C: Rows, total, valid page
    C-->>U: Updated table and disabled boundary buttons
```

### Check it works, debug it, and explain it

Run `npm run dev`, then open `/interview-lab`. Expect seven initial matches,
three visible rows, Previous disabled, and Next enabled. Search `react`:
expect two matches. Search a nonsense title: expect zero matches and both
buttons disabled. Clear it, sort twice, and confirm source data is unchanged.
Use Tab, Space/Enter, and the select without a mouse. At 320 CSS pixels and
200% zoom, controls must remain reachable; only the table container may scroll.

**Debug exercise:** replace `key={task.id}` with an index and add a local,
uncontrolled note input to each row. Sort the table. Why do notes attach to
the wrong tasks? **Answer:** index keys identify positions, not records.

#### Interview questions

1. **Why not keep filtered rows in state?**
   **Interview-ready answer:** "They are determined by source rows and filter
   state, so I calculate them rather than synchronize another copy."
   **Example:** one query change immediately determines the displayed count.
   **Senior follow-up:** discuss server pagination when the dataset is too
   large to ship to the browser.
2. **Does `.sort()` mutate state?**
   **Interview-ready answer:** "It mutates the array it receives. Here,
   `.filter()` already created a new array before sorting."
   **Example:** sorting directly on a state array would break immutability.
   **Senior follow-up:** deterministic tie-breakers matter for pagination.
3. **Why reset page in an event handler?**
   **Interview-ready answer:** "The filter change is the event causing the
   reset; I don't need an effect and a second render to synchronize it."
   **Example:** search from page three returns to page one.
   **Senior follow-up:** clamp derived page bounds if data changes externally.
4. **How do you make a table accessible?**
   **Interview-ready answer:** "Use actual table semantics, column headers,
   named controls, and a meaningful sort state."
   **Example:** the sortable header exposes `aria-sort`.
   **Senior follow-up:** keyboard testing and assistive-technology testing
   complement, rather than replace, semantic markup.

**Cost:** filtering is `O(n)`, sorting is `O(n log n)` worst case, and the
filtered array uses `O(n)` memory. Only the current page is rendered. Don't add
memoization before measuring.

**Exit:** rebuild filtering without notes; explain empty-result behavior;
verify no source mutation. **Suggested commit:** `learn: build interview task table`.

<a id="step-12-interview-async"></a>
## Step 12 - Async autocomplete without stale-result bugs

**Starting point:** Step 11 runs. **Goal:** type a task title, see debounced
suggestions, select with mouse or keyboard, and recover from a failed request.

[Previous](#step-11-interview-table) | [Roadmap](#interview-extension-roadmap) |
[Next](#step-13-interview-modal)

### Learning objectives and concepts

- **Debounce:** wait for a pause in typing before starting a request.
- **AbortController:** request cancellation when work is no longer needed.
- **Stale response:** an old request that resolves after a newer search.
- **Runtime validation:** TypeScript types alone don't validate JSON.
- **Combobox:** an input with associated selectable suggestions. Focus stays
  on the input while `aria-activedescendant` names the active option.

**Pattern to remember:** "Delay, cancel, validate, and commit only if current."
Cancellation and stale-result guards are complementary: aborting does not
guarantee every already-running async operation stops immediately.

```mermaid
flowchart LR
    Input[Query changes] --> Cleanup[Clean up old timer and request]
    Cleanup --> Wait[Wait 300 ms]
    Wait --> Fetch[Fetch local API]
    Fetch --> Validate[Validate status and JSON]
    Validate --> Current{Still current?}
    Current -->|yes| Show[Show results, empty state, or error]
    Current -->|no| Ignore[Discard stale completion]
```

### Practice before the solution

1. Sketch idle, waiting, loading, success/empty, error, and dismissed states.
2. Add a timer and cancel it when the query changes.
3. Abort the previous request and prevent its completion from changing the UI.
4. Model errors as visible UI, not empty success results.
5. Add ArrowUp/ArrowDown, Enter, Escape, labels, and a retry button.

<details>
<summary>Hint 1: associate state with the request</summary>

Store the query and retry attempt with a result. Only show it when it matches
the current input; this hides stale suggestions even before the next effect runs.

</details>
<details>
<summary>Hint 2: preserve input focus</summary>

Use listbox options with an active index while focus remains on the combobox.
Prevent option mouse-down from moving focus before the click selects it.

</details>

The small API below is a **read-only, deterministic fixture**. It uses no real
database, user data, or credentials. Query `error` deliberately returns 503.
Production APIs also need authorization, resource limits, and observability.

<details>
<summary>Solution: app/api/interview-tasks/route.ts</summary>

```ts
import { initialLabTasks } from "../../interview-lab/table-model";

export async function GET(request: Request) {
  const query = new URL(request.url).searchParams.get("q")?.trim() ?? "";
  if (query.length > 80) {
    return Response.json({ error: "Query is too long" }, { status: 400 });
  }
  if (query.toLowerCase() === "error") {
    return Response.json({ error: "Demo service unavailable" }, { status: 503 });
  }
  const tasks = initialLabTasks
    .filter((task) => task.title.toLowerCase().includes(query.toLowerCase()))
    .slice(0, 5);
  return Response.json(tasks);
}
```

</details>
<details>
<summary>Solution: app/interview-lab/search-api.ts</summary>

```ts
export type Suggestion = { id: string; title: string };

function isSuggestion(value: unknown): value is Suggestion {
  return typeof value === "object" && value !== null &&
    "id" in value && typeof value.id === "string" &&
    "title" in value && typeof value.title === "string";
}

export async function loadSuggestions(
  query: string,
  signal: AbortSignal,
): Promise<Suggestion[]> {
  const response = await fetch(
    `/api/interview-tasks?q=${encodeURIComponent(query)}`,
    { signal },
  );
  if (!response.ok) {
    throw new Error(`Search failed (${response.status}). Please retry.`);
  }
  const data: unknown = await response.json();
  if (!Array.isArray(data) || !data.every(isSuggestion)) {
    throw new Error("Search returned an unexpected response.");
  }
  if (new Set(data.map((item) => item.id)).size !== data.length) {
    throw new Error("Search returned duplicate task IDs.");
  }
  return data;
}
```

</details>
<details>
<summary>Solution: app/interview-lab/AsyncTaskSearch.tsx</summary>

```tsx
"use client";

import { useEffect, useId, useState } from "react";
import { loadSuggestions, type Suggestion } from "./search-api";

type SearchState =
  | { term: string; attempt: number; status: "loading" }
  | { term: string; attempt: number; status: "success"; items: Suggestion[] }
  | { term: string; attempt: number; status: "error"; message: string };

export default function AsyncTaskSearch() {
  const baseId = useId();
  const [query, setQuery] = useState("");
  const [attempt, setAttempt] = useState(0);
  const [state, setState] = useState<SearchState | null>(null);
  const [activeIndex, setActiveIndex] = useState(-1);
  const [dismissed, setDismissed] = useState(false);
  const [selected, setSelected] = useState("");
  const term = query.trim();

  useEffect(() => {
    if (!term || dismissed) return;
    const controller = new AbortController();
    let current = true;
    const timer = setTimeout(async () => {
      setState({ term, attempt, status: "loading" });
      try {
        const items = await loadSuggestions(term, controller.signal);
        if (current) setState({ term, attempt, status: "success", items });
      } catch (error) {
        if (!current) return;
        setState({
          term, attempt, status: "error",
          message: error instanceof Error ? error.message : "Search failed.",
        });
      }
    }, 300);
    return () => {
      current = false;
      clearTimeout(timer);
      controller.abort();
    };
  }, [term, attempt, dismissed]);

  const view = state?.term === term && state.attempt === attempt ? state : null;
  const items = view?.status === "success" && !dismissed ? view.items : [];
  const expanded = items.length > 0;
  const activeId = activeIndex >= 0 && activeIndex < items.length
    ? `${baseId}-option-${activeIndex}` : undefined;
  const message = !term || dismissed ? ""
    : !view ? "Waiting for typing to pause..."
    : view.status === "loading" ? "Searching..."
    : view.status === "success" ? `${view.items.length} suggestions`
    : "";

  function choose(item: Suggestion) {
    setQuery(item.title);
    setSelected(item.title);
    setDismissed(true);
    setActiveIndex(-1);
  }

  return (
    <section
      aria-labelledby={`${baseId}-heading`}
      onBlur={(event) => {
        if (!event.currentTarget.contains(event.relatedTarget)) {
          setDismissed(true);
          setActiveIndex(-1);
        }
      }}
    >
      <h2 id={`${baseId}-heading`}>Async task search</h2>
      <label htmlFor={`${baseId}-input`}>Search tasks</label>
      <input
        id={`${baseId}-input`}
        role="combobox"
        aria-autocomplete="list"
        aria-expanded={expanded}
        aria-controls={`${baseId}-list`}
        aria-activedescendant={activeId}
        aria-describedby={`${baseId}-status`}
        autoComplete="off"
        maxLength={80}
        value={query}
        onChange={(event) => {
          setQuery(event.target.value);
          setActiveIndex(-1);
          setDismissed(false);
          setSelected("");
        }}
        onFocus={() => setDismissed(false)}
        onKeyDown={(event) => {
          if (event.key === "Escape") {
            setDismissed(true);
            setActiveIndex(-1);
          } else if (items.length && event.key === "ArrowDown") {
            event.preventDefault();
            setActiveIndex((old) => (old + 1) % items.length);
          } else if (items.length && event.key === "ArrowUp") {
            event.preventDefault();
            setActiveIndex((old) => old <= 0 ? items.length - 1 : old - 1);
          } else if (event.key === "Enter" && activeIndex >= 0 && items[activeIndex]) {
            event.preventDefault();
            choose(items[activeIndex]);
          }
        }}
      />
      <p id={`${baseId}-status`} role="status">{message}</p>
      <ul id={`${baseId}-list`} role="listbox" aria-label="Task suggestions" hidden={!expanded}>
        {items.map((item, index) => (
          <li
            id={`${baseId}-option-${index}`}
            key={item.id}
            role="option"
            aria-selected={activeIndex === index}
            onMouseDown={(event) => event.preventDefault()}
            onClick={() => choose(item)}
            style={{ background: activeIndex === index ? "#ddd" : undefined }}
          >{item.title}</li>
        ))}
      </ul>
      {!dismissed && view?.status === "success" && !view.items.length && <p>No tasks found.</p>}
      {!dismissed && view?.status === "error" && (
        <div>
          <p role="alert">{view.message}</p>
          <button type="button" onClick={() => {
            setDismissed(false);
            setAttempt((old) => old + 1);
          }}>Retry search</button>
        </div>
      )}
      <p role="status">{selected ? `Selected: ${selected}` : ""}</p>
    </section>
  );
}
```

</details>

Update `app/interview-lab/page.tsx` for this milestone:

```tsx
import TaskTable from "./TaskTable";
import AsyncTaskSearch from "./AsyncTaskSearch";

export default function InterviewLabPage() {
  return (
    <main>
      <h1>React interview lab</h1>
      <TaskTable />
      <AsyncTaskSearch />
    </main>
  );
}
```

```mermaid
sequenceDiagram
    participant U as User
    participant C as Search component
    participant S as API
    U->>C: Type react and pause
    C->>S: Start request A after debounce
    U->>C: Replace with typescript
    C->>C: Hide old suggestions and clean up A
    C->>S: Start request B after debounce
    S-->>C: B returns
    C-->>U: Current suggestions
    S-->>C: A completes late if cancellation was ineffective
    C->>C: Current guard discards A
```

### Check it works, debug it, and explain it

Type `react`: expect two suggestions after the delay. ArrowDown selects an
active option; Enter announces selection without moving focus out of the
input. Escape closes suggestions. Click an option and verify it selects before
blur. Type `zzzz`: expect an empty state, not an error. Type `error`: expect an
alert and Retry search; retries intentionally fail until the query changes.
Clearing the field must clear old errors/results immediately.

Use DevTools network throttling to explore races; deterministic tests in
Step 14 deliberately resolve requests in reverse order. A timer cleanup only
prevents requests that haven't started. Request cleanup handles in-flight work.

**Debug exercise:** remove the `current` guard while a mocked transport ignores
abort. **Answer:** an old completion can overwrite newer state. Query-keyed
display helps, but stale completion should not replace stored current results.

#### Interview questions

1. **Debounce versus cancellation?**
   **Interview-ready answer:** "Debounce reduces request starts; cancellation
   stops obsolete in-flight work where the transport supports it."
   **Example:** rapid typing cancels timers before any fetch begins.
   **Senior follow-up:** neither replaces server-side rate limits.
2. **Why check `response.ok` and validate JSON?**
   **Interview-ready answer:** "HTTP failures can still resolve fetch, and a
   TypeScript annotation cannot verify untrusted runtime data."
   **Example:** a 503 must render an error, not suggestions.
   **Senior follow-up:** production API clients may use a shared schema library.
3. **Why is the cleanup flag local to the effect?**
   **Interview-ready answer:** "Each request generation owns a separate flag,
   so its cleanup invalidates exactly that generation."
   **Example:** A resolves after B but cannot commit.
   **Senior follow-up:** include every reactive value used by the effect;
   never suppress dependency warnings to control scheduling.
4. **How is the combobox keyboard accessible?**
   **Interview-ready answer:** "Focus stays in the input; arrow keys change the
   active option, Enter selects, and Escape dismisses."
   **Example:** `aria-activedescendant` references a mounted option ID.
   **Senior follow-up:** native browser and screen-reader testing are still
   required; ARIA attributes alone don't implement interaction.

**Cost:** fixture search is `O(n)`; each UI response contains at most five
suggestions. The client keeps one result set. Debouncing reduces calls, not
the server's per-call work. Never memoize a fetch as a correctness mechanism.

**Exit:** demonstrate success, empty, error/retry, clear, stale response, and
keyboard selection. **Suggested commit:** `learn: handle async search safely`.

<a id="step-13-interview-modal"></a>
## Step 13 - Accessible modal, focus, refs, and validation

**Time:** 90-120 minutes. **Starting point:** Steps 11-12 work.
**Goal:** open a named modal, validate a title, and return focus when it closes.

[Previous](#step-12-interview-async) | [Roadmap](#interview-extension-roadmap) |
[Next](#step-14-interview-testing)

### Learning objectives and concepts

- **Ref:** a stable holder for an imperative browser handle, not render state.
- **Modal dialog:** blocks background interaction until dismissed.
- **Focus management:** intentionally choose where keyboard input goes.
- **Validation:** explain an invalid value with visible, associated text.

**What:** create a draft title in a dialog. **Why:** refs, forms, and keyboard
behavior are often missing from state-only tutorials. **How:** use native
`<dialog>.showModal()` rather than recreate focus trapping and inert background
behavior in a styled `div`. Use React state for the title/error that render.

The demo only shows the last accepted draft; it does **not** persist a task,
call the server, or update the table. That keeps the focus contract independent
of storage. A production form would also validate on the server.

**Pattern to remember:** "Name it, focus it, validate it, close it, return focus."

```mermaid
flowchart TD
    Open[Activate trigger] --> Native[showModal]
    Native --> Focus[Focus title input]
    Focus --> Edit[Edit controlled draft]
    Edit --> Valid{Trimmed length at least three?}
    Valid -->|no| Error[Show error and focus field]
    Error --> Edit
    Valid -->|yes| Save[Accept local draft]
    Focus --> Cancel[Cancel or Escape]
    Save --> Close[Close dialog]
    Cancel --> Close
    Close --> Return[Return focus to trigger]
```

### Practice before the solution

1. Make a trigger, a dialog named by its heading, a labeled input, and Cancel.
2. Keep the dialog node in a ref. Try `showModal()`, not the `open` attribute.
3. Focus the input on open and the trigger on close, including Escape.
4. Reject whitespace-only titles and keep the modal open on validation failure.
5. Demonstrate Tab/Shift+Tab without reaching the background page.

<details>
<summary>Hint: one source of truth for open state</summary>

This small example uses the dialog element's own open state. It doesn't also
store a React `isOpen` flag that could get out of sync when Escape closes it.
If a parent must control `isOpen`, explicitly synchronize the native element
and handle its close event; pair any effect setup with cleanup.

</details>
<details>
<summary>Solution: app/interview-lab/DraftDialog.tsx</summary>

```tsx
"use client";

import { useId, useRef, useState } from "react";

export default function DraftDialog() {
  const id = useId();
  const dialogRef = useRef<HTMLDialogElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);
  const triggerRef = useRef<HTMLButtonElement>(null);
  const [title, setTitle] = useState("");
  const [error, setError] = useState("");
  const [acceptedTitle, setAcceptedTitle] = useState("");

  function openDialog() {
    setTitle("");
    setError("");
    const dialog = dialogRef.current;
    if (dialog && !dialog.open) {
      dialog.showModal();
      inputRef.current?.focus();
    }
  }

  return (
    <section aria-labelledby={`${id}-section`}>
      <h2 id={`${id}-section`}>Accessible draft dialog</h2>
      <button ref={triggerRef} type="button" onClick={openDialog}>
        Create draft
      </button>
      <dialog
        ref={dialogRef}
        aria-labelledby={`${id}-heading`}
        aria-describedby={`${id}-description`}
        onClose={() => triggerRef.current?.focus()}
      >
        <h3 id={`${id}-heading`}>New task draft</h3>
        <p id={`${id}-description`}>Save a local practice title, or cancel.</p>
        <form
          noValidate
          onSubmit={(event) => {
            event.preventDefault();
            const trimmed = title.trim();
            if (trimmed.length < 3) {
              setError("Enter a title with at least 3 characters after trimming.");
              inputRef.current?.focus();
              return;
            }
            setAcceptedTitle(trimmed);
            dialogRef.current?.close();
          }}
        >
          <label htmlFor={`${id}-title`}>Draft title</label>
          <input
            ref={inputRef}
            id={`${id}-title`}
            value={title}
            maxLength={80}
            required
            aria-invalid={Boolean(error)}
            aria-describedby={error ? `${id}-error` : undefined}
            onChange={(event) => {
              setTitle(event.target.value);
              setError("");
            }}
          />
          {error && <p id={`${id}-error`} role="alert">{error}</p>}
          <button type="submit">Save draft</button>
          <button type="button" onClick={() => dialogRef.current?.close()}>
            Cancel
          </button>
        </form>
      </dialog>
      <p role="status">{acceptedTitle ? `Last draft: ${acceptedTitle}` : "No draft saved."}</p>
    </section>
  );
}
```

</details>

`noValidate` deliberately uses our custom validation message instead of native
browser bubbles; `required` still communicates that the input is required.
`aria-invalid` and `aria-describedby` associate the visible error with the field.
The custom length requirement applies **after trimming**; `maxLength` caps
input length. A ref change does not cause a render; changing `title` does.

**Browser support assumption:** a modern browser with native `HTMLDialogElement`
support. This lesson does not supply a legacy-browser fallback. Do not mix
`open={...}` with `showModal()`; a non-modal open dialog is a different state.
The native element handles modal focus containment, background inertness, and
Escape. No document-level key listener or custom focus trap is needed here.
Unmounting removes this native dialog with its component; if you add external
listeners or scroll locks later, those resources need explicit cleanup.

Update the practice page:

```tsx
import TaskTable from "./TaskTable";
import AsyncTaskSearch from "./AsyncTaskSearch";
import DraftDialog from "./DraftDialog";

export default function InterviewLabPage() {
  return (
    <main>
      <h1>React interview lab</h1>
      <TaskTable />
      <AsyncTaskSearch />
      <DraftDialog />
    </main>
  );
}
```

```mermaid
sequenceDiagram
    participant U as Keyboard user
    participant R as React component
    participant D as Native dialog
    U->>R: Activate Create draft
    R->>D: showModal and focus input
    D-->>U: Named modal, background inert
    U->>R: Submit invalid title
    R-->>U: Associated error, input focused
    U->>D: Press Escape
    D->>R: close event
    R-->>U: Trigger regains focus
```

### Check it works, debug it, and explain it

With `npm run dev`, use only the keyboard at `/interview-lab`: Tab to Create
draft, press Enter, type two spaces, and submit. Expect an error and input
focus. Enter a valid title and submit: expect a closed dialog, confirmation,
and trigger focus. Reopen, Cancel, and reopen/Escape: both restore focus.
While open, cycle Tab and Shift+Tab; background controls must not receive focus.
Verify the dialog's accessible name in browser accessibility tools; test with
your supported screen reader before treating the accessibility review as complete.

**Debug exercise:** replace `<button type="button">Cancel</button>` with a
button without `type`. **Answer:** inside a form it submits by default; cancel
can unexpectedly run validation or save. Also try `show()` instead of
`showModal()` and identify the missing modal behavior.

#### Interview questions

1. **Why a ref instead of state for the DOM node?**
   **Interview-ready answer:** "The node is an imperative handle; it doesn't
   represent UI data. A ref persists between renders without triggering one."
   **Example:** `inputRef.current?.focus()` directs keyboard input.
   **Senior follow-up:** don't use refs to hide data that should update the UI.
2. **Why not make a modal from a fixed-position div?**
   **Interview-ready answer:** "Visual position doesn't implement dialog
   semantics, background inertness, or keyboard focus management."
   **Example:** `showModal()` supplies those browser behaviors.
   **Senior follow-up:** complex products can use a well-tested accessible
   dialog library; still verify naming and focus behavior.
3. **Is client-side validation enough?**
   **Interview-ready answer:** "It improves feedback but is not a trusted
   boundary. A real write must validate and authorize on the server too."
   **Example:** this local draft is not a server task creation endpoint.
   **Senior follow-up:** return useful field errors without revealing internals.
4. **Do I need an effect to open the dialog?**
   **Interview-ready answer:** "Not for this user event; the handler can call
   the native API directly. An externally controlled open prop needs explicit
   synchronization."
   **Example:** Escape is handled by the browser and the close event.
   **Senior follow-up:** don't maintain two conflicting open-state owners.

**Cost:** constant-size component state and DOM. Validation is `O(L)` to trim
a title of length L; focus correctness matters more than micro-optimization.
**Exit:** test open, invalid submit, valid submit, Cancel, Escape, Tab loop,
and focus return. **Suggested commit:** `learn: build a keyboard accessible dialog`.

<a id="step-14-interview-testing"></a>
## Step 14 - Test behavior, async ordering, and browser interaction

**Time:** 2-3 hours. **Starting point:** Steps 11-13.
**Goal:** prove UI behavior rather than assert internal state variables.

[Previous](#step-13-interview-modal) | [Roadmap](#interview-extension-roadmap) |
[Next](#step-15-interview-performance)

### Learning objectives and concepts

- **Unit test:** verify a pure calculation, such as pagination.
- **Component/integration test:** render a component, interact with controls,
  and observe the DOM across state and network boundaries.
- **Browser/E2E check:** verify real platform behavior, such as dialog focus.
- **Deterministic race:** control response ordering instead of hoping a slow
  network reproduces a bug.

**What:** test our table and async search with Vitest and Testing Library.
**Why:** implementation details can change while user-visible behavior stays
the same. **How:** query named controls by role, use user-like interactions,
and control time/responses only where timing is part of the requirement.

**Pattern to remember:** "Arrange the boundary, act like a user, assert the result."

```mermaid
flowchart TD
    Pure[Pure pagination helper] --> Unit[Fast unit tests]
    Component[Input, state, fetch and DOM] --> Integration[Component integration tests]
    Native[Real browser focus and dialog] --> Browser[Browser checks]
    Unit --> Confidence[Complementary confidence]
    Integration --> Confidence
    Browser --> Confidence
```

### 1. Attempt a test before installing the solution

Write down three failures worth catching: page bounds after filtering, a 503
treated as success, and request A overwriting request B. Predict which layer
can prove each. Try writing one test name and its observable assertion first.

<details>
<summary>Hint: an API mock must not erase the bug</summary>

A race test should deliberately ignore abort and resolve B before A. Otherwise
a transport mock that always cancels A can hide a missing stale-response guard.
Use fake timers for the debounce, not arbitrary sleep durations.

</details>

### 2. Add the test runner in your learner app

These are **opt-in learner changes**, not changes made to your app by this
document. Run inside your app, using Node.js 24.15+ for this recipe. The major
versions below intentionally use Vitest 4 and jsdom 27 rather than silently
following a future major release's runtime requirements.

```bash
node --version
npm install -D vitest@4 @vitejs/plugin-react@5 jsdom@27 \
  @testing-library/react@16 @testing-library/dom@10 \
  @testing-library/user-event@14 @testing-library/jest-dom@6
```

Create `vitest.config.mts`:

```ts
import { defineConfig } from "vitest/config";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  test: {
    environment: "jsdom",
    setupFiles: ["./vitest.setup.ts"],
    include: ["app/interview-lab/**/*.test.{ts,tsx}"],
  },
});
```

Create `vitest.setup.ts`:

```ts
import "@testing-library/jest-dom/vitest";
```

Use explicit relative imports in this exercise; no additional path-alias
plugin is needed. Keep existing scripts in `package.json`; **add** only this
entry inside its existing `scripts` object:

```json
"test:interview": "vitest run"
```

This is a JSON property fragment, not a replacement for the manifest.

### 3. Add complete tests

<details>
<summary>Solution: app/interview-lab/interview.test.tsx</summary>

```tsx
import { StrictMode } from "react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { act, cleanup, fireEvent, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { getTaskPage, initialLabTasks } from "./table-model";
import { loadSuggestions } from "./search-api";
import TaskTable from "./TaskTable";
import AsyncTaskSearch from "./AsyncTaskSearch";

afterEach(() => {
  cleanup();
  vi.useRealTimers();
  vi.unstubAllGlobals();
  vi.restoreAllMocks();
});

function response(items: unknown) {
  return new Response(JSON.stringify(items), {
    headers: { "Content-Type": "application/json" },
  });
}

function deferred<T>() {
  let resolve!: (value: T) => void;
  const promise = new Promise<T>((done) => { resolve = done; });
  return { promise, resolve };
}

async function passDebounce() {
  await act(async () => { await vi.advanceTimersByTimeAsync(300); });
}

describe("table contract", () => {
  it("sorts without mutating source rows and clamps a large page", () => {
    const original = initialLabTasks.map((task) => task.id);
    const view = getTaskPage(initialLabTasks, "", "asc", 99, 3);
    expect(view.currentPage).toBe(3);
    expect(view.rows).toHaveLength(1);
    expect(initialLabTasks.map((task) => task.id)).toEqual(original);
    const descending = getTaskPage(initialLabTasks, "", "desc", 1, 10);
    expect(descending.rows.map((task) => task.title)).toEqual(
      getTaskPage(initialLabTasks, "", "asc", 1, 10).rows
        .map((task) => task.title).reverse(),
    );
  });

  it("defines empty results and rejects invalid pagination inputs", () => {
    const view = getTaskPage([], "missing", "asc", 1, 3);
    expect(view).toMatchObject({ rows: [], total: 0, currentPage: 1, pageCount: 1 });
    expect(() => getTaskPage([], "", "asc", 1, 0)).toThrow(RangeError);
    expect(() => getTaskPage([], "", "asc", 0.5, 3)).toThrow(RangeError);
  });

  it("filters case-insensitively and resets a later page", async () => {
    const user = userEvent.setup();
    render(<TaskTable />);
    await user.click(screen.getByRole("button", { name: "Next" }));
    expect(screen.getByText("Page 2 of 3")).toBeInTheDocument();
    await user.type(screen.getByLabelText("Filter task titles"), " REACT");
    expect(screen.getByText("Page 1 of 1")).toBeInTheDocument();
    expect(screen.getByText("2 matching tasks")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Next" })).toBeDisabled();
    await user.clear(screen.getByLabelText("Filter task titles"));
    await user.type(screen.getByLabelText("Filter task titles"), "zzzz");
    expect(screen.getByText("No tasks match.")).toBeInTheDocument();
  });
});

describe("HTTP boundary", () => {
  it("encodes the query and validates a successful response", async () => {
    const transport = vi.fn().mockResolvedValue(response([{ id: "1", title: "React" }]));
    vi.stubGlobal("fetch", transport);
    const signal = new AbortController().signal;
    expect(await loadSuggestions("react & types", signal)).toEqual([{ id: "1", title: "React" }]);
    expect(transport).toHaveBeenCalledWith(
      "/api/interview-tasks?q=react%20%26%20types", { signal },
    );
  });

  it("turns an HTTP failure into an explicit error", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(new Response("down", { status: 503 })));
    await expect(loadSuggestions("react", new AbortController().signal)).rejects.toThrow("503");
  });

  it("rejects malformed or duplicate-ID payloads", async () => {
    const transport = vi.fn()
      .mockResolvedValueOnce(response([{ id: 1, title: "bad" }]))
      .mockResolvedValueOnce(response([{ id: "1", title: "a" }, { id: "1", title: "b" }]));
    vi.stubGlobal("fetch", transport);
    await expect(loadSuggestions("a", new AbortController().signal)).rejects.toThrow("unexpected");
    await expect(loadSuggestions("b", new AbortController().signal)).rejects.toThrow("duplicate");
  });
});

describe("async search behavior", () => {
  it("debounces rapid changes, supports selection, and clears old results", async () => {
    vi.useFakeTimers();
    const transport = vi.fn().mockResolvedValue(response([{ id: "1", title: "Learn React" }]));
    vi.stubGlobal("fetch", transport);
    render(<AsyncTaskSearch />);
    const input = screen.getByRole("combobox", { name: "Search tasks" });
    fireEvent.change(input, { target: { value: "r" } });
    await act(async () => { await vi.advanceTimersByTimeAsync(299); });
    expect(transport).not.toHaveBeenCalled();
    fireEvent.change(input, { target: { value: "react" } });
    await passDebounce();
    expect(transport).toHaveBeenCalledTimes(1);
    fireEvent.keyDown(input, { key: "ArrowDown" });
    expect(screen.getByRole("option", { name: "Learn React" })).toHaveAttribute("aria-selected", "true");
    fireEvent.keyDown(input, { key: "Enter" });
    expect(screen.getByText("Selected: Learn React")).toBeInTheDocument();
    expect(input).toHaveAttribute("aria-expanded", "false");
    fireEvent.change(input, { target: { value: "" } });
    expect(screen.queryByText("Selected: Learn React")).not.toBeInTheDocument();
    expect(screen.queryByRole("option")).not.toBeInTheDocument();
  });

  it("keeps B even if aborted A resolves after B", async () => {
    vi.useFakeTimers();
    const a = deferred<Response>();
    const b = deferred<Response>();
    const transport = vi.fn().mockReturnValueOnce(a.promise).mockReturnValueOnce(b.promise);
    vi.stubGlobal("fetch", transport);
    render(<StrictMode><AsyncTaskSearch /></StrictMode>);
    const input = screen.getByRole("combobox");
    fireEvent.change(input, { target: { value: "alpha" } });
    await passDebounce();
    const options = transport.mock.calls[0][1] as RequestInit;
    fireEvent.change(input, { target: { value: "beta" } });
    expect(options.signal?.aborted).toBe(true);
    await passDebounce();
    await act(async () => { b.resolve(response([{ id: "b", title: "Beta" }])); });
    expect(screen.getByRole("option", { name: "Beta" })).toBeInTheDocument();
    await act(async () => { a.resolve(response([{ id: "a", title: "Alpha" }])); });
    expect(screen.getByRole("option", { name: "Beta" })).toBeInTheDocument();
    expect(screen.queryByRole("option", { name: "Alpha" })).not.toBeInTheDocument();
  });

  it("shows loading, handles an HTTP failure, and retries", async () => {
    vi.useFakeTimers();
    const pending = deferred<Response>();
    const transport = vi.fn().mockReturnValueOnce(pending.promise)
      .mockResolvedValueOnce(response([]));
    vi.stubGlobal("fetch", transport);
    render(<AsyncTaskSearch />);
    fireEvent.change(screen.getByRole("combobox"), { target: { value: "react" } });
    await passDebounce();
    expect(screen.getByText("Searching...")).toBeInTheDocument();
    await act(async () => { pending.resolve(new Response("down", { status: 503 })); });
    expect(screen.getByRole("alert")).toHaveTextContent("503");
    fireEvent.click(screen.getByRole("button", { name: "Retry search" }));
    await passDebounce();
    expect(transport).toHaveBeenCalledTimes(2);
    expect(screen.getByText("No tasks found.")).toBeInTheDocument();
    expect(screen.queryByRole("alert")).not.toBeInTheDocument();
  });

  it("surfaces an actual rejected fetch rather than a success-shaped empty list", async () => {
    vi.useFakeTimers();
    vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new Error("Network offline")));
    render(<AsyncTaskSearch />);
    fireEvent.change(screen.getByRole("combobox"), { target: { value: "react" } });
    await passDebounce();
    expect(screen.getByRole("alert")).toHaveTextContent("Network offline");
    expect(screen.queryByText("No tasks found.")).not.toBeInTheDocument();
  });

  it("cancels the timer on unmount and aborts in-flight work", async () => {
    vi.useFakeTimers();
    const pending = deferred<Response>();
    const transport = vi.fn().mockReturnValue(pending.promise);
    vi.stubGlobal("fetch", transport);
    const first = render(<AsyncTaskSearch />);
    fireEvent.change(screen.getByRole("combobox"), { target: { value: "one" } });
    first.unmount();
    await passDebounce();
    expect(transport).not.toHaveBeenCalled();
    const second = render(<AsyncTaskSearch />);
    fireEvent.change(screen.getByRole("combobox"), { target: { value: "two" } });
    await passDebounce();
    const options = transport.mock.calls[0][1] as RequestInit;
    second.unmount();
    expect(options.signal?.aborted).toBe(true);
    await act(async () => { pending.resolve(response([{ id: "2", title: "Two" }])); });
    expect(screen.queryByRole("combobox")).not.toBeInTheDocument();
  });
});
```

</details>

Run the focused checks from your app root:

```bash
npm run test:interview
npx tsc --noEmit
```

Expect 11 passing tests. Fake timers isolate the 300 ms policy. `fireEvent`
is used deliberately in those timing-sensitive tests; the table uses
`userEvent` for realistic typing/click sequences. Restore globals, timers, and
mounted trees between tests. Don't assert exact render counts: development
Strict Mode and future optimizations can change them without breaking behavior.

### 4. Verify native browser behavior separately

jsdom isn't a full browser. These tests do **not** prove focus trapping,
background inertness, dialog Escape, actual network routing, App Router
navigation, or async Server Component behavior.

Run `npm run dev` and use this acceptance checklist on `/interview-lab`.
Automate it with Playwright/Cypress in a project that already has an E2E setup;
do not stub `showModal()` and then claim browser focus behavior was verified.

- [ ] Table: change sort/size, move pages, filter to zero results and clear.
- [ ] Search: type `react`, ArrowDown, Enter; then Escape on another search.
- [ ] Search: click a result without blur losing selection; Tab away closes it.
- [ ] Search: type `error`, Tab to Retry search and activate it; UI stays usable.
- [ ] Dialog: initial focus, visible validation, save, Cancel, Escape, focus return.
- [ ] Dialog: Tab and Shift+Tab cannot reach background controls while modal.
- [ ] Narrow viewport/zoom: controls and error messages remain reachable.

```mermaid
sequenceDiagram
    participant T as Test
    participant C as Component
    participant A as Mock API
    T->>C: Change query to A, advance debounce
    C->>A: Request A
    T->>C: Change query to B, advance debounce
    C->>A: Request B
    T->>A: Resolve B first
    A-->>C: B suggestions
    T->>C: Assert B visible
    T->>A: Resolve A despite abort
    A-->>C: Obsolete A suggestions
    T->>C: Assert B remains visible and A absent
```

### Debugging exercise and interview questions

**Exercise:** remove `if (current)` before the success update in Step 12,
then run the race test. Expect a failure because A replaces stored B data.
Restore the guard; the same test should pass. That red/green cycle proves
the assertion catches the intended regression rather than merely mounting UI.

1. **What should a React test assert?**
   **Interview-ready answer:** "Observable behavior: accessible controls,
   visible results, and error recovery, not a hook's private variables."
   **Example:** type a query and check the matching count.
   **Senior follow-up:** pure helpers deserve focused unit tests too.
2. **How do you test a race reliably?**
   **Interview-ready answer:** "Control promises and resolve them in the wrong
   order, then assert only the current result remains."
   **Example:** deliberately resolve B before A despite an abort signal.
   **Senior follow-up:** test unmount cleanup and rejected fetch separately.
3. **Why not just use snapshots?**
   **Interview-ready answer:** "A markup snapshot doesn't prove typing,
   cancellation, keyboard behavior, or recovery. I test those interactions."
   **Example:** unchanged loading markup can hide a stale-result bug.
   **Senior follow-up:** snapshots can help with stable serialized output,
   but should not replace behavioral assertions.
4. **Which checks need a real browser?**
   **Interview-ready answer:** "Platform behavior and end-to-end integration,
   including native focus, actual routes, and navigation."
   **Example:** a jsdom dialog stub cannot prove background inertness.
   **Senior follow-up:** use unit/component tests for speed and a smaller
   high-value browser suite for integration confidence.

**Cost:** tests are small and deterministic; browser tests are slower and have
more integration dependencies. Prefer a few meaningful user journeys over
duplicated snapshots or exhaustive combinations of implementation details.
**Exit:** run all 11 tests, demonstrate the failing race regression, and complete
the browser checklist. **Suggested commit:** `test: cover interview lab behavior`.

**Sources:** [Next.js and Vitest](https://nextjs.org/docs/app/guides/testing/vitest),
[Testing Library guiding principles](https://testing-library.com/docs/guiding-principles),
[MDN dialog](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/dialog).

## Step 15 - Keep search responsive and measure before optimizing

<a id="step-15-interview-performance"></a>

**Time:** 60-75 minutes
**Starting point:** Steps 11-14 introduced a searchable, paginated table, async search, a native dialog, and tests.
**Goal:** Build one isolated performance lab that keeps typing responsive while rendering a bounded result list, and explain what was and was not optimized.

[Previous: Step 14](#step-14-interview-testing) | [Roadmap](#interview-extension-roadmap) | [Next: Step 16](#step-16-interview-rebuild)

### WHAT / WHY / HOW

- **What:** A client component filters a stable 5,000-row in-memory dataset. The input stays urgent while a deferred query drives the expensive result view. Only the first 50 matches become rows in the DOM.
- **Why:** Search illustrates scheduling, memoization boundaries, measurement, and the difference between computational work and rendered work. Optimization should target an observed bottleneck rather than add hooks everywhere.
- **How:** Keep the input state in the parent, derive a deferred primitive string, and pass only that string to a memoized child. The child memoizes its pure filter calculation and bounds the rendered rows.

### Learning objectives

- Explain how `useDeferredValue` prioritizes an urgent input update without acting as a timer or request debounce.
- Use `memo` with stable props and explain its default `Object.is` comparisons and limits.
- Separate filtering cost, rendered output size, and DOM size.
- Compare a measured baseline with an optimized variant without inventing performance numbers.

### 1. Understand the work and its boundary

```mermaid
flowchart TD
  A["User types"] --> B["Urgent input state updates"]
  B --> C["Input stays responsive"]
  B --> D["Deferred query may lag"]
  D --> E["Memoized result boundary"]
  E --> F["Scan stable 5,000-row dataset"]
  F --> G["Keep match count; render at most 50 rows"]
```

`useDeferredValue` lets React prioritize the input's update and attempt the result view with a later value. It does **not** create a fixed delay, debounce typing, cancel network requests, or move JavaScript to a worker. React can interrupt rendering work between units; one synchronous `filter` call still occupies the JavaScript thread until it returns. If profiling shows that scan itself blocks the main thread, consider a worker, server-side search, indexing, or a more efficient data structure based on real requirements.

`memo` compares each prop by `Object.is` by default. A string deferred query is a useful prop because equal strings compare equal. A fresh object or inline function passed on every parent render changes identity and defeats the default prop bailout. That does not make such functions universally useless: callbacks have other roles, context/state updates still render consumers, and React Compiler may automatically memoize eligible code. `memo` is a performance optimization, never a correctness guarantee.

### 2. Practice before viewing the solution

Before expanding the code, sketch the state flow and implement `app/interview-lab/PerformanceLab.tsx` yourself. It should filter 5,000 stable rows, keep the input on urgent state, defer the result query, and render no more than 50 matches. State what work is bounded and what is not.

<details>
<summary>Hints</summary>

- Keep the data array at module scope so it does not get recreated on every render.
- Separate the input-owning component from a memoized result child. Pass a primitive query string across that boundary.
- Put the pure filtering calculation in `useMemo` with the normalized query as its dependency.
- Compute the exact match count from the full scan, then slice the matches before mapping them to elements.
- The result child should use a section and heading, not another `main` landmark or page-level `h1`.

</details>

### 3. Implement the performance lab

Create `app/interview-lab/PerformanceLab.tsx`.

<details>
<summary>Solution: app/interview-lab/PerformanceLab.tsx</summary>

```tsx
'use client';

import { memo, useDeferredValue, useMemo, useState } from 'react';

type Row = {
  id: number;
  name: string;
  team: string;
};

const ROWS: Row[] = Array.from({ length: 5_000 }, (_, index) => ({
  id: index + 1,
  name: `Member ${String(index + 1).padStart(4, '0')}`,
  team: `Team ${String.fromCharCode(65 + (index % 26))}`,
}));

const MAX_VISIBLE_ROWS = 50;

const SearchResults = memo(function SearchResults({
  query,
}: {
  query: string;
}) {
  const normalizedQuery = query.trim().toLowerCase();
  const matches = useMemo(() => {
    if (!normalizedQuery) return ROWS;

    return ROWS.filter((row) =>
      `${row.name} ${row.team}`.toLowerCase().includes(normalizedQuery),
    );
  }, [normalizedQuery]);

  const visibleRows = matches.slice(0, MAX_VISIBLE_ROWS);

  return (
    <section aria-label="Search results">
      <h3>Results</h3>
      <p>
        {matches.length} matches; showing {visibleRows.length} (maximum 50).
      </p>
      <ul>
        {visibleRows.map((row) => (
          <li key={row.id}>
            {row.name} - {row.team}
          </li>
        ))}
      </ul>
    </section>
  );
});

export default function PerformanceLab() {
  const [query, setQuery] = useState('');
  const deferredQuery = useDeferredValue(query);
  const resultsAreStale = query !== deferredQuery;

  return (
    <section aria-labelledby="performance-lab-title">
      <h2 id="performance-lab-title">Performance lab</h2>
      <label htmlFor="performance-search">Search members</label>
      <input
        id="performance-search"
        type="search"
        value={query}
        onChange={(event) => setQuery(event.target.value)}
      />
      {resultsAreStale && <p aria-live="polite">Updating results...</p>}
      <SearchResults query={deferredQuery} />
    </section>
  );
}
```

</details>

The module-level `ROWS` array has stable identity and is generated once when this module loads. The child owns its calculation and receives only a primitive query: when the parent handles an urgent keystroke but the deferred query is unchanged, the memo boundary can skip the child render. When the deferred query changes, `useMemo` recalculates the filter. Search scans the entire dataset to report an exact total; slicing limits visible elements, not the scan.

`'use client'` marks a client module boundary in the React Server Components model used by Next.js; ordinary client-only React apps do not need it.

### 4. Trace an update

```mermaid
sequenceDiagram
  participant U as User
  participant P as PerformanceLab
  participant R as SearchResults
  participant D as Stable data
  U->>P: Type a character
  P->>P: Update urgent query state
  P-->>U: Render the controlled input
  P->>R: Pass deferred query (possibly unchanged)
  alt Deferred query is unchanged
    R-->>P: memo may reuse prior result subtree
  else Deferred query advances
    R->>D: useMemo filters all 5,000 rows
    D-->>R: Return matching rows
    R->>R: Slice to at most 50 visible rows
  end
```

The UI may briefly show results for the prior query; the status text communicates that state. `useDeferredValue` is not a substitute for the async search cancellation, race handling, and request policy from Step 12.

### 5. Measure a fair baseline

Use the React DevTools Profiler to record a repeatable interaction in the same browser, build mode, and dataset. Compare the baseline against this version, including input responsiveness and result rendering. If the React Profiler tab is unavailable, state that limitation and use another documented measurement method; do not fabricate timings or claim a fixed speedup. Development Strict Mode may repeat render work, so compare like with like.

For a baseline, remove `useDeferredValue` and pass `query` directly; remove `memo` from `SearchResults`. Keep the same data, filter, visible-row limit, browser, and typing scenario. First determine whether the lag is in the urgent input path, the filter calculation, component rendering, or DOM commit. Record observations, not a universal threshold.

This example intentionally bounds the DOM but still does an O(n) scan. If 50 rows are not sufficient for the product, use measured evidence to choose pagination, virtualization, server search, a worker, or indexing. Virtualization reduces mounted rows but does not automatically make filtering cheap.

### Debugging exercise

1. Pass `{ query: deferredQuery }` as an inline object prop to the memoized child. Predict whether the default prop comparison can bail out. **Answer:** No; each render creates a different object identity, so `Object.is` sees a changed prop.
2. Render `matches.map(...)` instead of `visibleRows.map(...)`. What changed? **Answer:** The full matching set is now rendered and mounted; the full scan was already occurring, so this increases rendered elements/DOM work, not the scan's asymptotic complexity.
3. Expect `useDeferredValue` to enforce a 300 ms delay. Why is that incorrect? **Answer:** It has no fixed delay; it lets React schedule a lower-priority render and can still update immediately when scheduling permits.

### Tricky interview questions and answers

#### Q1. What does `useDeferredValue` guarantee for a search input?

**Interview-ready answer:** It lets a part of the UI lag behind a more urgent value so React can prioritize responsiveness. It does not guarantee a delay, debounce input, or suppress network requests. I would keep the controlled input on the immediate state and defer only the expensive view's value.

**Example:** The input updates from `query`, while a result component receives `useDeferredValue(query)`.

**Senior follow-up:** If one synchronous calculation is itself the bottleneck, deferring its render may not be enough: profile it, then consider chunking, a worker, server-side search, or an algorithm change.

#### Q2. How does `memo` decide whether to reuse a component?

**Interview-ready answer:** By default it compares each previous and next prop with `Object.is`. Equal props can let React skip a parent-triggered render, but this is an optimization, not a guarantee. A component still renders for its own state or consumed context changes, and newly allocated object/function props usually break the default prop bailout.

**Example:** The stable deferred query string compares equal while the urgent input changes.

**Senior follow-up:** A custom comparator must preserve both output and behavior; ignoring a changed callback can retain a stale closure. I would prefer a simple boundary and profile before custom equality logic.

#### Q3. Did limiting the results to 50 make search O(50)?

**Interview-ready answer:** No. This example scans all n rows to compute the exact match count, then slices the matches. Filtering is O(n) times the cost of checking each string; materializing matches can use O(m) additional space. Rendering is bounded to at most 50 list items.

**Example:** A query matching all 5,000 rows still tests all 5,000 but mounts only 50.

**Senior follow-up:** If count accuracy is not required, early stopping can reduce work for some queries, but changes the semantics. Large datasets may need server-side pagination or a measured index.

#### Q4. Should I manually add `memo`, `useMemo`, and `useCallback` everywhere?

**Interview-ready answer:** No. I start with correct, simple code and profile a representative interaction. Memoization helps only when work is meaningfully repeated with equivalent inputs and the comparison/cache cost is worthwhile. React Compiler can automatically memoize eligible code when configured, but it does not change the need to reason about data flow and performance.

**Example:** `SearchResults` is an explicit boundary because urgent parent state changes while its deferred query may remain the same.

**Senior follow-up:** Re-check compiler support and project configuration; avoid assuming the compiler is enabled or that a bailout will fix synchronous work or excessive DOM.

### Complexity and costs

- Filtering: O(n * c), where n is 5,000 rows and c is the string comparison cost; exact match count requires the complete scan.
- Temporary match list: O(m), where m is the number of matches; visible output is capped at O(min(m, 50)) rows.
- Memo cache: retains the last calculated result for its dependencies; it is an optimization, not durable state.
- Scheduling adds no worker and no request policy. DOM bounds help rendering, layout, and accessibility navigation, but do not change scan complexity.

### Exit checklist

- [ ] Can explain urgent state versus deferred rendering without describing a timer.
- [ ] Can distinguish full scan cost from bounded DOM output.
- [ ] Can identify how object/function prop identity affects default memoization.
- [ ] Measured the same interaction in baseline and optimized variants, or recorded why measurement was unavailable.
- [ ] Confirmed this step adds `PerformanceLab.tsx` and the final page wiring.

**Suggested commit:** `docs: add React performance interview lab`

**Sources:** [useDeferredValue](https://react.dev/reference/react/useDeferredValue), [memo](https://react.dev/reference/react/memo), [useMemo](https://react.dev/reference/react/useMemo), [React Profiler](https://react.dev/reference/react/Profiler), [React Compiler](https://react.dev/learn/react-compiler).

## Step 16 - Rebuild a feature independently under interview constraints

<a id="step-16-interview-rebuild"></a>

**Time:** 45-60 minutes timed exercise, then 20-30 minutes review
**Starting point:** Steps 11-15 cover table search/pagination, async search, a native dialog, testing, and performance reasoning.
**Goal:** Demonstrate independent problem-solving by designing and explaining one small feature without copying a lesson implementation. This step adds no new feature implementation.

[Previous: Step 15](#step-15-interview-performance) | [Roadmap](#interview-extension-roadmap) | [Next: Interview extension roadmap](#interview-extension-roadmap)

### WHAT / WHY / HOW

- **What:** A time-boxed mock interview to implement one bounded version of the searchable table, async search, or dialog feature and explain its failure cases.
- **Why:** Interviews assess how you clarify requirements, choose state boundaries, handle asynchronous behavior and accessibility, test observable outcomes, and communicate trade-offs - not whether you remember a particular lesson's code.
- **How:** Pick one prompt, state assumptions, sketch data/state transitions, implement only the agreed scope in a scratch branch or isolated exercise, test it, and narrate trade-offs. Do not copy code into the application from this lesson.

### Learning objectives

- Turn an underspecified UI request into explicit behavior and acceptance criteria.
- Choose state and effects based on ownership and external synchronization needs.
- Handle stale async results and accessible interaction behavior deliberately.
- Explain the difference between development diagnostics and production lifecycle behavior.

### 1. Choose one timed prompt

Use one prompt only; the exercise is independent of the earlier step implementation.

**A - Searchable table (45 minutes):** Given a stable in-memory array of records, build a labeled search input and a table that filters by name, paginates at 20 rows, preserves a useful empty state, and uses stable row keys. Clarify whether pagination resets when the query changes and whether matching is case-insensitive.

**B - Async search (45 minutes):** Build a labeled search box that starts a request after the chosen input policy, handles loading/empty/error states, and never lets an older response replace a newer query's results. Clarify minimum query length, delay policy, and whether an in-flight request is cancelled or merely ignored.

**C - Native dialog (45 minutes):** Build an accessible open/close flow using `<dialog>` and its native methods. Define initial focus, close-button behavior, Escape behavior, and cleanup when the owning component unmounts. Clarify any browser support assumptions.

For all prompts, keep the requirements intentionally small. State assumptions before coding and ask which behavior is most important if time runs short.

### 2. Use a short design-and-test loop

```mermaid
flowchart TD
  A["Clarify scope and assumptions"] --> B["Name state and ownership"]
  B --> C["Implement smallest observable behavior"]
  C --> D["Test success and edge cases"]
  D --> E{"Time remains?"}
  E -- "Yes" --> F["Improve one weakness"]
  F --> D
  E -- "No" --> G["Summarize trade-offs and next steps"]
```

### 3. Trace the decision points

```mermaid
sequenceDiagram
  participant I as Interviewer
  participant C as Candidate
  participant U as UI
  participant X as External system (if any)
  I->>C: Present bounded prompt
  C->>I: Clarify acceptance criteria
  C->>C: Sketch state, ownership, failure cases
  C->>U: Implement one observable slice
  opt Async search or dialog integration
    U->>X: Request, or synchronize native dialog
    X-->>U: Result, error, or browser event
    U->>U: Ignore stale work or clean up resource
  end
  C->>I: Demonstrate tests and explain trade-offs
```

### 4. Score the explanation, not just the demo

Rate each item 0 (missing), 1 (partial), or 2 (clear and correct). A strong result is 8/10 or better, with no critical correctness or accessibility omission; the score is a coaching rubric, not a hiring cutoff.

| Area | Evidence for 2 points |
|---|---|
| Scope | Acceptance criteria and at least one explicit assumption stated before implementation |
| State and correctness | State has a clear owner; stale requests, pagination reset, or dialog cleanup considered as applicable |
| Accessibility and tests | Labeled controls, keyboard/native semantics, and meaningful behavior tests included as applicable |
| Communication | Narrates decisions, avoids unnecessary abstraction, and identifies one trade-off |
| Debugging | Reproduces a failure, isolates the cause, and explains how the test catches regression |

### Debugging exercise

Review these interview statements and correct the inaccurate part:

1. **"Strict Mode remounts the entire DOM tree to simulate production."**
   **Answer:** At a root Strict Mode boundary in development, React runs an extra Effect setup-and-cleanup cycle to expose missing cleanup; it is not a general full DOM remount. React also repeats certain pure render work. A nested Strict Mode boundary does not run extra initial Effect cycles if that behavior could not occur in production.
2. **"An Effect with `[]` runs once, full stop."**
   **Answer:** It runs for a component mount in production under ordinary conditions, but in development root Strict Mode runs an extra setup/cleanup cycle before the lasting setup. It can also run again after a real unmount and remount. The setup must be paired with cleanup for external resources.
3. **"useEffect always runs after the browser paints."**
   **Answer:** React generally lets paint happen first for non-interaction updates, but interaction-caused Effects may run before paint; there is no universal timing promise. Use `useLayoutEffect` only when pre-paint layout synchronization is needed.
4. **"A setter changes the state variable immediately, so the next line reads the new value."**
   **Answer:** A render sees a state snapshot. Calling a setter requests another render; the current handler's closed-over variable does not change synchronously. A later render receives the updated value.

### Interview prerequisites and nuance corrections

- **Closures:** A callback observes values from the render in which it was created. For delayed work, recognize stale closures and use appropriate dependencies, functional state updates, or a ref only when justified.
- **Promises and fetch:** Promises settle asynchronously. For search, define request ordering; abort with `AbortController` when appropriate, and/or guard commits so stale results cannot overwrite current ones. Aborting is resource cleanup, not a universal guarantee that already-completed work disappears.
- **Accessibility:** Use native elements and labels, preserve keyboard behavior, manage dialog focus, and verify accessible names/roles/states. A visual click-through alone is not an accessibility test.
- **React and Next.js are not identical:** React is a UI library. Next.js supplies framework conventions such as routing, rendering, and Server/Client Component boundaries. A React concept may transfer, but framework behavior must be described as framework behavior, not a universal React rule.
- **Strict Mode:** Development checks deliberately reveal impure rendering and missing Effect/ref cleanup. At the root, the extra initial Effect cycle is setup -> cleanup -> setup; it does not mean an entire document DOM is torn down and rebuilt.
- **Effect timing:** `useEffect` synchronizes with an external system after commit; its exact relation to paint depends on circumstances. It is not a generic place to derive render data or implement every event.
- **State snapshots:** A setter schedules an update; do not expect a local state variable in the current event-handler closure to change synchronously.

### Tricky interview questions and answers

#### Q1. What is your first move when given an underspecified UI task?

**Interview-ready answer:** I clarify the observable behavior, edge cases, and constraints, then state any assumptions I will use. I identify the state owner and external systems before choosing hooks. I implement the smallest complete path and test it before adding optional polish.

**Example:** For table search, ask whether search applies to all records or only the current page and whether a query change resets pagination.

**Senior follow-up:** If the interviewer does not answer, state a reasonable default, keep the design easy to change, and explain the consequences.

#### Q2. Why can a fetch Effect produce stale results, and how do you prevent them?

**Interview-ready answer:** Requests can finish out of order, so an earlier query can resolve after a newer one. I use an abort signal or a request identity/active flag in cleanup to prevent stale work from committing, and I represent loading, success, empty, and error states explicitly.

**Example:** When the query changes, abort the prior fetch with `AbortController`; in the completion path, only update state if the request remains current.

**Senior follow-up:** Cancellation reduces unnecessary work when supported, but correctness should still account for races and for work that has already settled.

#### Q3. What does root Strict Mode teach you about Effects?

**Interview-ready answer:** In development it stress-tests an Effect with an extra setup-and-cleanup cycle before the lasting setup. A correct Effect should release the resource it acquired, such as a listener, timer, subscription, or dialog state. It is a diagnostic behavior, not a promise that production remounts the whole DOM.

**Example:** Add a window event listener in setup and remove the same listener in cleanup.

**Senior follow-up:** Strict Mode on a subtree has a caveat: React avoids an initial extra Effect cycle when that parent/child sequence could not occur in production.

#### Q4. When do you use an Effect, and how do you describe its timing?

**Interview-ready answer:** I use an Effect to synchronize committed React state with an external system, not to derive values that can be computed during render. React generally allows paint before a non-interaction Effect, but interaction-caused Effects may run before paint; I do not depend on a universal after-paint guarantee.

**Example:** Subscribe to a browser event in an Effect and return a cleanup function; derive a filtered array directly or with measured memoization instead of copying it into state through an Effect.

**Senior follow-up:** If visual measurement or positioning must happen before paint, consider `useLayoutEffect` and account for its blocking cost.

#### Q5. What does calling a state setter mean inside an event handler?

**Interview-ready answer:** It queues an update for a future render; it does not mutate the state snapshot captured by the current render. I use the functional updater form when the next value depends on the previous value, especially across queued updates.

**Example:** `setPage((currentPage) => currentPage + 1)` avoids calculating from a stale captured page value.

**Senior follow-up:** Batching can group updates, but it does not change the snapshot semantics of the currently executing handler.

### Expandable architecture and solution outline

<details>
<summary>Open after attempting the exercise: a concise design outline</summary>

1. **Table:** Keep the query and page as local state. Derive filtered rows from the stable input data; reset or clamp the page when the query changes so the selected page remains valid. Slice only after filtering. Test matching, empty results, page bounds, labels, and stable keys.
2. **Async search:** Keep input state separate from result state. Put request work in an Effect only because it synchronizes with the network; include all reactive dependencies, abort/guard the previous request in cleanup, and model loading/error/empty/success. Test out-of-order completion deterministically.
3. **Dialog:** Use the native `<dialog>` methods and browser semantics. Synchronize the element from an Effect when needed, handle the close event, restore/maintain sensible focus, and clean up any resource or state synchronization. Test keyboard operation and accessible name/state as well as button activation.
4. **Across all prompts:** Keep rendering pure; do not copy derived data into state without a reason. Keep the exercise scoped, describe framework-specific behavior precisely, and identify what you would measure or test next.

</details>

### 5. Final page wiring for the completed interview lab

The prompt above is intentionally independent. After completing it, mount the four lesson components on the interview-lab route. This is the final composition, not a new feature for the timed exercise.

Path: `app/interview-lab/page.tsx`

```tsx
import TaskTable from './TaskTable';
import AsyncTaskSearch from './AsyncTaskSearch';
import DraftDialog from './DraftDialog';
import PerformanceLab from './PerformanceLab';

export default function InterviewLabPage() {
  return (
    <main>
      <h1>React interview lab</h1>
      <TaskTable />
      <AsyncTaskSearch />
      <DraftDialog />
      <PerformanceLab />
    </main>
  );
}
```

### Complexity and costs

- Table search commonly scans O(n) records, then slices a page of size p; temporary filtered results use O(m) space for m matches.
- Async search has network latency and server cost per request; cancellation, minimum query length, or a delay policy should be selected from product behavior and measured load, not assumed.
- A dialog has small rendering cost but important focus, keyboard, and lifecycle correctness requirements.
- A timed interview trades completeness for clarity. Explicit scope and a working tested slice are more valuable than unverified infrastructure.

### Exit checklist

- [ ] Completed one prompt within the time box and stated assumptions aloud.
- [ ] Explained state ownership, one failure mode, and the test for it.
- [ ] Corrected the Strict Mode, Effect timing, and state snapshot misconceptions.
- [ ] Distinguished React behavior from Next.js conventions.
- [ ] Named one deliberate trade-off and a sensible next validation step.
- [ ] Confirmed only `PerformanceLab.tsx` and the page wiring are new in this step.

**Suggested commit:** `docs: add independent React interview rebuild`

**Sources:** [StrictMode](https://react.dev/reference/react/StrictMode), [useEffect](https://react.dev/reference/react/useEffect), [State as a Snapshot](https://react.dev/learn/state-as-a-snapshot), [You Might Not Need an Effect](https://react.dev/learn/you-might-not-need-an-effect), [Next.js Server and Client Components](https://nextjs.org/docs/app/getting-started/server-and-client-components).
