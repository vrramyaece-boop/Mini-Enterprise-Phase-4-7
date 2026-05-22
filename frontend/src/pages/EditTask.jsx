// src/pages/EditTask.jsx
// Edit an existing task — backend enforces what each role can change

import { useState, useEffect } from "react";
import { useNavigate, useParams } from "react-router-dom";
import api from "../api/axios";
import { useAuth } from "../context/AuthContext";
import Layout from "../components/Layout";

export default function EditTask() {
  const { id } = useParams();       // task ID from the URL: /tasks/edit/3
  const { user } = useAuth();
  const navigate = useNavigate();

  const [form, setForm] = useState({
    title: "", description: "", status: "todo",
    priority: "medium", due_date: "",
  });
  const [assignUserId, setAssignUserId] = useState("");
  const [users, setUsers]       = useState([]);
  const [error, setError]       = useState("");
  const [loading, setLoading]   = useState(true);
  const [saving, setSaving]     = useState(false);
  const [statusHistory, setStatusHistory] = useState([]);  // spec §5.2 track history

  // Fetch the existing task to pre-fill the form
  useEffect(() => {
    const load = async () => {
      try {
        const { data } = await api.get(`/tasks/${id}`);
        setForm({
          title:       data.title       || "",
          description: data.description || "",
          status:      data.status      || "todo",
          priority:    data.priority    || "medium",
          due_date:    data.due_date ? data.due_date.split("T")[0] : "",  // strip time part
        });
        setAssignUserId(data.assigned_to_id || "");

        if (user?.role === "admin") {
          const { data: usersData } = await api.get("/users/");
          setUsers(usersData);
        }

        // Load status history — spec §5.2 "Track status history"
        try {
          const { data: hist } = await api.get(`/tasks/${id}/status-history`);
          setStatusHistory(hist);
        } catch {
          setStatusHistory([]);
        }
      } catch (err) {
        setError(err.response?.data?.detail || "Failed to load task.");
      } finally {
        setLoading(false);
      }
    };
    load();
  }, [id, user]);

  const handleChange = (e) =>
    setForm((prev) => ({ ...prev, [e.target.name]: e.target.value }));

  // Update task details
  const handleUpdate = async (e) => {
    e.preventDefault();
    setError("");
    setSaving(true);
    try {
      const payload = {
        ...form,
        due_date: form.due_date ? new Date(form.due_date).toISOString() : null,
      };
      await api.put(`/tasks/${id}`, payload);
      navigate("/dashboard");
    } catch (err) {
      setError(err.response?.data?.detail || "Update failed.");
    } finally {
      setSaving(false);
    }
  };

  // Assign task to someone (separate PATCH endpoint)
  const handleAssign = async () => {
    if (!assignUserId) return;
    try {
      await api.patch(`/tasks/${id}/assign`, { assigned_to_id: parseInt(assignUserId) });
      alert("Task assigned successfully!");
    } catch (err) {
      alert(err.response?.data?.detail || "Assign failed.");
    }
  };

  const fmtDt = (d) =>
    d ? new Date(d).toLocaleString("en-IN", {
      day: "numeric", month: "short", hour: "2-digit", minute: "2-digit"
    }) : "";

  if (loading) return <Layout><p className="text-sm" style={{ color: "var(--muted)" }}>Loading task…</p></Layout>;

  return (
    <Layout>
      <div className="fade-up max-w-2xl">

        <div className="mb-8">
          <button onClick={() => navigate("/dashboard")}
                  className="text-sm mb-4 flex items-center gap-1" style={{ color: "var(--muted)" }}>
            ← Back to Dashboard
          </button>
          <h2 className="font-display text-3xl">Edit Task</h2>
        </div>

        <div className="card">
          {error && (
            <div className="mb-4 p-3 rounded-xl text-sm text-red-700 bg-red-50 border border-red-200">
              {error}
            </div>
          )}

          <form onSubmit={handleUpdate} className="flex flex-col gap-5">

            {/* Employees can only change status — hide other fields */}
            {user?.role !== "employee" && (
              <>
                <div>
                  <label className="block text-xs font-medium mb-1.5" style={{ color: "var(--muted)" }}>
                    Task Title
                  </label>
                  <input className="input-field" name="title" value={form.title} onChange={handleChange} />
                </div>

                <div>
                  <label className="block text-xs font-medium mb-1.5" style={{ color: "var(--muted)" }}>
                    Description
                  </label>
                  <textarea className="input-field resize-none" name="description" rows={3}
                            value={form.description} onChange={handleChange} />
                </div>
              </>
            )}

            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-xs font-medium mb-1.5" style={{ color: "var(--muted)" }}>
                  Status
                </label>
                <select className="input-field" name="status" value={form.status} onChange={handleChange}>
                  <option value="todo">📋 To Do</option>
                  <option value="in_progress">🔵 In Progress</option>
                  <option value="review">🟣 Review</option>
                  <option value="done">🟢 Done</option>
                </select>
              </div>

              {user?.role !== "employee" && (
                <div>
                  <label className="block text-xs font-medium mb-1.5" style={{ color: "var(--muted)" }}>
                    Priority
                  </label>
                  <select className="input-field" name="priority" value={form.priority} onChange={handleChange}>
                    <option value="low">Low</option>
                    <option value="medium">Medium</option>
                    <option value="high">High</option>
                  </select>
                </div>
              )}
            </div>

            {user?.role !== "employee" && (
              <div>
                <label className="block text-xs font-medium mb-1.5" style={{ color: "var(--muted)" }}>
                  Due Date
                </label>
                <input className="input-field" type="date" name="due_date"
                       value={form.due_date} onChange={handleChange} />
              </div>
            )}

            <div className="flex gap-3 pt-2">
              <button className="btn-primary" type="submit" disabled={saving}>
                {saving ? "Saving…" : "Save Changes"}
              </button>
              <button className="btn-secondary" type="button" onClick={() => navigate("/dashboard")}>
                Cancel
              </button>
            </div>
          </form>

          {/* Assign section — only for admin/manager, shown below the form */}
          {user?.role !== "employee" && (
            <div className="mt-6 pt-6 border-t" style={{ borderColor: "var(--border)" }}>
              <h3 className="text-sm font-semibold mb-3">Assign Task</h3>
              <div className="flex gap-3">
                {user?.role === "admin" && users.length > 0 ? (
                  <select className="input-field"
                          value={assignUserId}
                          onChange={(e) => setAssignUserId(e.target.value)}>
                    <option value="">— Select user —</option>
                    {users.map((u) => (
                      <option key={u.id} value={u.id}>{u.name} ({u.role})</option>
                    ))}
                  </select>
                ) : (
                  <input className="input-field" type="number" placeholder="Enter user ID"
                         value={assignUserId} onChange={(e) => setAssignUserId(e.target.value)} />
                )}
                <button onClick={handleAssign} type="button"
                        className="btn-primary !w-auto px-5 whitespace-nowrap">
                  Assign
                </button>
              </div>
            </div>
          )}
          {/* Status History panel — spec §5.2 "Track status history" */}
          {statusHistory.length > 0 && (
            <div className="mt-6 pt-6 border-t" style={{ borderColor: "var(--border)" }}>
              <h3 className="text-sm font-semibold mb-3">🕓 Status History</h3>
              <div className="flex flex-col gap-2">
                {statusHistory.map((h) => (
                  <div key={h.id}
                       className="flex items-center gap-3 text-xs p-2 rounded-lg"
                       style={{ background: "var(--surface)" }}>
                    {/* From stage */}
                    <span className="font-medium capitalize px-2 py-0.5 rounded-full"
                          style={{ background: "#f3f4f6", color: "#374151" }}>
                      {h.from_status.replace("_", " ")}
                    </span>
                    <span style={{ color: "var(--muted)" }}>→</span>
                    {/* To stage */}
                    <span className="font-semibold capitalize px-2 py-0.5 rounded-full"
                          style={{ background: "var(--brand-50)", color: "var(--brand)" }}>
                      {h.to_status.replace("_", " ")}
                    </span>
                    {/* Who changed it */}
                    {h.changed_by_user?.name && (
                      <span style={{ color: "var(--muted)" }}>
                        by <span className="font-medium">{h.changed_by_user.name}</span>
                      </span>
                    )}
                    {/* When */}
                    <span className="ml-auto" style={{ color: "var(--muted)" }}>
                      {fmtDt(h.changed_at)}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>
    </Layout>
  );
}
