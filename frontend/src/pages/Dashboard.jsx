// src/pages/Dashboard.jsx — Phase 1 + Phase 2 + Phase 3
// Phase 3 adds: AI summary section, activity feed, notifications panel

import { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import api from "../api/axios";
import { useAuth } from "../context/AuthContext";
import Layout from "../components/Layout";

const statusBadge   = (s) => `badge-${s}`;
const priorityBadge = (p) => `badge-${p}`;
const fmt = (d) => d ? new Date(d).toLocaleDateString("en-IN",
  { day: "numeric", month: "short", year: "numeric" }) : "—";

export default function Dashboard() {
  const { user } = useAuth();
  const navigate = useNavigate();

  const [tasks, setTasks]       = useState([]);
  const [summary, setSummary]   = useState(null);
  const [dist, setDist]         = useState([]);
  const [insights, setInsights] = useState(null);
  const [aiData, setAiData]     = useState(null);       // Phase 3
  const [notifs, setNotifs]     = useState([]);          // Phase 3
  const [loading, setLoading]   = useState(true);
  const [error, setError]       = useState("");

  useEffect(() => {
    const fetchAll = async () => {
      try {
        const [tasksRes, summaryRes, distRes, insightsRes, aiRes, notifsRes] =
          await Promise.all([
            api.get("/tasks/"),
            api.get("/dashboard/summary"),
            api.get("/dashboard/task-distribution"),
            api.get("/dashboard/performance-insights"),
            api.get("/dashboard/ai-summary"),          // Phase 3
            api.get("/notifications/?unread_only=true"), // Phase 3
          ]);
        setTasks(tasksRes.data);
        setSummary(summaryRes.data);
        setDist(distRes.data);
        setInsights(insightsRes.data);
        setAiData(aiRes.data);
        setNotifs(notifsRes.data.slice(0, 5));  // show latest 5
      } catch { setError("Failed to load dashboard."); }
      finally  { setLoading(false); }
    };
    fetchAll();
  }, []);

  const handleDelete = async (taskId) => {
    if (!window.confirm("Delete this task?")) return;
    try {
      await api.delete(`/tasks/${taskId}`);
      setTasks(prev => prev.filter(t => t.id !== taskId));
    } catch (err) { alert(err.response?.data?.detail || "Delete failed"); }
  };

  const stats = summary || { total_tasks: tasks.length, todo: 0, in_progress: 0,
    review: 0, done: 0, pending_approvals: 0 };

  const maxCount  = Math.max(...dist.map(d => d.count), 1);
  const barColor  = { todo: "#6b7280", in_progress: "#2563eb",
                       review: "#7c3aed", done: "#16a34a" };

  return (
    <Layout>
      <div className="fade-up max-w-6xl">

        {/* Header */}
        <div className="flex items-center justify-between mb-8">
          <div>
            <h2 className="font-display text-3xl">Dashboard</h2>
            <p className="text-sm mt-1" style={{ color: "var(--muted)" }}>
              {user?.role === "admin"   && "Full system overview"}
              {user?.role === "manager" && "Tasks you manage"}
              {user?.role === "employee" && "Your assigned tasks"}
            </p>
          </div>
          {user?.role !== "employee" && (
            <button className="btn-primary !w-auto px-5"
                    onClick={() => navigate("/tasks/create")}>
              + New Task
            </button>
          )}
        </div>

        {/* Stat cards */}
        <div className="grid grid-cols-3 gap-4 mb-6 md:grid-cols-6">
          {[
            { label: "Total",             value: stats.total_tasks,       color: "#4361ee" },
            { label: "To Do",             value: stats.todo,              color: "#6b7280" },
            { label: "In Progress",       value: stats.in_progress,       color: "#2563eb" },
            { label: "Review",            value: stats.review,            color: "#7c3aed" },
            { label: "Done",              value: stats.done,              color: "#16a34a" },
            { label: "Pending Approvals", value: stats.pending_approvals, color: "#f59e0b" },
          ].map(s => (
            <div key={s.label} className="card text-center">
              <p className="text-2xl font-bold" style={{ color: s.color }}>{s.value}</p>
              <p className="text-xs mt-1" style={{ color: "var(--muted)" }}>{s.label}</p>
            </div>
          ))}
        </div>

        {/* Phase 3: AI Summary banner */}
        {aiData && (
          <div className="card mb-6"
               style={{ background: "linear-gradient(135deg, #eff6ff, #f5f3ff)",
                        borderColor: "#c7d2fe" }}>
            <div className="flex items-start justify-between">
              <div className="flex-1">
                <p className="text-xs font-semibold uppercase mb-1"
                   style={{ color: "var(--muted)", letterSpacing: ".05em" }}>
                  🤖 AI Insights
                </p>
                <p className="font-semibold text-base mb-3">{aiData.summary_text}</p>
                <div className="flex flex-col gap-1.5">
                  {aiData.insights.slice(0, 3).map((ins, i) => (
                    <p key={i} className="text-sm" style={{ color: "#374151" }}>{ins}</p>
                  ))}
                </div>
              </div>
              <button onClick={() => navigate("/ai-summary")}
                      className="btn-secondary !w-auto px-3 text-xs ml-4 shrink-0">
                Full Insights →
              </button>
            </div>
          </div>
        )}

        {/* Distribution chart + Performance Insights */}
        <div className="grid grid-cols-2 gap-4 mb-6">
          {dist.length > 0 && (
            <div className="card">
              <h3 className="font-semibold text-sm mb-4">📊 Task Distribution</h3>
              <div className="flex flex-col gap-3">
                {dist.map(d => (
                  <div key={d.status} className="flex items-center gap-3">
                    <span className="text-xs w-24 capitalize text-right"
                          style={{ color: "var(--muted)" }}>
                      {d.status.replace("_", " ")}
                    </span>
                    <div className="flex-1 bg-gray-100 rounded-full h-2.5 overflow-hidden">
                      <div className="h-full rounded-full transition-all"
                           style={{ width: `${(d.count / maxCount) * 100}%`,
                                    background: barColor[d.status] || "#6b7280" }} />
                    </div>
                    <span className="text-xs font-semibold w-6 text-right">{d.count}</span>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Performance insights — admin only */}
          {insights && user?.role === "admin" && (
            <div className="card">
              <h3 className="font-semibold text-sm mb-4">📈 Performance Insights</h3>
              <div className="flex flex-col gap-3">
                {[
                  { label: "Completion Rate", value: `${insights.completion_rate}%`, bg: "#f0fdf4", color: "#16a34a" },
                  { label: "In Review",        value: `${insights.in_review_rate}%`,  bg: "#f5f3ff", color: "#7c3aed" },
                  { label: "Overdue Tasks",    value: insights.overdue_tasks,          bg: insights.overdue_tasks > 0 ? "#fef2f2" : "#f9fafb", color: insights.overdue_tasks > 0 ? "#dc2626" : "#6b7280" },
                  { label: "Avg Comments",     value: insights.avg_comments_per_task,  bg: "#eff6ff", color: "#2563eb" },
                ].map(s => (
                  <div key={s.label} className="flex items-center justify-between p-2 rounded-lg"
                       style={{ background: s.bg }}>
                    <p className="text-xs font-medium">{s.label}</p>
                    <p className="text-lg font-bold" style={{ color: s.color }}>{s.value}</p>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>

        {/* Phase 3: Notifications panel + Activity feed */}
        <div className="grid grid-cols-2 gap-4 mb-6">

          {/* Unread notifications */}
          <div className="card">
            <div className="flex items-center justify-between mb-4">
              <h3 className="font-semibold text-sm">🔔 Notifications</h3>
              <button onClick={() => navigate("/notifications")}
                      className="text-xs" style={{ color: "var(--brand)" }}>
                View all →
              </button>
            </div>
            {notifs.length === 0 ? (
              <p className="text-xs py-4 text-center" style={{ color: "var(--muted)" }}>
                No unread notifications
              </p>
            ) : (
              <div className="flex flex-col gap-2">
                {notifs.map(n => (
                  <div key={n.id} className="text-xs p-2 rounded-lg"
                       style={{ background: "var(--surface)" }}>
                    <p className="leading-snug">{n.message}</p>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Activity feed */}
          <div className="card">
            <div className="flex items-center justify-between mb-4">
              <h3 className="font-semibold text-sm">📰 Activity Feed</h3>
              {user?.role === "admin" && (
                <button onClick={() => navigate("/audit-logs")}
                        className="text-xs" style={{ color: "var(--brand)" }}>
                  Full logs →
                </button>
              )}
            </div>
            {aiData?.activity_feed?.length > 0 ? (
              <div className="flex flex-col gap-1.5">
                {aiData.activity_feed.slice(0, 6).map((item, i) => (
                  <p key={i} className="text-xs py-1 border-b last:border-0 font-mono leading-snug"
                     style={{ color: "var(--muted)", borderColor: "var(--border)" }}>
                    {item}
                  </p>
                ))}
              </div>
            ) : (
              <p className="text-xs text-center py-4" style={{ color: "var(--muted)" }}>
                No recent activity
              </p>
            )}
          </div>
        </div>

        {/* Quick links */}
        <div className="grid grid-cols-4 gap-4 mb-6">
          {[
            { label: "🗂 Kanban",     path: "/kanban",        desc: "Drag & drop workflow" },
            { label: "✅ Approvals",  path: "/approvals",     desc: "Submit or review requests" },
            { label: "📎 Documents",  path: "/documents",     desc: "Upload & download files" },
            { label: "🤖 AI Insights",path: "/ai-summary",    desc: "Smart task analysis" },
          ].map(l => (
            <button key={l.path} onClick={() => navigate(l.path)}
                    className="card text-left hover:shadow-md transition-shadow cursor-pointer">
              <p className="font-semibold text-sm">{l.label}</p>
              <p className="text-xs mt-1" style={{ color: "var(--muted)" }}>{l.desc}</p>
            </button>
          ))}
        </div>

        {/* Task table */}
        <div className="card !p-0 overflow-hidden">
          <div className="px-6 py-4 border-b" style={{ borderColor: "var(--border)" }}>
            <h3 className="font-semibold text-sm">Task List</h3>
          </div>
          {loading && <p className="text-center py-12 text-sm" style={{ color: "var(--muted)" }}>Loading…</p>}
          {error   && <p className="text-center py-12 text-sm text-red-500">{error}</p>}
          {!loading && tasks.length === 0 && (
            <p className="text-center py-12 text-sm" style={{ color: "var(--muted)" }}>No tasks found.</p>
          )}
          {!loading && tasks.length > 0 && (
            <table className="w-full text-sm">
              <thead style={{ background: "var(--surface)" }}>
                <tr>
                  {["Title", "Status", "Priority", "Due Date", "Actions"].map(h => (
                    <th key={h} className="text-left px-6 py-3 text-xs font-semibold"
                        style={{ color: "var(--muted)" }}>{h}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {tasks.map(task => (
                  <tr key={task.id} className="border-t hover:bg-slate-50"
                      style={{ borderColor: "var(--border)" }}>
                    <td className="px-6 py-4 font-medium max-w-xs truncate">{task.title}</td>
                    <td className="px-6 py-4">
                      <span className={statusBadge(task.status)}>
                        {task.status.replace("_", " ")}
                      </span>
                    </td>
                    <td className="px-6 py-4">
                      <span className={priorityBadge(task.priority)}>{task.priority}</span>
                    </td>
                    <td className="px-6 py-4" style={{ color: "var(--muted)" }}>{fmt(task.due_date)}</td>
                    <td className="px-6 py-4">
                      <div className="flex gap-2 flex-wrap">
                        <button onClick={() => navigate(`/tasks/edit/${task.id}`)}
                                className="text-xs font-medium px-3 py-1.5 rounded-lg"
                                style={{ background: "var(--brand-50)", color: "var(--brand)" }}>
                          Edit
                        </button>
                        <button onClick={() => navigate(`/tasks/${task.id}/comments`)}
                                className="text-xs font-medium px-3 py-1.5 rounded-lg"
                                style={{ background: "#f0fdf4", color: "#166534" }}>
                          💬 Comments
                        </button>
                        {user?.role !== "employee" && (
                          <button onClick={() => handleDelete(task.id)}
                                  className="text-xs font-medium px-3 py-1.5 rounded-lg bg-red-50 text-red-600">
                            Delete
                          </button>
                        )}
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      </div>
    </Layout>
  );
}
