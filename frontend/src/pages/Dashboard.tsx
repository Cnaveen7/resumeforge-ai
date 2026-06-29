import React from "react";
import { useQuery } from "@tanstack/react-query";
import { FileText, Cpu, CheckCircle, Clock } from "lucide-react";

const API_BASE = "http://localhost:8000/api/v1";

export default function Dashboard() {
  // Fetch all resumes
  const { data: resumes = [], isLoading: loadingResumes } = useQuery({
    queryKey: ["resumes"],
    queryFn: async () => {
      const res = await fetch(`${API_BASE}/resumes`);
      if (!res.ok) throw new Error("Failed to load resumes");
      return res.json();
    }
  });

  // Get active resume details
  const activeResume = resumes.find((r: any) => r.is_active);

  const stats = [
    { name: "Total Resumes", value: resumes.length, icon: FileText },
    { name: "Active Candidate Profile", value: activeResume ? activeResume.parsed_resume?.name : "None", icon: CheckCircle },
    { name: "AI Agent Status", value: "Online", icon: Cpu },
  ];

  return (
    <div className="space-y-8 animate-fade-in">
      {/* Title */}
      <div>
        <h2 className="text-xl font-bold tracking-tight text-primary">Overview</h2>
        <p className="text-xs text-secondary-text mt-1">Status dashboard for your Resume Intelligence pipeline.</p>
      </div>

      {/* Grid Stats */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {stats.map((stat) => {
          const Icon = stat.icon;
          return (
            <div key={stat.name} className="bg-surface border border-border p-6 rounded-lg flex items-center justify-between">
              <div>
                <span className="text-[10px] uppercase tracking-wider text-secondary-text font-bold">{stat.name}</span>
                <p className="text-lg font-bold text-primary mt-1.5">{stat.value}</p>
              </div>
              <div className="w-10 h-10 rounded bg-border flex items-center justify-center text-primary">
                <Icon size={18} />
              </div>
            </div>
          );
        })}
      </div>

      {/* Main Section */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Active Profile Quickview */}
        <div className="bg-surface border border-border rounded-lg p-6 lg:col-span-2 space-y-4">
          <h3 className="font-semibold text-sm tracking-wide text-primary border-b border-border pb-3">
            Active Resume Details
          </h3>
          {activeResume ? (
            <div className="space-y-4 pt-1">
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <span className="text-[10px] text-secondary-text block">Candidate Name</span>
                  <span className="text-sm font-semibold text-primary">{activeResume.parsed_resume?.name}</span>
                </div>
                <div>
                  <span className="text-[10px] text-secondary-text block">Primary Role Classification</span>
                  <span className="text-sm font-semibold text-primary">{activeResume.parsed_resume?.candidate_type || "N/A"}</span>
                </div>
                <div>
                  <span className="text-[10px] text-secondary-text block">Seniority Tier</span>
                  <span className="text-sm font-semibold text-primary">{activeResume.parsed_resume?.seniority || "N/A"}</span>
                </div>
                <div>
                  <span className="text-[10px] text-secondary-text block">Total Experience</span>
                  <span className="text-sm font-semibold text-primary">{activeResume.parsed_resume?.years_of_experience} Years</span>
                </div>
              </div>

              <div>
                <span className="text-[10px] text-secondary-text block">Core Professional Summary</span>
                <p className="text-xs text-secondary-text leading-relaxed mt-1">
                  {activeResume.parsed_resume?.career_summary || "No career summary available."}
                </p>
              </div>
            </div>
          ) : (
            <div className="py-12 text-center">
              <FileText className="mx-auto text-zinc-700 mb-3" size={32} />
              <p className="text-xs text-secondary-text">No active resume configured. Go to the Resume Workspace to upload one.</p>
            </div>
          )}
        </div>

        {/* Pipelines Check list */}
        <div className="bg-surface border border-border rounded-lg p-6 space-y-4">
          <h3 className="font-semibold text-sm tracking-wide text-primary border-b border-border pb-3">
            Agent Pipelines
          </h3>
          <div className="space-y-3 pt-1">
            <div className="flex items-center gap-3 text-xs">
              <span className="w-2 h-2 rounded-full bg-success"></span>
              <span className="text-primary font-medium">Resume Extraction Agent</span>
              <span className="ml-auto text-[9px] bg-emerald-950/50 border border-emerald-950 text-success px-1.5 py-0.5 rounded font-semibold">Active</span>
            </div>
            <div className="flex items-center gap-3 text-xs text-zinc-500">
              <span className="w-2 h-2 rounded-full bg-zinc-700"></span>
              <span>JD Analysis Agent</span>
              <span className="ml-auto text-[9px] bg-border px-1.5 py-0.5 rounded font-semibold text-zinc-500">PRP2</span>
            </div>
            <div className="flex items-center gap-3 text-xs text-zinc-500">
              <span className="w-2 h-2 rounded-full bg-zinc-700"></span>
              <span>Match Analysis Agent</span>
              <span className="ml-auto text-[9px] bg-border px-1.5 py-0.5 rounded font-semibold text-zinc-500">PRP2</span>
            </div>
            <div className="flex items-center gap-3 text-xs text-zinc-500">
              <span className="w-2 h-2 rounded-full bg-zinc-700"></span>
              <span>Resume Tailoring Agent</span>
              <span className="ml-auto text-[9px] bg-border px-1.5 py-0.5 rounded font-semibold text-zinc-500">PRP3</span>
            </div>
            <div className="flex items-center gap-3 text-xs text-zinc-500">
              <span className="w-2 h-2 rounded-full bg-zinc-700"></span>
              <span>Overleaf Automation Agent</span>
              <span className="ml-auto text-[9px] bg-border px-1.5 py-0.5 rounded font-semibold text-zinc-500">PRP3</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
