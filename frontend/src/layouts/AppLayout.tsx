import { NavLink, Outlet, useNavigate } from "react-router-dom";
import {
  BarChart3,
  Bell,
  Boxes,
  Database,
  FileSpreadsheet,
  FileText,
  LayoutDashboard,
  LogOut,
  Package,
  Settings,
  Shield,
  ShieldCheck,
  Terminal,
  TrendingUp,
  UserCog,
  Users,
  PieChart,
} from "lucide-react";
import { useAuth } from "../hooks/useAuth";

interface NavItem {
  to: string;
  label: string;
  perm: string;
  icon: React.ComponentType<{ className?: string }>;
}

const NAV_ITEMS: NavItem[] = [
  { to: "/", label: "Dashboard", perm: "dashboard:view", icon: LayoutDashboard },
  { to: "/sales", label: "Sales Analytics", perm: "sales:view", icon: BarChart3 },
  { to: "/products", label: "Product Analytics", perm: "products:view", icon: Package },
  { to: "/customers", label: "Customer Analytics", perm: "customers:view", icon: Users },
  { to: "/segmentation", label: "Customer Segmentation", perm: "segmentation:view", icon: PieChart },
  { to: "/forecasting", label: "Demand Forecasting", perm: "forecasting:view", icon: TrendingUp },
  { to: "/inventory", label: "Inventory Analytics", perm: "inventory:view", icon: Boxes },
  { to: "/sql-workspace", label: "SQL Workspace", perm: "sql:view", icon: Terminal },
  { to: "/data-management", label: "Data Management", perm: "datasets:view", icon: Database },
  { to: "/reports", label: "Reports", perm: "reports:view", icon: FileSpreadsheet },
  { to: "/notifications", label: "Notifications", perm: "notifications:view", icon: Bell },
  { to: "/audit-logs", label: "Audit Logs", perm: "audit:view", icon: FileText },
  { to: "/users", label: "User Management", perm: "users:view", icon: UserCog },
  { to: "/roles", label: "Roles & Permissions", perm: "roles:view", icon: Shield },
  { to: "/settings", label: "System Settings", perm: "settings:view", icon: Settings },
];

export function AppLayout() {
  const { user, logout, hasPermission } = useAuth();
  const navigate = useNavigate();

  const handleLogout = async () => {
    await logout();
    navigate("/login");
  };

  const visibleItems = NAV_ITEMS.filter((item) => hasPermission(item.perm));

  return (
    <div className="min-h-screen flex bg-canvas">
      {/* Fixed Sidebar */}
      <aside className="w-64 shrink-0 bg-surface border-r border-border flex flex-col fixed inset-y-0 left-0 z-20">
        <div className="px-5 py-4 border-b border-border flex items-center gap-2.5">
          <div className="w-8 h-8 rounded-md bg-forest text-white flex items-center justify-center font-bold text-sm">
            CQ
          </div>
          <div>
            <h1 className="text-sm font-bold text-charcoal leading-tight">CommerceIQ</h1>
            <p className="text-[11px] text-muted truncate max-w-[160px]">{user?.business_name || "Analytics"}</p>
          </div>
        </div>

        <nav className="flex-1 overflow-y-auto px-3 py-4 space-y-1" aria-label="Main Navigation">
          {visibleItems.map((item) => {
            const Icon = item.icon;
            return (
              <NavLink
                key={item.to}
                to={item.to}
                end={item.to === "/"}
                className={({ isActive }) =>
                  `flex items-center gap-2.5 px-3 py-2 rounded-md text-sm font-medium transition-colors ${
                    isActive
                      ? "bg-forest-soft text-forest"
                      : "text-charcoal/80 hover:bg-[#f2f0ea] hover:text-charcoal"
                  }`
                }
              >
                <Icon className="w-4 h-4 shrink-0" />
                <span className="truncate">{item.label}</span>
              </NavLink>
            );
          })}
        </nav>

        <div className="p-3 border-t border-border space-y-2">
          <div className="px-2 py-1">
            <div className="flex items-center gap-1.5 text-xs font-semibold text-charcoal truncate">
              <ShieldCheck className="w-3.5 h-3.5 text-forest shrink-0" />
              <span className="truncate">{user?.full_name}</span>
            </div>
            <p className="text-[11px] text-muted truncate">{user?.roles.map((r) => r.name).join(", ")}</p>
          </div>
          <button type="button" onClick={handleLogout} className="btn-secondary w-full justify-start text-xs">
            <LogOut className="w-3.5 h-3.5" />
            Sign Out
          </button>
        </div>
      </aside>

      {/* Scrollable Main Content */}
      <main className="flex-1 ml-64 min-h-screen overflow-y-auto p-6">
        <div className="max-w-7xl mx-auto">
          <Outlet />
        </div>
      </main>
    </div>
  );
}
