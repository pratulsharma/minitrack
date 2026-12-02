
"use client"
// add the input for entering the task;
// it should be inside the form - form should have onSubmit
// add a button type= submit 
// add useeffect to get the tasks from the backend 

import { useEffect, useState, Suspense, type FormEvent, useRef } from 'react';
import type { Task } from "./lib/types.ts"
type filter = 'all' | 'open' | 'done'

export default function Home() {
  // when page is loading we can set it true
  const [loading, setLoading] = useState(false)
  // we want to disable certain buttons during certain operations - post, put delete
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState("")
  const [tasks, setTasks] = useState<Task[]>([])
  const [title, setTitle] = useState("")
  const [filter, setFilter] = useState("")
  const [updateTitle, setUpdateTitle] = useState("")
  const [editId, setEditId] = useState<Task['id']>()
  // we can use this to trigger the useEffect -> get tasks in this case
  const [reloadKey, setReloadKey] = useState('0')
  const editInputRef = useRef<HTMLInputElement>(null);

  // use this to fetch the tasts from the backend
  useEffect(() => {
    const loadTasks = async () => {
      setLoading(true)
      setError('')
      try {
        const resp = await fetch('/api/tasks',
          {
            method: 'GET',
            cache: 'no-store'
          })
        if (!resp.ok) {
          setLoading(false);
          setError("Unable to load the tasks");
          return;
        }
        const data: Task[] = await resp.json()
        setTasks(data)
        setLoading(false)
      } catch (err) {
        setError("Could not load the tasks. Check your connection and try again.")
        setLoading(false)
      }
    }
    void loadTasks();
  }, [reloadKey]);

  useEffect(() => {
    if (editId) {
      editInputRef.current?.focus();
      editInputRef.current?.select();
    }
  }, [editId]);

  const addTask = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    console.log("Title", title)
    const cleanTitle = title.trim()
    if (!cleanTitle) {
      setError("No title provided")
      return;
    }
    // before calling the post api
    setBusy(true)
    try {
      const resp = await fetch('/api/tasks', {
        method: 'POST',
        headers: { 'Content-Type': 'Application/json' },
        body: JSON.stringify({ title: cleanTitle })
      })
      if (!resp.ok) {
        setBusy(false);
        setError("Unable to load the tasks");
        return;
      }
      setTitle('')
      setBusy(false)
      setReloadKey(key => key + 1)
    } catch (err) {
      console.log("Error", err)
      setBusy(false)
      setError("Unable to post")
    }
  }

  const editTask = async (id: Task['id']) => {
    event.preventDefault()
    console.log("Update title", title)
    const cleanTitle = updateTitle.trim()
    if (!cleanTitle) {
      setError("No title provided")
      return;
    }
    // before calling the post api
    setBusy(true)
    try {
      const resp = await fetch(`/api/tasks/${id}`, {
        method: 'PATCH',
        headers: { 'Content-Type': 'Application/json' },
        body: JSON.stringify({ title: cleanTitle })
      })
      if (!resp.ok) {
        setBusy(false);
        setError("Unable to load the tasks");
        return;
      }
      setTitle('')
      setEditId('')

      setBusy(false)

      setReloadKey(key => key + 1)
    } catch (err) {
      console.log("Error", err)
      setBusy(false)
      setError("Unable to post")
    }
  }


  const deleteTask = async (id: Task['id']) => {
    console.log("Id to delete", id)
    setBusy(true)
    try {
      const resp = await fetch(`/api/tasks/${id}`, {
        method: 'DELETE',
      })
      if (!resp.ok) {
        setBusy(false);
        setError("Unable to delete the task");
        return;
      }
      setBusy(false)
      setReloadKey(key => key + 1)
    } catch (err) {
      console.log("Error", err)
      setBusy(false)
      setError("Unable to delete")
    }
  }
  const toggleTask = async (id: Task['id'], done: boolean) => {
    console.log("Id to toggle", id)
    setError('')
    setBusy(true)
    try {
      const resp = await fetch(`/api/tasks/${id}`, {
        method: 'PATCH',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ done }),
      })
      if (!resp.ok) {
        setBusy(false);
        setError("Unable to toggle the task");
        return;
      }
      setBusy(false)
      setReloadKey(key => key + 1)
    } catch (err) {
      console.log("Error", err)
      setBusy(false)
      setError("Unable to toggle")
    }
  }

  const handleEdit = (id: Task['id'], title) => {
    setEditId(id)
    setUpdateTitle(title)

    console.log("handleEdit", id)
  }
  const handleCancel = () => {
    setEditId('')
  }

  let visibleTasks = tasks;
  if (filter === 'done') {
    visibleTasks = tasks.filter(r => r.done === true)
  }
  if (filter === 'open') {
    visibleTasks = tasks.filter(r => r.done === false)
  }


  return (
    error ? <p> {error} </p> : (
      <main className="flex min-h-screen items-center justify-center px-6">
        {/* This small card proves Tailwind is active before we build the real UI. */}
        <section className="w-full max-w-xl rounded-2xl border border-slate-700 bg-slate-900/80 p-8 shadow-2xl shadow-black/30">
          <p className="mb-3 text-sm font-semibold uppercase tracking-[0.2em] text-violet-300">
            MiniTrack course
          </p>
          <form onSubmit={addTask}>
            <div className="flex flex-col">
              <label className="mr-2 text-sm font-semibold text-stone-300">Add a new task</label>
              <input placeholder="add your new task title" className="bg-slate-300 rounded p-2 text-gray-800"
                value={title}
                type="text"
                onChange={event => setTitle(event.target.value)} />
              <button type="submit" disabled={busy || loading} className="bg-blue-500 rounded py-2 my-2">add</button>
            </div>
          </form>
          <p className="py-4 text-sm font-semibold test-sm uppercase tracking-[0.2em] text-violet-300">
            My Daily Tasks list
          </p>
          <select value={filter} onChange={event => setFilter(event.target.value)}>
            <option value="all">All</option>
            <option value="open">Open</option>
            <option value="done">Done</option>
          </select>
          <Suspense fallback={<p>Loading tasks...</p>}>
            <ul className="grid grid-cols-[auto_1fr_auto]">
              {visibleTasks.map(task => (
                <li key={task.id} className="col-span-6 grid grid-cols-subgrid gap-4 border-b px-4 py-3">
                  <span>{task.id}.</span>
                  {/* if editingId = task.id then show  */}
                  {editId === task.id ? (
                    <form onSubmit={() => editTask(task.id)}>
                      <div className="flex justify-between ">
                        <input placeholder="" className="bg-slate-300 rounded p-2 text-gray-800"
                          ref={editInputRef}
                          value={updateTitle}
                          type="text"
                          onChange={event => setUpdateTitle(event.target.value)} />
                        <button type="submit" disabled={busy || loading} className="bg-blue-500 rounded py-2 m-2">save</button>
                        <button onClick={() => handleCancel()} disabled={busy || loading} className="bg-blue-500 rounded py-2 m-2">cancel</button>
                      </div>
                    </form>) :
                    (<>
                      <span className={task.done ? 'text-slate-500 line-through' : ''}> {task.title} </span>
                      <button onClick={() => handleEdit(task.id, task.title)} disabled={busy || loading} className="bg-blue-500 rounded py-2 my-2">edit</button>
                      <input
                        type="checkbox"
                        checked={task.done}
                        disabled={busy || loading}
                        onChange={() => void toggleTask(task.id, !task.done)}
                      />
                    </>)}
                  <button type="button" className="border border-amber-500 text-sm bg-red-400 rounded p-1" onClick={() => deleteTask(task.id)}>Delete</button>
                </li>
              ))}
            </ul>
          </Suspense>
        </section>
      </main>)
  );
}
