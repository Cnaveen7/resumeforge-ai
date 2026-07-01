import React from "react";
import { Link, useLocation } from "react-router-dom";
import { 
  LayoutDashboard, 
  FileText, 
  Search, 
  TrendingUp, 
  History, 
  Settings, 
  Briefcase,
  HelpCircle,
  Sparkles
} from "lucide-react";

export default function Sidebar() {
  const location = useLocation();

  const menuItems = [
    { name: "Dashboard", path: "/", icon: LayoutDashboard, enabled: true },
    { name: "Resume Workspace", path: "/resumes", icon: FileText, enabled: true },
    { name: "Job Intelligence", path: "/jobs", icon: Search, enabled: true },
    { name: "Resume Tailoring", path: "/tailor", icon: Sparkles, enabled: true },
    { name: "Interview Prep", path: "#", icon: Briefcase, enabled: false },
  ];

  return (
    <aside className="w-64 bg-surface border-r border-border flex flex-col h-screen select-none">
      {/* Brand Logo */}
      <div className="p-6 border-b border-border flex items-center gap-3">
        <div className="w-8 h-8 rounded bg-primary flex items-center justify-center">
          <span className="text-background font-bold text-lg">R</span>
        </div>
        <div>
          <h1 className="font-semibold text-sm tracking-wide text-primary">ResumeForge AI</h1>
          <span className="text-xs text-secondary-text">PRP1 Engine</span>
        </div>
      </div>

      {/* Navigation List */}
      <nav className="flex-1 px-4 py-6 space-y-1.5">
        {menuItems.map((item) => {
          const isActive = location.pathname === item.path;
          const Icon = item.icon;

          if (!item.enabled) {
            return (
              <div
                key={item.name}
                className="flex items-center gap-3 px-3 py-2 text-zinc-600 cursor-not-allowed text-xs font-medium"
                title="Coming in future PRPs"
              >
                <Icon size={16} />
                <span>{item.name}</span>
                <span className="ml-auto text-[9px] bg-border px-1 py-0.5 rounded text-zinc-500 uppercase font-bold tracking-wider">
                  Soon
                </span>
              </div>
            );
          }

          return (
            <Link
              key={item.name}
              to={item.path}
              className={`flex items-center gap-3 px-3 py-2 rounded text-xs font-medium transition-colors ${
                isActive 
                  ? "bg-border text-primary" 
                  : "text-secondary-text hover:text-primary hover:bg-zinc-900"
              }`}
            >
              <Icon size={16} />
              <span>{item.name}</span>
            </Link>
          );
        })}
      </nav>

      {/* Footer / System Status */}
      <div className="p-4 border-t border-border bg-background/50 flex flex-col gap-2">
        <div className="flex items-center justify-between text-xs">
          <span className="text-secondary-text">DB (Postgres)</span>
          <span className="text-success flex items-center gap-1 font-semibold text-[10px]">
            <span className="w-1.5 h-1.5 rounded-full bg-success animate-pulse"></span> Connected
          </span>
        </div>
        <div className="flex items-center justify-between text-xs">
          <span className="text-secondary-text">Vector (Qdrant)</span>
          <span className="text-success flex items-center gap-1 font-semibold text-[10px]">
            <span className="w-1.5 h-1.5 rounded-full bg-success animate-pulse"></span> Connected
          </span>
        </div>
      </div>
    </aside>
  );
}
