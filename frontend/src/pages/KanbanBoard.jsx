// src/pages/KanbanBoard.jsx — Phase 2 NEW
// Kanban board — 4 columns: TODO | IN PROGRESS | REVIEW | DONE
// Drag & Drop using react-beautiful-dnd
// PATCH /tasks/{id}/status enforces valid transitions on backend

import { useState, useEffect } from "react";
import { DragDropContext, Droppable, Draggable } from "@hello-pangea/dnd";
import api from "../api/axios";
import Layout from "../components/Layout";
import { useAuth } from "../context/AuthContext";

// Column visual config
const COLUMNS = [
  { key: "todo",        label: "📋 To Do",      color: "#6b7280", bg: "#f9fafb" },
  { key: "in_progress", label: "🔵 In Progress", color: "#2563eb", bg: "#eff6ff" },
  { key: "review",      label: "🟣 Review",      color: "#7c3aed", bg: "#f5f3ff" },
  { key: "done",        label: "🟢 Done",        color: "#16a34a", bg: "#f0fdf4" },
];

const priorityColor = {
  high:   { background: "#fee2e2", color: "#dc2626" },
  medium: { background: "#fef3c7", color: "#92400e" },
  low:    { background: "#dcfce7", color: "#166534" },
};

const fmt = (d) =>
  d ? new Date(d).toLocaleDateString("en-IN", { day: "numeric", month: "short" }) : null;

