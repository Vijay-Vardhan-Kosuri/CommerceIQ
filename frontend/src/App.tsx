import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { LoadingState } from "./components/CommonUI";
import { AuthProvider, useAuth } from "./hooks/useAuth";
import { AppLayout } from "./layouts/AppLayout";
import { AuditLogsPage } from "./pages/AuditLogsPage";
import { CustomerAnalyticsPage } from "./pages/CustomerAnalyticsPage";
import { DashboardPage } from "./pages/DashboardPage";
import { DataManagementPage } from "./pages/DataManagementPage";
import { ForecastingPage } from "./pages/ForecastingPage";
import { InventoryPage } from "./pages/InventoryPage";
import { LoginPage } from "./pages/LoginPage";
import { NotificationsPage } from "./pages/NotificationsPage";
import { ProductAnalyticsPage } from "./pages/ProductAnalyticsPage";
import { RegisterPage } from "./pages/RegisterPage";
import { ReportsPage } from "./pages/ReportsPage";
import { RolesPage } from "./pages/RolesPage";
import { SalesAnalyticsPage } from "./pages/SalesAnalyticsPage";
import { SegmentationPage } from "./pages/SegmentationPage";
import { SettingsPage } from "./pages/SettingsPage";
import { SqlWorkspacePage } from "./pages/SqlWorkspacePage";
import { UsersPage } from "./pages/UsersPage";

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      retry: 1,
      refetchOnWindowFocus: false,
    },
  },
});

function ProtectedRoute({ children, permission }: { children: React.ReactNode; permission?: string }) {
  const { user, loading, hasPermission } = useAuth();
  if (loading) return <LoadingState message="Authenticating session..." />;
  if (!user) return <Navigate to="/login" replace />;
  if (permission && !hasPermission(permission)) {
    return (
      <div className="card p-8 text-center">
        <h2 className="text-lg font-semibold text-charcoal">Access Restricted</h2>
        <p className="text-sm text-muted mt-1">You do not have permission ({permission}) to view this module.</p>
      </div>
    );
  }
  return <>{children}</>;
}

export function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <AuthProvider>
        <BrowserRouter>
          <Routes>
            <Route path="/login" element={<LoginPage />} />
            <Route path="/register" element={<RegisterPage />} />
            <Route
              path="/"
              element={
                <ProtectedRoute>
                  <AppLayout />
                </ProtectedRoute>
              }
            >
              <Route index element={<ProtectedRoute permission="dashboard:view"><DashboardPage /></ProtectedRoute>} />
              <Route path="sales" element={<ProtectedRoute permission="sales:view"><SalesAnalyticsPage /></ProtectedRoute>} />
              <Route path="products" element={<ProtectedRoute permission="products:view"><ProductAnalyticsPage /></ProtectedRoute>} />
              <Route path="customers" element={<ProtectedRoute permission="customers:view"><CustomerAnalyticsPage /></ProtectedRoute>} />
              <Route path="segmentation" element={<ProtectedRoute permission="segmentation:view"><SegmentationPage /></ProtectedRoute>} />
              <Route path="forecasting" element={<ProtectedRoute permission="forecasting:view"><ForecastingPage /></ProtectedRoute>} />
              <Route path="inventory" element={<ProtectedRoute permission="inventory:view"><InventoryPage /></ProtectedRoute>} />
              <Route path="sql-workspace" element={<ProtectedRoute permission="sql:view"><SqlWorkspacePage /></ProtectedRoute>} />
              <Route path="data-management" element={<ProtectedRoute permission="datasets:view"><DataManagementPage /></ProtectedRoute>} />
              <Route path="reports" element={<ProtectedRoute permission="reports:view"><ReportsPage /></ProtectedRoute>} />
              <Route path="notifications" element={<ProtectedRoute permission="notifications:view"><NotificationsPage /></ProtectedRoute>} />
              <Route path="audit-logs" element={<ProtectedRoute permission="audit:view"><AuditLogsPage /></ProtectedRoute>} />
              <Route path="users" element={<ProtectedRoute permission="users:view"><UsersPage /></ProtectedRoute>} />
              <Route path="roles" element={<ProtectedRoute permission="roles:view"><RolesPage /></ProtectedRoute>} />
              <Route path="settings" element={<ProtectedRoute permission="settings:view"><SettingsPage /></ProtectedRoute>} />
            </Route>
          </Routes>
        </BrowserRouter>
      </AuthProvider>
    </QueryClientProvider>
  );
}

export default App;
