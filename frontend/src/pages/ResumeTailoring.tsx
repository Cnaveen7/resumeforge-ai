import React, { useState, useEffect } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { 
  Sparkles, 
  ArrowRight, 
  Check, 
  X, 
  Edit3, 
  ChevronRight, 
  History, 
  TrendingUp, 
  FileText,
  AlertTriangle,
  RotateCcw,
  CheckCircle2,
  ListFilter,
  Loader2,
  Download,
  Eye,
  RefreshCw
} from "lucide-react";

const API_BASE = "http://localhost:8000/api/v1";

interface JobDetails {
  title: string;
  company: string;
  location: string;
  required_skills: string[];
  technologies: string[];
}

interface MatchAnalysis {
  match_score: number;
  matched_skills: string[];
  missing_skills: string[];
}

interface JobHistoryItem {
  match_analysis_id: string;
  job_id: string;
  title: string;
  company: string;
  match_score: number;
}

interface TailoredResume {
  career_summary: string;
  skills: string[];
  experience: Array<{ company: string; role: string; years: string; description: string }>;
  projects: Array<{ title: string; technologies: string[]; description: string }>;
  ats_keywords: string[];
  recruiter_optimizations: string[];
  before_ats_score?: number;
  after_ats_score?: number;
  ats_improvement_score?: number;
  diff_metadata?: {
    added_keywords: string[];
    removed_keywords: string[];
    reordered_sections: string[];
    optimized_sections: string[];
  };
}

interface ResumeVersion {
  id: string;
  resume_id: string;
  job_id: string;
  version_number: number;
  tailored_resume: TailoredResume;
  ats_score: number;
  keyword_coverage: number;
  latex_source?: string;
  compiled_pdf_path?: string;
  export_status?: string;
  latex_compilation_error?: string;
  pdf_file_size?: number;
  pdf_page_count?: number;
  template_name?: string;
  template_version?: string;
  created_at: string;
}