export default function KanbanBoard() {
  const { user } = useAuth();

  // board shape: { todo: [], in_progress: [], review: [], done: [] }
  const [board, setBoard]     = useState({ todo: [], in_progress: [], review: [], done: [] });
  const [loading, setLoading] = useState(true);
  const [error, setError]     = useState("");
  const [moveErr, setMoveErr] = useState("");   // shows transition errors inline

  useEffect(() => {
    fetchKanban();
  }, []);

  const fetchKanban = async () => {
    try {
      const { data } = await api.get("/tasks/kanban");
      setBoard(data);
    } catch {
      setError("Failed to load Kanban board.");
    } finally {
      setLoading(false);
    }
  };

  // Called when user drops a card into a new column
  const onDragEnd = async (result) => {
    const { source, destination, draggableId } = result;
    setMoveErr("");

    // Dropped outside a column — do nothing
    if (!destination) return;

    // Dropped in same column — do nothing
    if (source.droppableId === destination.droppableId) return;

    const taskId    = parseInt(draggableId);
    const newStatus = destination.droppableId;

    // Optimistically update the UI first
    const sourceCol = [...board[source.droppableId]];
    const destCol   = [...board[destination.droppableId]];
    const [moved]   = sourceCol.splice(source.index, 1);
    destCol.splice(destination.index, 0, { ...moved, status: newStatus });

    setBoard((prev) => ({
      ...prev,
      [source.droppableId]:      sourceCol,
      [destination.droppableId]: destCol,
    }));

    // Send to backend — which validates the transition
    try {
      await api.patch(`/tasks/${taskId}/status`, { status: newStatus });
    } catch (err) {
      // Revert the UI if backend rejects the move
      setMoveErr(err.response?.data?.detail || "Invalid transition. Move reverted.");
      fetchKanban();  // reload correct state
    }
  };

  return (
    <Layout>
      <div className="fade-up">

        {/* Header with refresh button */}
        <div className="flex items-center justify-between mb-6">
          <div>
            <h2 className="font-display text-3xl">Kanban Board</h2>
            <p className="text-sm mt-1" style={{ color: "var(--muted)" }}>
              Drag cards to move them through the workflow
            </p>
          </div>
          {/* FIX: Refresh button — reloads board from backend */}
          <button
            onClick={() => { setLoading(true); fetchKanban(); }}
            className="btn-primary !w-auto px-4 text-sm"
          >
            ⟳ Refresh Board
          </button>
        </div>

        {/* Transition error banner */}
        {moveErr && (
          <div className="mb-4 p-3 rounded-xl text-sm text-red-700 bg-red-50 border border-red-200">
            ❌ {moveErr}
          </div>
        )}

        {/* Flow guide */}
        <div className="flex items-center gap-2 mb-6 text-xs" style={{ color: "var(--muted)" }}>
          <span className="font-medium">Valid flow:</span>
          {["📋 Todo", "🔵 In Progress", "🟣 Review", "🟢 Done"].map((s, i, arr) => (
            <span key={s} className="flex items-center gap-1">
              <span>{s}</span>
              {i < arr.length - 1 && <span>→</span>}
            </span>
          ))}
        </div>

        {loading && (
          <p className="text-center py-20 text-sm" style={{ color: "var(--muted)" }}>
            Loading board…
          </p>
        )}
        {error && <p className="text-center py-20 text-sm text-red-500">{error}</p>}

        {/* Kanban Columns */}
        {!loading && (
          <DragDropContext onDragEnd={onDragEnd}>
            <div className="grid grid-cols-4 gap-4">
              {COLUMNS.map((col) => (
                <div key={col.key}
                     className="rounded-2xl overflow-hidden"
                     style={{ background: col.bg, border: `1.5px solid ${col.color}22` }}>

                  {/* Column header */}
                  <div className="px-4 py-3 flex items-center justify-between border-b"
                       style={{ borderColor: `${col.color}22` }}>
                    <span className="text-sm font-semibold" style={{ color: col.color }}>
                      {col.label}
                    </span>
                    <span className="text-xs font-bold px-2 py-0.5 rounded-full"
                          style={{ background: col.color, color: "#fff" }}>
                      {board[col.key]?.length || 0}
                    </span>
                  </div>

                  {/* Droppable area */}
                  <Droppable droppableId={col.key}>
                    {(provided, snapshot) => (
                      <div
                        ref={provided.innerRef}
                        {...provided.droppableProps}
                        className="p-3 flex flex-col gap-3 min-h-48 transition-colors"
                        style={{
                          background: snapshot.isDraggingOver ? `${col.color}11` : "transparent",
                          minHeight: "200px",
                        }}
                      >
                        {(board[col.key] || []).map((task, index) => (
                          <Draggable
                            key={task.id}
                            draggableId={String(task.id)}
                            index={index}
                            isDragDisabled={col.key === "done"}  // can't move from done
                          >
                            {(prov, snap) => (
                              <div
                                ref={prov.innerRef}
                                {...prov.draggableProps}
                                {...prov.dragHandleProps}
                                className="bg-white rounded-xl p-3 shadow-sm border transition-shadow"
                                style={{
                                  borderColor: "var(--border)",
                                  boxShadow: snap.isDragging
                                    ? "0 8px 24px rgba(0,0,0,0.12)"
                                    : undefined,
                                  ...prov.draggableProps.style,
                                }}
                              >
                                {/* Task title */}
                                <p className="text-sm font-medium mb-2 leading-snug">
                                  {task.title}
                                </p>

                                {/* Priority badge */}
                                <span className="text-xs font-medium px-2 py-0.5 rounded-full capitalize"
                                      style={priorityColor[task.priority] || priorityColor.medium}>
                                  {task.priority}
                                </span>

                                {/* Due date */}
                                {task.due_date && (
                                  <p className="text-xs mt-2" style={{ color: "var(--muted)" }}>
                                    📅 {fmt(task.due_date)}
                                  </p>
                                )}

                                {/* FIX: show real assignee name from backend */}
                                {task.assignee_name && (
                                  <p className="text-xs mt-1" style={{ color: "var(--muted)" }}>
                                    👤 {task.assignee_name}
                                  </p>
                                )}

                                {/* Drag disabled hint for done column */}
                                {col.key === "done" && (
                                  <p className="text-xs mt-1" style={{ color: "#22c55e" }}>
                                    ✅ Completed
                                  </p>
                                )}
                              </div>
                            )}
                          </Draggable>
                        ))}
                        {provided.placeholder}

                        {/* Empty column hint */}
                        {(board[col.key] || []).length === 0 && (
                          <div className="text-center py-8 text-xs" style={{ color: `${col.color}88` }}>
                            Drop tasks here
                          </div>
                        )}
                      </div>
                    )}
                  </Droppable>
                </div>
              ))}
            </div>
          </DragDropContext>
        )}
      </div>
    </Layout>
  );
}
