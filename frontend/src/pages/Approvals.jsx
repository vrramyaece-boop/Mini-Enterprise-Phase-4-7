// src/pages/Approvals.jsx — Phase 2 NEW
// Approval workflow page
// Employee: submit requests + view own
// Manager: view pending at manager level, approve/reject/hold/escalate
// Admin: view all, final authority

import { useState, useEffect } from "react";
import api from "../api/axios";
import { useAuth } from "../context/AuthContext";
import Layout from "../components/Layout";

const statusStyle = {
  pending:  { background: "#fef3c7", color: "#92400e" },
  approved: { background: "#dcfce7", color: "#166534" },
  rejected: { background: "#fee2e2", color: "#dc2626" },
  on_hold:  { background: "#e0e7ff", color: "#4338ca" },
};

const fmt = (d) =>
  d ? new Date(d).toLocaleDateString("en-IN", { day: "numeric", month: "short", year: "numeric" }) : "—";

export default function Approvals() {
  const { user } = useAuth();

  const [approvals, setApprovals]     = useState([]);
  const [loading, setLoading]         = useState(true);
  const [error, setError]             = useState("");
  const [selected, setSelected]       = useState(null);   // selected approval for detail view
  const [history, setHistory]         = useState([]);

  // New approval form state
  const [showForm, setShowForm]       = useState(false);
  const [form, setForm]               = useState({ title: "", description: "" });
  const [submitting, setSubmitting]   = useState(false);

  // Action form state
  const [action, setAction]           = useState("");
  const [actionComment, setActionComment] = useState("");
  const [acting, setActing]           = useState(false);
  const [actionError, setActionError] = useState("");

  useEffect(() => { fetchApprovals(); }, []);

  const fetchApprovals = async () => {
    try {
      const { data } = await api.get("/approvals/");
      setApprovals(data);
    } catch {
      setError("Failed to load approvals.");
    } finally {
      setLoading(false);
    }
  };

  const fetchHistory = async (approvalId) => {
    try {
      const { data } = await api.get(`/approvals/${approvalId}/history`);
      setHistory(data);
    } catch {
      setHistory([]);
    }
  };

  const selectApproval = (a) => {
    setSelected(a);
    setAction("");
    setActionComment("");
    setActionError("");
    fetchHistory(a.id);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setSubmitting(true);
    try {
      await api.post("/approvals/", form);
      setForm({ title: "", description: "" });
      setShowForm(false);
      fetchApprovals();
    } catch (err) {
      setError(err.response?.data?.detail || "Submit failed.");
    } finally {
      setSubmitting(false);
    }
  };

  const handleAction = async () => {
    if (!action) return;
    if (action === "rejected" && !actionComment) {
      setActionError("A comment is required when rejecting.");
      return;
    }
    setActing(true);
    setActionError("");
    try {
      await api.patch(`/approvals/${selected.id}/action`, {
        action,
        comment: actionComment,
      });
      fetchApprovals();
      setSelected(null);
    } catch (err) {
      setActionError(err.response?.data?.detail || "Action failed.");
    } finally {
      setActing(false);
    }
  };

  const canAct = user?.role === "manager" || user?.role === "admin";

  return (
    <Layout>
      <div className="fade-up max-w-5xl">

        {/* Header */}
        <div className="flex items-center justify-between mb-8">
          <div>
            <h2 className="font-display text-3xl">Approvals</h2>
            <p className="text-sm mt-1" style={{ color: "var(--muted)" }}>
              {user?.role === "employee" ? "Your submitted requests" :
               user?.role === "manager"  ? "Pending requests for your review" :
               "All approval requests"}
            </p>
          </div>
          <button className="btn-primary !w-auto px-5" onClick={() => setShowForm(!showForm)}>
            {showForm ? "Cancel" : "+ New Request"}
          </button>
        </div>

        {/* Submit new approval form */}
        {showForm && (
          <div className="card mb-6 fade-up">
            <h3 className="font-semibold mb-4">Submit Approval Request</h3>
            <form onSubmit={handleSubmit} className="flex flex-col gap-4">
              <div>
                <label className="block text-xs font-medium mb-1.5" style={{ color: "var(--muted)" }}>
                  Title <span className="text-red-500">*</span>
                </label>
                <input className="input-field" placeholder="What needs approval?"
                  value={form.title}
                  onChange={(e) => setForm(p => ({ ...p, title: e.target.value }))}
                  required />
              </div>
              <div>
                <label className="block text-xs font-medium mb-1.5" style={{ color: "var(--muted)" }}>
                  Description
                </label>
                <textarea className="input-field resize-none" rows={3}
                  placeholder="Provide more context…"
                  value={form.description}
                  onChange={(e) => setForm(p => ({ ...p, description: e.target.value }))} />
              </div>
              <div className="flex gap-3">
                <button className="btn-primary" type="submit" disabled={submitting}>
                  {submitting ? "Submitting…" : "Submit Request"}
                </button>
              </div>
            </form>
          </div>
        )}

        {error && <p className="text-sm text-red-500 mb-4">{error}</p>}

        <div className="flex gap-6">

          {/* Approvals list */}
          <div className="flex-1">
            <div className="card !p-0 overflow-hidden">
              <div className="px-6 py-4 border-b" style={{ borderColor: "var(--border)" }}>
                <h3 className="font-semibold text-sm">{approvals.length} Request{approvals.length !== 1 ? "s" : ""}</h3>
              </div>

              {loading && (
                <p className="text-center py-12 text-sm" style={{ color: "var(--muted)" }}>Loading…</p>
              )}

              {!loading && approvals.length === 0 && (
                <p className="text-center py-12 text-sm" style={{ color: "var(--muted)" }}>
                  No approval requests found.
                </p>
              )}

              {!loading && approvals.map((a) => (
                <div key={a.id}
                  className="px-6 py-4 border-b cursor-pointer hover:bg-slate-50 transition-colors"
                  style={{
                    borderColor: "var(--border)",
                    background: selected?.id === a.id ? "var(--brand-50)" : undefined
                  }}
                  onClick={() => selectApproval(a)}
                >
                  <div className="flex items-start justify-between gap-4">
                    <div className="flex-1 min-w-0">
                      <p className="font-medium text-sm truncate">{a.title}</p>
                      <p className="text-xs mt-0.5" style={{ color: "var(--muted)" }}>
                        {fmt(a.created_at)} · Level: <span className="capitalize font-medium">{a.current_level}</span>
                      </p>
                    </div>
                    <span className="text-xs font-medium px-2 py-1 rounded-full capitalize shrink-0"
                          style={statusStyle[a.status] || statusStyle.pending}>
                      {a.status.replace("_", " ")}
                    </span>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Detail panel */}
          {selected && (
            <div className="w-80 shrink-0">
              <div className="card fade-up">
                <h3 className="font-semibold mb-1">{selected.title}</h3>
                {selected.description && (
                  <p className="text-sm mb-3" style={{ color: "var(--muted)" }}>{selected.description}</p>
                )}
                <div className="flex gap-2 mb-4">
                  <span className="text-xs font-medium px-2 py-1 rounded-full capitalize"
                        style={statusStyle[selected.status] || statusStyle.pending}>
                    {selected.status.replace("_", " ")}
                  </span>
                  <span className="text-xs font-medium px-2 py-1 rounded-full"
                        style={{ background: "#e0e7ff", color: "#4338ca" }}>
                    Level: {selected.current_level}
                  </span>
                </div>

                {/* Action panel — only for managers/admins on pending items */}
                {canAct && selected.status === "pending" && (
                  <div className="border-t pt-4 mb-4" style={{ borderColor: "var(--border)" }}>
                    <p className="text-xs font-semibold mb-2" style={{ color: "var(--muted)" }}>
                      TAKE ACTION
                    </p>
                    <select className="input-field mb-2"
                            value={action}
                            onChange={(e) => { setAction(e.target.value); setActionError(""); }}>
                      <option value="">— Select action —</option>
                      <option value="approved">✅ Approve</option>
                      <option value="rejected">❌ Reject</option>
                      <option value="on_hold">⏸ Put on Hold</option>
                      {user?.role === "manager" && (
                        <option value="escalate">⬆ Escalate to Admin</option>
                      )}
                    </select>
                    <textarea className="input-field resize-none mb-2" rows={2}
                      placeholder={action === "rejected" ? "Comment required for rejection…" : "Optional comment…"}
                      value={actionComment}
                      onChange={(e) => setActionComment(e.target.value)} />
                    {actionError && (
                      <p className="text-xs text-red-500 mb-2">{actionError}</p>
                    )}
                    <button className="btn-primary" onClick={handleAction} disabled={acting || !action}>
                      {acting ? "Processing…" : "Submit Action"}
                    </button>
                  </div>
                )}

                {/* Audit history */}
                <div className="border-t pt-4" style={{ borderColor: "var(--border)" }}>
                  <p className="text-xs font-semibold mb-3" style={{ color: "var(--muted)" }}>HISTORY</p>
                  {history.length === 0 && (
                    <p className="text-xs" style={{ color: "var(--muted)" }}>No history yet.</p>
                  )}
                  {history.map((h) => (
                    <div key={h.id} className="mb-4 text-xs p-2 rounded-lg"
                         style={{ background: "var(--surface)" }}>
                      <div className="flex items-center justify-between mb-1">
                        {/* Action badge */}
                        <span className="font-semibold capitalize px-1.5 py-0.5 rounded"
                              style={{
                                background: h.action === "approved" ? "#dcfce7" :
                                            h.action === "rejected" ? "#fee2e2" :
                                            h.action === "escalate" ? "#e0e7ff" : "#f3f4f6",
                                color:      h.action === "approved" ? "#166534" :
                                            h.action === "rejected" ? "#dc2626" :
                                            h.action === "escalate" ? "#4338ca" : "#374151",
                              }}>
                          {h.action}
                        </span>
                        <span style={{ color: "var(--muted)" }}>{fmt(h.created_at)}</span>
                      </div>
                      {/* Actor name — who took this action */}
                      {h.actor?.name && (
                        <p className="mb-1" style={{ color: "var(--muted)" }}>
                          👤 <span className="font-medium">{h.actor.name}</span>
                          <span className="capitalize ml-1">({h.actor.role})</span>
                        </p>
                      )}
                      {h.comment && (
                        <p className="pl-2 border-l-2 italic"
                           style={{ color: "var(--muted)", borderColor: "var(--border)" }}>
                          "{h.comment}"
                        </p>
                      )}
                    </div>
                  ))}
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
    </Layout>
  );
}