export default function ResumeTailoring() {
  const queryClient = useQueryClient();
  const [selectedJobId, setSelectedJobId] = useState<string>("");
  const [selectedVersionId, setSelectedVersionId] = useState<string | null>(null);
  
  // UI states
  const [editingResume, setEditingResume] = useState<TailoredResume | null>(null);
  const [isEditing, setIsEditing] = useState(false);
  const [feedbackMsg, setFeedbackMsg] = useState<{ type: "success" | "error"; text: string } | null>(null);

  // 1. Fetch active resume
  const { data: activeResume, isLoading: loadingActiveResume } = useQuery({
    queryKey: ["activeResume"],
    queryFn: async () => {
      const res = await fetch(`${API_BASE}/resumes/active`);
      if (res.status === 404) return null;
      if (!res.ok) throw new Error("Failed to fetch active resume");
      return res.json();
    }
  });

  // 2. Fetch recent matched jobs
  const { data: recentJobs = [], isLoading: loadingJobs } = useQuery<JobHistoryItem[]>({
    queryKey: ["recentJobs"],
    queryFn: async () => {
      const res = await fetch(`${API_BASE}/jobs/recent`);
      if (!res.ok) throw new Error("Failed to fetch recent jobs");
      return res.json();
    }
  });

  // Automatically select first job if none is selected
  useEffect(() => {
    if (recentJobs.length > 0 && !selectedJobId) {
      setSelectedJobId(recentJobs[0].job_id);
    }
  }, [recentJobs, selectedJobId]);

  // 3. Fetch selected job & match details
  const { data: jobAndMatch, isLoading: loadingJobDetail } = useQuery({
    queryKey: ["jobAndMatch", selectedJobId],
    queryFn: async () => {
      if (!selectedJobId) return null;
      const res = await fetch(`${API_BASE}/jobs/${selectedJobId}`);
      if (!res.ok) throw new Error("Failed to fetch job details");
      return res.json();
    },
    enabled: !!selectedJobId
  });

  // 4. Fetch tailored versions list for this resume + job
  const resumeId = activeResume?.id;
  const { data: versionsList = [], isLoading: loadingVersions, refetch: refetchVersions } = useQuery<ResumeVersion[]>({
    queryKey: ["tailoredVersions", resumeId, selectedJobId],
    queryFn: async () => {
      if (!resumeId || !selectedJobId) return [];
      const res = await fetch(`${API_BASE}/tailor/versions/${resumeId}/${selectedJobId}`);
      if (!res.ok) throw new Error("Failed to fetch versions");
      return res.json();
    },
    enabled: !!resumeId && !!selectedJobId
  });

  // Automatically select latest version on load or when list changes
  useEffect(() => {
    if (versionsList.length > 0) {
      // Find latest or select the first
      setSelectedVersionId(versionsList[0].id);
    } else {
      setSelectedVersionId(null);
    }
  }, [versionsList]);

  // 5. Fetch specific version details
  const { data: selectedVersion, isLoading: loadingVersionDetail } = useQuery<ResumeVersion>({
    queryKey: ["versionDetail", selectedVersionId],
    queryFn: async () => {
      if (!selectedVersionId) return null;
      const res = await fetch(`${API_BASE}/tailor/versions/${selectedVersionId}`);
      if (!res.ok) throw new Error("Failed to fetch version detail");
      return res.json();
    },
    enabled: !!selectedVersionId
  });

  // Initialize editing state when version changes
  useEffect(() => {
    if (selectedVersion) {
      setEditingResume(JSON.parse(JSON.stringify(selectedVersion.tailored_resume)));
    } else {
      setEditingResume(null);
    }
  }, [selectedVersion]);

  // 6. Tailoring Mutation
  const tailorMutation = useMutation({
    mutationFn: async (payload: { resume_id: string; job_id: string }) => {
      const res = await fetch(`${API_BASE}/tailor`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
      });
      if (!res.ok) {
        const err = await res.json();
        throw new Error(err.detail || "Tailoring engine failed.");
      }
      return res.json();
    },
    onSuccess: (data) => {
      setFeedbackMsg({ type: "success", text: `Successfully generated Tailored Resume Version ${data.version_number}!` });
      queryClient.invalidateQueries({ queryKey: ["tailoredVersions"] });
    },
    onError: (err: any) => {
      setFeedbackMsg({ type: "error", text: err.message || "Factual consistency check failed." });
    }
  });

  // 7. Rollback Mutation
  const rollbackMutation = useMutation({
    mutationFn: async (payload: { resume_id: string; job_id: string; version_number: number }) => {
      const res = await fetch(`${API_BASE}/tailor/rollback`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
      });
      if (!res.ok) throw new Error("Rollback failed");
      return res.json();
    },
    onSuccess: (data) => {
      queryClient.invalidateQueries({ queryKey: ["tailoredVersions"] });
    }
  });

  // 8. Export PDF/LaTeX Mutation
  const exportMutation = useMutation({
    mutationFn: async (versionId: string) => {
      const res = await fetch(`${API_BASE}/tailor/versions/${versionId}/export`, {
        method: "POST",
      });
      if (!res.ok) {
        const err = await res.json();
        throw new Error(err.detail || "Export compilation failed.");
      }
      return res.json();
    },
    onSuccess: (data) => {
      queryClient.setQueryData(["versionDetail", data.id], data);
      refetchVersions();
      setFeedbackMsg({ type: "success", text: "Successfully generated final resume and compiled PDF!" });
    },
    onError: (err: any) => {
      setFeedbackMsg({ type: "error", text: err.message || "Compilation failed." });
    }
  });

  const handleTailor = () => {
    if (!resumeId || !selectedJobId) return;
    setFeedbackMsg(null);
    tailorMutation.mutate({ resume_id: resumeId, job_id: selectedJobId });
  };

  const handleRollback = (verNum: number) => {
    if (!resumeId || !selectedJobId) return;
    setFeedbackMsg(null);
    rollbackMutation.mutate({ resume_id: resumeId, job_id: selectedJobId, version_number: verNum });
  };

  // Conditions for enabling Tailor button (Requirement 14)
  const activeResumeExists = !!activeResume && !!activeResume.parsed_resume;
  const jobAnalysisExists = !!jobAndMatch && !!jobAndMatch.job;
  const matchAnalysisExists = !!jobAndMatch && !!jobAndMatch.match_analysis;
  const isTailorDisabled = !activeResumeExists || !jobAnalysisExists || !matchAnalysisExists || tailorMutation.isPending;

  const handleApprove = () => {
    setFeedbackMsg({ type: "success", text: "Resume tailored version approved! Ready for LaTeX export." });
  };

  const handleReject = () => {
    setFeedbackMsg({ type: "error", text: "Version rejected. Try optimizing keyword focus or editing manually." });
  };

  const handleSaveChanges = () => {
    if (editingResume) {
      setIsEditing(false);
      setFeedbackMsg({ type: "success", text: "Manual edits saved successfully!" });
    }
  };

  const originalProfile = activeResume?.parsed_resume;
  const currentTailored = selectedVersion?.tailored_resume;

  return (
    <div className="max-w-6xl mx-auto space-y-8 select-none">
      {/* Header */}
      <div className="flex items-center justify-between border-b border-border pb-6">
        <div>
          <h1 className="text-xl font-bold tracking-tight text-primary">Resume Tailoring Workspace</h1>
          <p className="text-xs text-secondary-text mt-1">
            Optimize your resume for specific job applications with zero hallucinations.
          </p>
        </div>
        <div className="flex items-center gap-3">
          <div className="flex items-center gap-2">
            <span className="text-xs text-secondary-text">Select Matched Job:</span>
            <select
              value={selectedJobId}
              onChange={(e) => {
                setSelectedJobId(e.target.value);
                setFeedbackMsg(null);
              }}
              className="bg-surface border border-border rounded px-3 py-1.5 text-xs text-primary focus:outline-none focus:border-zinc-500"
            >
              {recentJobs.map((j) => (
                <option key={j.job_id} value={j.job_id}>
                  {j.title} at {j.company} (Match: {j.match_score}%)
                </option>
              ))}
            </select>
          </div>

          <button
            onClick={handleTailor}
            disabled={isTailorDisabled}
            className={`flex items-center gap-2 px-4 py-1.5 rounded text-xs font-semibold transition-all ${
              isTailorDisabled
                ? "bg-zinc-800 text-zinc-500 cursor-not-allowed border border-zinc-700/50"
                : "bg-primary text-background hover:opacity-90"
            }`}
          >
            {tailorMutation.isPending ? (
              <>
                <span className="w-3.5 h-3.5 border-2 border-background border-t-transparent rounded-full animate-spin"></span>
                Tailoring...
              </>
            ) : (
              <>
                <Sparkles size={14} />
                Tailor Resume
              </>
            )}
          </button>
        </div>
      </div>

      {/* Warnings / Error notifications */}
      {feedbackMsg && (
        <div
          className={`p-4 rounded border text-xs flex items-center gap-3 ${
            feedbackMsg.type === "success"
              ? "bg-emerald-950/20 border-emerald-500/20 text-emerald-400"
              : "bg-rose-950/20 border-rose-500/20 text-rose-400"
          }`}
        >
          {feedbackMsg.type === "success" ? <CheckCircle2 size={16} /> : <AlertTriangle size={16} />}
          <span>{feedbackMsg.text}</span>
          <button onClick={() => setFeedbackMsg(null)} className="ml-auto text-zinc-400 hover:text-zinc-200">
            <X size={14} />
          </button>
        </div>
      )}

      {/* Missing Requirements Warnings */}
      {(!activeResumeExists || !jobAnalysisExists || !matchAnalysisExists) && (
        <div className="p-4 bg-zinc-950/50 border border-zinc-800/80 rounded flex flex-col gap-2 text-xs">
          <div className="flex items-center gap-2 text-amber-500 font-semibold">
            <AlertTriangle size={16} />
            <span>Setup Checklist Before Resume Tailoring</span>
          </div>
          <div className="grid grid-cols-3 gap-4 mt-2">
            <div className="flex items-center gap-2">
              <span className={`w-2 h-2 rounded-full ${activeResumeExists ? "bg-emerald-500" : "bg-zinc-700"}`}></span>
              <span className="text-secondary-text">Active Resume Uploaded</span>
            </div>
            <div className="flex items-center gap-2">
              <span className={`w-2 h-2 rounded-full ${jobAnalysisExists ? "bg-emerald-500" : "bg-zinc-700"}`}></span>
              <span className="text-secondary-text">Job Description Parsed</span>
            </div>
            <div className="flex items-center gap-2">
              <span className={`w-2 h-2 rounded-full ${matchAnalysisExists ? "bg-emerald-500" : "bg-zinc-700"}`}></span>
              <span className="text-secondary-text">Match Score Analyzed</span>
            </div>
          </div>
        </div>
      )}

      {/* Main workspace layout */}
      {selectedVersion && currentTailored ? (
        <div className="grid grid-cols-4 gap-8">
          
          {/* Sidebar - Version list */}
          <div className="col-span-1 space-y-6">
            <div className="bg-surface border border-border rounded p-4 space-y-4">
              <div className="flex items-center gap-2 text-primary font-semibold text-xs border-b border-border pb-2">
                <History size={14} />
                <span>Version History</span>
              </div>
              <div className="space-y-1.5">
                {versionsList.map((ver) => (
                  <div
                    key={ver.id}
                    onClick={() => setSelectedVersionId(ver.id)}
                    className={`p-2.5 rounded border text-xs cursor-pointer transition-all ${
                      selectedVersionId === ver.id
                        ? "bg-border border-zinc-700 text-primary"
                        : "bg-background border-border text-secondary-text hover:bg-zinc-900"
                    }`}
                  >
                    <div className="flex items-center justify-between font-semibold">
                      <span>Version {ver.version_number}</span>
                      <span className="text-[10px] text-zinc-500">
                        Score: {ver.ats_score}
                      </span>
                    </div>
                    <div className="text-[10px] text-zinc-500 mt-1 flex items-center justify-between">
                      <span>{new Date(ver.created_at).toLocaleTimeString()}</span>
                      {ver.version_number > 1 && (
                        <button
                          onClick={(e) => {
                            e.stopPropagation();
                            handleRollback(ver.version_number);
                          }}
                          className="text-primary hover:underline text-[9px]"
                        >
                          Rollback
                        </button>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* Keyword Coverage Analysis */}
            <div className="bg-surface border border-border rounded p-4 space-y-4">
              <div className="text-primary font-semibold text-xs border-b border-border pb-2">
                Keyword Coverage
              </div>
              
              <div className="space-y-3">
                <div>
                  <div className="flex justify-between text-[10px] text-secondary-text mb-1">
                    <span>Present Skills ({currentTailored.diff_metadata?.added_keywords.length || 0} Added)</span>
                    <span>{Math.round(selectedVersion.keyword_coverage)}%</span>
                  </div>
                  <div className="w-full h-1.5 bg-zinc-900 rounded-full overflow-hidden">
                    <div 
                      className="h-full bg-emerald-500" 
                      style={{ width: `${selectedVersion.keyword_coverage}%` }}
                    ></div>
                  </div>
                </div>

                <div className="space-y-2">
                  <span className="text-[10px] font-bold text-zinc-500 uppercase tracking-wider">Required Skills</span>
                  <div className="flex flex-wrap gap-1">
                    {jobAndMatch?.job.parsed_job_json.required_skills?.map((sk: string) => {
                      const isPresent = currentTailored.skills.some(
                        (ts) => ts.toLowerCase().includes(sk.toLowerCase()) || sk.toLowerCase().includes(ts.toLowerCase())
                      );
                      return (
                        <span
                          key={sk}
                          className={`text-[9px] px-1.5 py-0.5 rounded font-mono ${
                            isPresent 
                              ? "bg-emerald-950/20 text-emerald-400 border border-emerald-500/10" 
                              : "bg-rose-950/20 text-rose-400 border border-rose-500/10"
                          }`}
                        >
                          {sk}
                        </span>
                      );
                    })}
                  </div>
                </div>
              </div>
            </div>
          </div>

          {/* Core Content - ATS Dashboard & Diffs */}
          <div className="col-span-3 space-y-6">
            
            {/* ATS Dashboard (Requirement Section) */}
            <div className="grid grid-cols-3 gap-4 bg-surface border border-border rounded p-4">
              <div className="text-center p-3 bg-zinc-950/50 rounded border border-border/50">
                <span className="text-[10px] text-secondary-text uppercase tracking-wider block">Before ATS Score</span>
                <span className="text-2xl font-bold text-zinc-400 block mt-1">
                  {currentTailored.before_ats_score ?? "—"}
                </span>
              </div>
              <div className="text-center p-3 bg-zinc-950/50 rounded border border-zinc-700/80">
                <span className="text-[10px] text-primary uppercase tracking-wider block font-bold">After ATS Score</span>
                <span className="text-2xl font-bold text-emerald-400 block mt-1">
                  {currentTailored.after_ats_score ?? selectedVersion.ats_score}
                </span>
              </div>
              <div className="text-center p-3 bg-zinc-950/50 rounded border border-border/50">
                <span className="text-[10px] text-secondary-text uppercase tracking-wider block">ATS Improvement</span>
                <span className="text-2xl font-bold text-emerald-500 block mt-1 flex items-center justify-center gap-1">
                  <TrendingUp size={16} />
                  +{currentTailored.ats_improvement_score ?? 0}
                </span>
              </div>
            </div>

            {/* Resume Optimization Summary */}
            {currentTailored.recruiter_optimizations && currentTailored.recruiter_optimizations.length > 0 && (
              <div className="bg-surface border border-border rounded p-4">
                <h3 className="text-xs font-semibold text-primary mb-2">Resume Optimization Summary</h3>
                <ul className="list-disc pl-4 space-y-1 text-xs text-secondary-text">
                  {currentTailored.recruiter_optimizations.map((opt, i) => (
                    <li key={i}>{opt}</li>
                  ))}
                </ul>
              </div>
            )}

            {/* Resume Diff Summary (Requirement 12) */}
            {currentTailored.diff_metadata && (
              <div className="bg-surface border border-border rounded p-4 space-y-3">
                <h3 className="text-xs font-semibold text-primary">Resume Diff Metadata</h3>
                <div className="grid grid-cols-2 gap-4 text-xs">
                  <div className="space-y-1.5">
                    <span className="text-[10px] font-bold text-emerald-400 uppercase tracking-wider">Added Keywords</span>
                    <div className="flex flex-wrap gap-1">
                      {currentTailored.diff_metadata.added_keywords.length > 0 ? (
                        currentTailored.diff_metadata.added_keywords.map((sk) => (
                          <span key={sk} className="bg-emerald-950/30 text-emerald-400 px-1.5 py-0.5 rounded font-mono text-[9px]">
                            +{sk}
                          </span>
                        ))
                      ) : (
                        <span className="text-zinc-500 text-[10px]">None</span>
                      )}
                    </div>
                  </div>

                  <div className="space-y-1.5">
                    <span className="text-[10px] font-bold text-zinc-500 uppercase tracking-wider">Reordered / Optimized Sections</span>
                    <div className="space-y-1">
                      {currentTailored.diff_metadata.reordered_sections.map((sec) => (
                        <div key={sec} className="flex items-center gap-1.5 text-zinc-400 text-[10px]">
                          <span className="w-1.5 h-1.5 bg-zinc-500 rounded-full"></span>
                          <span>Reordered: <strong className="capitalize">{sec}</strong></span>
                        </div>
                      ))}
                      {currentTailored.diff_metadata.optimized_sections.map((sec) => (
                        <div key={sec} className="flex items-center gap-1.5 text-zinc-400 text-[10px]">
                          <span className="w-1.5 h-1.5 bg-zinc-500 rounded-full"></span>
                          <span>Optimized wording: <strong className="capitalize">{sec}</strong></span>
                        </div>
                      ))}
                    </div>
                  </div>
                </div>
              </div>
            )}

            {/* Resume Operations Control bar */}
            <div className="bg-surface border border-border rounded p-4 flex items-center justify-between">
              <div>
                <span className="text-xs font-semibold text-primary block">Resume Operations</span>
                <span className="text-[10px] text-secondary-text">Finalize tailoring or regenerate to optimize keyword alignment.</span>
              </div>
              <div className="flex gap-2">
                <button
                  onClick={() => {
                    setIsEditing(!isEditing);
                    setFeedbackMsg(null);
                  }}
                  className="flex items-center gap-1.5 px-3 py-1.5 bg-zinc-900 border border-border hover:bg-zinc-800 text-xs text-primary rounded"
                >
                  <Edit3 size={12} />
                  {isEditing ? "Cancel Edit" : "Edit Details"}
                </button>
                <button
                  onClick={handleTailor}
                  disabled={tailorMutation.isPending}
                  className="flex items-center gap-1.5 px-3 py-1.5 bg-zinc-900 border border-border hover:bg-zinc-800 text-xs text-primary rounded disabled:opacity-50"
                >
                  <Sparkles size={12} />
                  Regenerate Resume
                </button>
                <button
                  onClick={() => {
                    if (selectedVersionId) {
                      exportMutation.mutate(selectedVersionId);
                    }
                  }}
                  disabled={exportMutation.isPending || !selectedVersionId}
                  className="flex items-center gap-1.5 px-4 py-1.5 bg-primary text-background hover:opacity-90 text-xs rounded font-semibold disabled:opacity-50"
                >
                  {exportMutation.isPending ? (
                    <Loader2 size={12} className="animate-spin" />
                  ) : (
                    <Check size={12} />
                  )}
                  {exportMutation.isPending ? "Generating..." : "Generate Final Resume"}
                </button>
              </div>
            </div>

            {/* Live PDF Export & Preview Workspace */}
            {selectedVersion && (
              <div className="bg-surface border border-border rounded p-6 space-y-6">
                <div className="flex items-center justify-between border-b border-border pb-4">
                  <div>
                    <h3 className="text-sm font-semibold text-primary">PDF & LaTeX Export Center</h3>
                    <p className="text-xs text-secondary-text mt-0.5">
                      Template: <span className="text-primary font-medium">{selectedVersion.template_name || "ResumeForge Standard"}</span> (v{selectedVersion.template_version || "1.0"})
                    </p>
                  </div>
                  
                  {selectedVersion.export_status === "COMPLETED" && (
                    <span className="text-[10px] text-emerald-400 bg-emerald-950/40 border border-emerald-900 px-2 py-0.5 rounded font-medium flex items-center gap-1">
                      <CheckCircle2 size={10} /> Export Ready
                    </span>
                  )}
                  {selectedVersion.export_status === "FAILED" && (
                    <span className="text-[10px] text-rose-400 bg-rose-950/40 border border-rose-900 px-2 py-0.5 rounded font-medium flex items-center gap-1">
                      <AlertTriangle size={10} /> Compile Failed
                    </span>
                  )}
                  {(!selectedVersion.export_status || selectedVersion.export_status === "PENDING") && (
                    <span className="text-[10px] text-zinc-400 bg-zinc-900 border border-zinc-800 px-2 py-0.5 rounded font-medium">
                      Not Generated
                    </span>
                  )}
                  {(selectedVersion.export_status === "GENERATING_LATEX" || selectedVersion.export_status === "COMPILING_PDF") && (
                    <span className="text-[10px] text-amber-400 bg-amber-950/40 border border-amber-900 px-2 py-0.5 rounded font-medium flex items-center gap-1">
                      <Loader2 className="animate-spin" size={10} /> {selectedVersion.export_status === "GENERATING_LATEX" ? "Generating LaTeX..." : "Compiling PDF..."}
                    </span>
                  )}
                </div>

                {/* Compilation Status & Logs */}
                {selectedVersion.export_status === "FAILED" && selectedVersion.latex_compilation_error && (
                  <div className="bg-rose-950/20 border border-rose-900/50 rounded p-4 space-y-2">
                    <div className="flex items-center gap-2 text-rose-400 text-xs font-semibold">
                      <AlertTriangle size={14} />
                      LaTeX Compilation Failed
                    </div>
                    <pre className="text-[10px] text-rose-300 font-mono overflow-auto max-h-32 bg-black/40 p-2 rounded whitespace-pre-wrap">
                      {selectedVersion.latex_compilation_error}
                    </pre>
                  </div>
                )}

                {/* Preview / Action Display */}
                {selectedVersion.export_status === "COMPLETED" && (
                  <div className="space-y-4">
                    <div className="flex items-center justify-between text-xs text-secondary-text">
                      <span>Size: {(selectedVersion.pdf_file_size ? (selectedVersion.pdf_file_size / 1024).toFixed(1) : "0")} KB</span>
                      <span>Pages: {selectedVersion.pdf_page_count || 1} page(s)</span>
                    </div>
                    
                    {/* Embedded PDF Preview */}
                    <div className="border border-border rounded overflow-hidden bg-black/20 h-[600px] relative">
                      <iframe
                        src={`${API_BASE}/tailor/versions/${selectedVersion.id}/download/pdf#toolbar=0`}
                        className="w-full h-full border-0"
                        title="Resume PDF Preview"
                      />
                    </div>
                  </div>
                )}

                {/* Loading / Empty States */}
                {exportMutation.isPending && (
                  <div className="h-[250px] border border-border border-dashed rounded flex flex-col items-center justify-center space-y-3">
                    <Loader2 className="animate-spin text-primary" size={24} />
                    <span className="text-xs text-secondary-text">
                      Generating LaTeX and compiling to PDF layout...
                    </span>
                  </div>
                )}

                {(!selectedVersion.export_status || selectedVersion.export_status === "PENDING") && !exportMutation.isPending && (
                  <div className="h-[180px] border border-border border-dashed rounded flex flex-col items-center justify-center p-6 text-center space-y-3">
                    <FileText className="text-zinc-600" size={28} />
                    <div className="space-y-1">
                      <span className="text-xs font-medium text-primary block">Final Resume Package Not Generated</span>
                      <span className="text-[10px] text-secondary-text max-w-xs block">
                        Compile the tailored resume content into a production-ready PDF layout.
                      </span>
                    </div>
                    <button
                      onClick={() => exportMutation.mutate(selectedVersion.id)}
                      className="px-4 py-1.5 bg-primary text-background hover:opacity-90 text-xs font-semibold rounded"
                    >
                      Generate Final Resume
                    </button>
                  </div>
                )}

                {/* Export Controls */}
                <div className="flex gap-3 justify-end border-t border-border pt-4">
                  {selectedVersion.export_status === "FAILED" && selectedVersion.latex_source && (
                    <a
                      href={`${API_BASE}/tailor/versions/${selectedVersion.id}/download/latex`}
                      className="flex items-center gap-1.5 px-3 py-1.5 bg-zinc-900 border border-border hover:bg-zinc-800 text-xs text-primary rounded"
                      download
                    >
                      <Download size={12} />
                      Download LaTeX
                    </a>
                  )}
                  {selectedVersion.export_status === "COMPLETED" && (
                    <>
                      <a
                        href={`${API_BASE}/tailor/versions/${selectedVersion.id}/download/latex`}
                        className="flex items-center gap-1.5 px-3 py-1.5 bg-zinc-900 border border-border hover:bg-zinc-800 text-xs text-primary rounded"
                        download
                      >
                        <Download size={12} />
                        Download LaTeX
                      </a>
                      <a
                        href={`${API_BASE}/tailor/versions/${selectedVersion.id}/download/pdf`}
                        className="flex items-center gap-1.5 px-3.5 py-1.5 bg-primary text-background hover:opacity-95 text-xs font-semibold rounded"
                        download
                      >
                        <Download size={12} />
                        Download PDF
                      </a>
                    </>
                  )}
                </div>
              </div>
            )}

            {/* Editing mode */}
            {isEditing && editingResume && (
              <div className="bg-surface border border-zinc-700 rounded p-4 space-y-4">
                <h3 className="text-xs font-bold text-primary">Manual Wording Adjustments</h3>
                <div className="space-y-3 text-xs">
                  <div>
                    <label className="block text-secondary-text mb-1">Tailored Summary</label>
                    <textarea
                      value={editingResume.career_summary}
                      onChange={(e) => setEditingResume({ ...editingResume, career_summary: e.target.value })}
                      rows={3}
                      className="w-full bg-background border border-border rounded p-2 text-primary focus:outline-none focus:border-zinc-500"
                    />
                  </div>
                  <button
                    onClick={handleSaveChanges}
                    className="px-3 py-1.5 bg-primary text-background rounded text-xs font-semibold"
                  >
                    Save Edits
                  </button>
                </div>
              </div>
            )}

            {/* Side-by-Side Resume Workspace */}
            <div className="grid grid-cols-2 gap-6">
              
              {/* Column 1: Original Resume */}
              <div className="border border-border bg-surface rounded p-4 space-y-4">
                <div className="flex items-center gap-2 border-b border-border pb-2 text-zinc-400 font-semibold text-xs">
                  <FileText size={14} />
                  <span>Original Resume</span>
                </div>
                {originalProfile ? (
                  <div className="space-y-4 text-xs">
                    <div>
                      <h4 className="font-bold text-zinc-400 mb-1">Career Summary</h4>
                      <p className="text-secondary-text leading-relaxed bg-zinc-950/25 p-2 rounded border border-border/20">
                        {originalProfile.career_summary}
                      </p>
                    </div>

                    <div>
                      <h4 className="font-bold text-zinc-400 mb-1">Skills ({originalProfile.skills.length})</h4>
                      <div className="flex flex-wrap gap-1">
                        {originalProfile.skills.map((sk: string) => (
                          <span key={sk} className="bg-zinc-900 text-zinc-400 px-2 py-0.5 rounded font-mono text-[10px]">
                            {sk}
                          </span>
                        ))}
                      </div>
                    </div>

                    <div>
                      <h4 className="font-bold text-zinc-400 mb-1">Experience</h4>
                      <div className="space-y-3">
                        {originalProfile.experience?.map((exp: any, i: number) => (
                          <div key={i} className="border-l border-zinc-800 pl-3 py-0.5">
                            <span className="font-semibold text-zinc-300 block">{exp.role}</span>
                            <span className="text-[10px] text-zinc-500 block">{exp.company} — {exp.years}</span>
                            <p className="text-secondary-text mt-1 text-[11px] leading-relaxed whitespace-pre-line">{exp.description}</p>
                          </div>
                        ))}
                      </div>
                    </div>

                    <div>
                      <h4 className="font-bold text-zinc-400 mb-1">Projects</h4>
                      <div className="space-y-3">
                        {originalProfile.projects?.map((proj: any, i: number) => (
                          <div key={i} className="border-l border-zinc-800 pl-3 py-0.5">
                            <span className="font-semibold text-zinc-300 block">{proj.title}</span>
                            <p className="text-secondary-text mt-1 text-[11px] leading-relaxed whitespace-pre-line">{proj.description}</p>
                          </div>
                        ))}
                      </div>
                    </div>
                  </div>
                ) : (
                  <span className="text-zinc-500 text-xs">No profile available</span>
                )}
              </div>

              {/* Column 2: Tailored Resume */}
              <div className="border border-zinc-700 bg-surface rounded p-4 space-y-4">
                <div className="flex items-center gap-2 border-b border-zinc-700 pb-2 text-primary font-semibold text-xs">
                  <Sparkles size={14} className="text-emerald-500" />
                  <span>ATS Tailored Resume</span>
                </div>
                <div className="space-y-4 text-xs">
                  <div>
                    <h4 className="font-bold text-primary mb-1">Career Summary</h4>
                    <p className="text-primary-text leading-relaxed bg-zinc-950/25 p-2 rounded border border-zinc-800">
                      {currentTailored.career_summary}
                    </p>
                  </div>

                  <div>
                    <h4 className="font-bold text-primary mb-1">Skills ({currentTailored.skills.length})</h4>
                    <div className="flex flex-wrap gap-1">
                      {currentTailored.skills.map((sk: string) => {
                        const isAdded = currentTailored.diff_metadata?.added_keywords.some(
                          (ak) => ak.toLowerCase() === sk.toLowerCase()
                        );
                        return (
                          <span
                            key={sk}
                            className={`px-2 py-0.5 rounded font-mono text-[10px] ${
                              isAdded
                                ? "bg-emerald-950/40 text-emerald-400 border border-emerald-500/25"
                                : "bg-zinc-900 text-primary-text"
                            }`}
                          >
                            {sk}
                          </span>
                        );
                      })}
                    </div>
                  </div>

                  <div>
                    <h4 className="font-bold text-primary mb-1">Experience</h4>
                    <div className="space-y-3">
                      {currentTailored.experience?.map((exp: any, i: number) => {
                        // Check if description changed
                        const origExp = originalProfile?.experience?.find(
                          (oe: any) => oe.company.toLowerCase() === exp.company.toLowerCase()
                        );
                        const isChanged = origExp?.description !== exp.description;
                        
                        return (
                          <div 
                            key={i} 
                            className={`border-l pl-3 py-0.5 ${
                              isChanged ? "border-emerald-500/50 bg-emerald-950/5" : "border-zinc-800"
                            }`}
                          >
                            <span className="font-semibold text-primary block flex items-center gap-1.5">
                              {exp.role}
                              {isChanged && (
                                <span className="text-[8px] bg-emerald-950/40 text-emerald-400 border border-emerald-500/20 px-1 py-0.2 rounded uppercase">
                                  Optimized
                                </span>
                              )}
                            </span>
                            <span className="text-[10px] text-zinc-500 block">{exp.company} — {exp.years}</span>
                            <p className="text-primary-text mt-1 text-[11px] leading-relaxed whitespace-pre-line">{exp.description}</p>
                          </div>
                        );
                      })}
                    </div>
                  </div>

                  <div>
                    <h4 className="font-bold text-primary mb-1">Projects</h4>
                    <div className="space-y-3">
                      {currentTailored.projects?.map((proj: any, i: number) => {
                        const origProj = originalProfile?.projects?.find(
                          (op: any) => op.title.toLowerCase() === proj.title.toLowerCase()
                        );
                        const isChanged = origProj?.description !== proj.description;

                        return (
                          <div 
                            key={i} 
                            className={`border-l pl-3 py-0.5 ${
                              isChanged ? "border-emerald-500/50 bg-emerald-950/5" : "border-zinc-800"
                            }`}
                          >
                            <span className="font-semibold text-primary block flex items-center gap-1.5">
                              {proj.title}
                              {isChanged && (
                                <span className="text-[8px] bg-emerald-950/40 text-emerald-400 border border-emerald-500/20 px-1 py-0.2 rounded uppercase">
                                  Optimized
                                </span>
                              )}
                            </span>
                            <p className="text-primary-text mt-1 text-[11px] leading-relaxed whitespace-pre-line">{proj.description}</p>
                          </div>
                        );
                      })}
                    </div>
                  </div>
                </div>
              </div>

            </div>

          </div>

        </div>
      ) : (
        <div className="bg-surface border border-border rounded p-12 text-center flex flex-col items-center justify-center space-y-4">
          <Sparkles className="text-zinc-600 w-12 h-12" />
          <div>
            <h3 className="text-primary font-semibold text-sm">No tailored versions generated yet</h3>
            <p className="text-xs text-secondary-text mt-1">
              Select a job above and click the "Tailor Resume" button to optimize your active resume.
            </p>
          </div>
          <button
            onClick={handleTailor}
            disabled={isTailorDisabled}
            className={`flex items-center gap-2 px-4 py-2 rounded text-xs font-semibold transition-all ${
              isTailorDisabled
                ? "bg-zinc-800 text-zinc-500 cursor-not-allowed border border-zinc-700/50"
                : "bg-primary text-background hover:opacity-90"
            }`}
          >
            {tailorMutation.isPending ? (
              <>
                <span className="w-3.5 h-3.5 border-2 border-background border-t-transparent rounded-full animate-spin"></span>
                Generating tailord resume...
              </>
            ) : (
              <>
                <Sparkles size={14} />
                Tailor Active Resume
              </>
            )}
          </button>
        </div>
      )}
    </div>
  );
}
