import { setDone, deleteTask, updateTaskTitle } from "../../../lib/tasks";
import { isRecord, normalizeTitle, isValidId } from "../../../lib/validation";

type RouteContext = {
  params: Promise<{ id: string }>;
};
export async function PATCH(
  request: Request,
  { params }: RouteContext,
): Promise<Response> {
  try {
    const { id } = await params;
    if (!isValidId(id)) {
      return Response.json({ error: "id is invalid" }, { status: 400 });
    }

    // Network JSON is untrusted, so validate its shape before using a value.
    const body: unknown = await request.json();
    if (!isRecord(body)) {
      return Response.json({ error: "Invalid request body" }, { status: 400 });
    }

    if ("done" in body) {
      if (typeof body.done !== "boolean") {
        return Response.json({ error: "done must be a boolean" }, { status: 400 });
      }
      const task = await setDone(body.done, id);
      return task
        ? Response.json(task)
        : Response.json({ error: "Task not found" }, { status: 404 });
    }

    const title = normalizeTitle(body.title);
    if (!title) {
      return Response.json({ error: "title must be 1–200 characters" }, { status: 400 });
    }
    const task = await updateTaskTitle(title, id);
    return task
      ? Response.json(task)
      : Response.json({ error: "Task not found" }, { status: 404 });
  } catch (error: unknown) {
    if (error instanceof SyntaxError) {
      return Response.json({ error: "Invalid JSON" }, { status: 400 });
    }
    console.error("PATCH /api/tasks failed:", error);
    return Response.json({ error: "Internal server error" }, { status: 500 });
  }
}
export async function DELETE(
  request: Request,
  { params }: RouteContext,
): Promise<Response> {
  console.log("Delete route triggered", Request)
  // Network JSON is untrusted, so keep it unknown until validation.
    const { id } = await params;
    
    if (!isValidId(id)) {
      return Response.json({ error: "id is invalid" }, { status: 400 });
    }
  try {
    const deleted = await deleteTask(id);
    return deleted
      ? Response.json({ deleted: true })
      : Response.json({ error: 'Task not found' }, { status: 404 });
  } catch (error: unknown) {
    console.error(`DELETE /api/tasks/${id} failed:`, error);
    return Response.json({ error: "Internal server error" }, { status: 500 });
  }
}
