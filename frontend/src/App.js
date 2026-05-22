// src/App.js — Phase 1 + 2 + 3 + 4 + 5 + 6 + 7

import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import { AuthProvider } from "./context/AuthContext";
import ProtectedRoute from "./components/ProtectedRoute";

// Phase 1-3
import Login         from "./pages/Login";
import Register      from "./pages/Register";
import Dashboard     from "./pages/Dashboard";
import CreateTask    from "./pages/CreateTask";
import EditTask      from "./pages/EditTask";
import AllUsers      from "./pages/AllUsers";
import KanbanBoard   from "./pages/KanbanBoard";
import Approvals     from "./pages/Approvals";
import TaskComments  from "./pages/TaskComments";
import TeamProgress  from "./pages/TeamProgress";
import Documents     from "./pages/Documents";
import AuditLogs     from "./pages/AuditLogs";
import Notifications from "./pages/Notifications";
import AISummary     from "./pages/AISummary";

// Phase 4
import ForgotPassword from "./pages/ForgotPassword";
import ChangePassword from "./pages/ChangePassword";

// Phase 5
import RoleDashboard from "./pages/RoleDashboard";

// Phase 6
import AIInsights from "./pages/AIInsights";

// Phase 7
import SaaS from "./pages/SaaS";

export default function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <Routes>
          {/* Public */}
          <Route path="/login"           element={<Login />} />
          <Route path="/register"        element={<Register />} />
          <Route path="/forgot-password" element={<ForgotPassword />} />

          {/* Phase 1-3 */}
          <Route path="/dashboard"          element={<ProtectedRoute><Dashboard /></ProtectedRoute>} />
          <Route path="/tasks/create"       element={<ProtectedRoute><CreateTask /></ProtectedRoute>} />
          <Route path="/tasks/edit/:id"     element={<ProtectedRoute><EditTask /></ProtectedRoute>} />
          <Route path="/tasks/:id/comments" element={<ProtectedRoute><TaskComments /></ProtectedRoute>} />
          <Route path="/users"              element={<ProtectedRoute><AllUsers /></ProtectedRoute>} />
          <Route path="/kanban"             element={<ProtectedRoute><KanbanBoard /></ProtectedRoute>} />
          <Route path="/approvals"          element={<ProtectedRoute><Approvals /></ProtectedRoute>} />
          <Route path="/team-progress"      element={<ProtectedRoute><TeamProgress /></ProtectedRoute>} />
          <Route path="/documents"          element={<ProtectedRoute><Documents /></ProtectedRoute>} />
          <Route path="/audit-logs"         element={<ProtectedRoute><AuditLogs /></ProtectedRoute>} />
          <Route path="/notifications"      element={<ProtectedRoute><Notifications /></ProtectedRoute>} />
          <Route path="/ai-summary"         element={<ProtectedRoute><AISummary /></ProtectedRoute>} />

          {/* Phase 4 */}
          <Route path="/change-password" element={<ProtectedRoute><ChangePassword /></ProtectedRoute>} />

          {/* Phase 5 */}
          <Route path="/role-dashboard" element={<ProtectedRoute><RoleDashboard /></ProtectedRoute>} />

          {/* Phase 6 */}
          <Route path="/ai-insights" element={<ProtectedRoute><AIInsights /></ProtectedRoute>} />

          {/* Phase 7 */}
          <Route path="/saas" element={<ProtectedRoute><SaaS /></ProtectedRoute>} />

          <Route path="*" element={<Navigate to="/dashboard" replace />} />
        </Routes>
      </AuthProvider>
    </BrowserRouter>
  );
}
