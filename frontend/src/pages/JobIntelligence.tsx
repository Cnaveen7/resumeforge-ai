import React, { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { 
  Search, 
  Link as LinkIcon, 
  AlertTriangle, 
  TrendingUp, 
  CheckCircle2, 
  XCircle, 
  ArrowRight, 
  Clock, 
  Briefcase, 
  MapPin, 
  RotateCcw, 
  Sparkles, 
  FileText, 
  CheckCircle,
  HelpCircle
} from "lucide-react";

const API_BASE = "http://localhost:8000/api/v1";

interface JobDetails {
  title: string;
  company: string;
  location: string;
  required_skills: string[];
  preferred_skills: string[];
  experience_requirements: string;
  technologies: string[];
  domain_knowledge: string[];
}

interface MatchAnalysis {
  id: string;
  resume_id: string;
  job_id: string;
  match_score: number;
  matched_skills: string[];
  missing_skills: string[];
  strengths: string[];
  weaknesses: string[];
  recommendations: string[];
  created_at: string;
}

interface HistoryItem {
  match_analysis_id: string;
  job_id: string;
  title: string;
  company: string;
  match_score: number;
  created_at: string;
}

export default function JobIntelligence() {
  const queryClient = useQueryClient();
  
  // Inputs state
  const [jobUrl, setJobUrl] = useState("");
  const [jobDescription, setJobDescription] = useState("");
  
  // Currently displayed result state (holds job and match details)
  const [selectedResult, setSelectedResult] = useState<{
    job: { id: string; title: string; company: string; location: string; job_url?: string; job_description: string; parsed_job_json: JobDetails };
    match_analysis: MatchAnalysis;
  } | null>(null);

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

  // 2. Fetch recent analysis history
  const { data: history = [], isLoading: loadingHistory, refetch: refetchHistory } = useQuery<HistoryItem[]>({
    queryKey: ["jobHistory"],
    queryFn: async () => {
      const res = await fetch(`${API_BASE}/jobs/recent`);
      if (!res.ok) throw new Error("Failed to load analysis history");
      return res.json();
    }
  });

  // 3. Fetch specific job & match analysis details (used when history item is selected)
  const fetchSpecificAnalysis = useMutation({
    mutationFn: async (jobId: string) => {
      const res = await fetch(`${API_BASE}/jobs/${jobId}`);
      if (!res.ok) throw new Error("Failed to load historical match record");
      return res.json();
    },
    onSuccess: (data) => {
      setSelectedResult(data);
      // Pre-fill inputs with the history item details
      setJobUrl(data.job.job_url || "");
      setJobDescription(data.job.job_description || "");
    }
  });

  // 4. Run new job analysis mutation
  const analyzeMutation = useMutation({
    mutationFn: async (payload: { job_description: string; job_url: string }) => {
      const res = await fetch(`${API_BASE}/jobs/analyze`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
      });
      if (!res.ok) {
        const err = await res.json();
        throw new Error(err.reason || err.detail || "Analysis failed");
      }
      return res.json();
    },
    onSuccess: (data) => {
      setSelectedResult(data);
      queryClient.invalidateQueries({ queryKey: ["jobHistory"] });
    }
  });

  const handleAnalyze = (e: React.FormEvent) => {
    e.preventDefault();
    if (!jobUrl.trim() && jobDescription.trim().length < 50) return;
    
    analyzeMutation.mutate({
      job_description: jobDescription,
      job_url: jobUrl
    });
  };

  const selectHistoryItem = (jobId: string) => {
    fetchSpecificAnalysis.mutate(jobId);
  };

  const getScoreColor = (score: number) => {
    if (score >= 80) return "text-emerald-500 stroke-emerald-500 border-emerald-500/20 bg-emerald-950/20";
    if (score >= 50) return "text-amber-500 stroke-amber-500 border-amber-500/20 bg-amber-950/20";
    return "text-rose-500 stroke-rose-500 border-rose-500/20 bg-rose-950/20";
  };

  const getScoreBg = (score: number) => {
    if (score >= 80) return "bg-emerald-500";
    if (score >= 50) return "bg-amber-500";
    return "bg-rose-500";
  };

  return (
    <div className="flex gap-8 h-full">
      {/* Main Workspace Area */}
      <div className="flex-1 space-y-6 max-w-4xl pb-16">
        
        {/* Header Block */}
        <div className="flex justify-between items-start border-b border-border pb-5">
          <div>
            <h2 className="text-xl font-bold tracking-tight text-primary flex items-center gap-2">
              <Sparkles size={20} className="text-secondary-text" />
              Job Intelligence
            </h2>
            <p className="text-xs text-secondary-text mt-1">
              Extract requirements from any job listing and evaluate compatibility against your active candidate profile.
            </p>
          </div>
          
          {/* Active Profile Status Badge */}
          <div className="bg-surface border border-border px-3 py-1.5 rounded-lg flex items-center gap-2.5">
            <span className="w-1.5 h-1.5 rounded-full bg-success animate-pulse"></span>
            <div>
              <span className="text-[9px] uppercase tracking-wider text-secondary-text block">Active Profile</span>
              <span className="text-xs font-semibold text-primary">
                {loadingActiveResume ? "Loading..." : activeResume ? activeResume.parsed_resume?.name : "No Active Resume"}
              </span>
            </div>
          </div>
        </div>

        {/* Missing Resume Alert Block */}
        {!loadingActiveResume && !activeResume && (
          <div className="bg-rose-950/20 border border-rose-900/30 text-rose-200 p-4 rounded-lg flex gap-3 text-xs">
            <AlertTriangle size={18} className="text-rose-400 shrink-0" />
            <div className="space-y-1">
              <p className="font-semibold">Candidate Resume Required</p>
              <p className="text-secondary-text">
                Please upload and activate a candidate resume in the <strong>Resume Workspace</strong> before starting a job match analysis.
              </p>
            </div>
          </div>
        )}

        {/* Input Form card */}
        <div className="bg-surface border border-border rounded-lg p-6 space-y-5">
          <h3 className="font-semibold text-xs tracking-wider uppercase text-secondary-text">
            Analyze New Job Opening
          </h3>
          
          <form onSubmit={handleAnalyze} className="space-y-4">
            {/* Job URL field */}
            <div className="space-y-1.5">
              <label htmlFor="jobUrl" className="text-xs font-medium text-secondary-text flex items-center gap-1.5">
                <LinkIcon size={13} />
                Job URL (optional)
              </label>
              <input
                id="jobUrl"
                type="text"
                placeholder="https://example.com/jobs/staff-software-engineer"
                className="w-full bg-background border border-border rounded-md px-3 py-2 text-xs text-primary placeholder-zinc-600 focus:outline-none focus:border-zinc-500 transition-colors"
                value={jobUrl}
                onChange={(e) => setJobUrl(e.target.value)}
                disabled={analyzeMutation.isPending || !activeResume}
              />
            </div>

            {/* Job Description field */}
            <div className="space-y-1.5">
              <label htmlFor="jobDescription" className="text-xs font-medium text-secondary-text flex items-center gap-1.5">
                <FileText size={13} />
                Raw Job Description
              </label>
              <textarea
                id="jobDescription"
                rows={6}
                placeholder="Paste the complete job description text, requirements, responsibilities, and instructions..."
                className="w-full bg-background border border-border rounded-md px-3 py-2 text-xs text-primary placeholder-zinc-600 focus:outline-none focus:border-zinc-500 transition-colors resize-y font-mono"
                value={jobDescription}
                onChange={(e) => setJobDescription(e.target.value)}
                disabled={analyzeMutation.isPending || !activeResume}
              />
            </div>

            {/* Action buttons */}
            <div className="flex items-center justify-between pt-2">
              <span className="text-[10px] text-zinc-500">
                {analyzeMutation.isPending ? "Connecting to Gemini intelligence..." : "Uses Gemini 2.5 Structured Output"}
              </span>
              
              <button
                type="submit"
                className="bg-primary text-background font-semibold text-xs px-4 py-2.5 rounded-md hover:bg-zinc-200 transition-all flex items-center gap-2 cursor-pointer disabled:opacity-50 disabled:cursor-not-allowed"
                disabled={analyzeMutation.isPending || !activeResume || (!jobUrl.trim() && jobDescription.trim().length < 50)}
              >
                {analyzeMutation.isPending ? (
                  <>
                    <span className="w-3.5 h-3.5 border-2 border-background border-t-transparent rounded-full animate-spin"></span>
                    Analyzing...
                  </>
                ) : (
                  <>
                    <Search size={14} />
                    Analyze Job Match
                  </>
                )}
              </button>
            </div>
          </form>
        </div>

        {/* Mutation Errors block */}
        {analyzeMutation.isError && (
          <div className="bg-rose-950/20 border border-rose-900/30 text-rose-200 p-4 rounded-lg flex justify-between items-center text-xs">
            <div className="flex gap-2">
              <XCircle size={16} className="text-rose-400 shrink-0 mt-0.5" />
              <div>
                <p className="font-semibold">Analysis Failed</p>
                <p className="text-secondary-text">{analyzeMutation.error.message}</p>
              </div>
            </div>
            <button
              onClick={() => analyzeMutation.reset()}
              className="text-xs bg-zinc-800 hover:bg-zinc-700 px-3 py-1.5 rounded text-primary flex items-center gap-1 border border-border"
            >
              <RotateCcw size={12} /> Dismiss
            </button>
          </div>
        )}

        {/* Skeleton Loaders (Strict: Never show plain "Loading...") */}
        {analyzeMutation.isPending && (
          <div className="space-y-6">
            {/* Header skeletons */}
            <div className="bg-surface border border-border rounded-lg p-6 space-y-4 animate-pulse">
              <div className="h-4 bg-border rounded w-1/3"></div>
              <div className="grid grid-cols-3 gap-4">
                <div className="h-10 bg-border rounded col-span-2"></div>
                <div className="h-10 bg-border rounded"></div>
              </div>
            </div>
            {/* Grid Skeletons */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              <div className="bg-surface border border-border rounded-lg p-6 h-64 animate-pulse col-span-2">
                <div className="h-5 bg-border rounded w-1/4 mb-4"></div>
                <div className="space-y-2">
                  <div className="h-3 bg-border rounded"></div>
                  <div className="h-3 bg-border rounded w-5/6"></div>
                  <div className="h-3 bg-border rounded w-4/5"></div>
                </div>
              </div>
              <div className="bg-surface border border-border rounded-lg p-6 h-64 animate-pulse">
                <div className="h-24 w-24 rounded-full bg-border mx-auto mb-4"></div>
                <div className="h-4 bg-border rounded w-1/2 mx-auto"></div>
              </div>
            </div>
          </div>
        )}

        {/* Results Container */}
        {selectedResult && !analyzeMutation.isPending && (
          <div className="space-y-6 animate-fade-in">
            
            {/* Summary details card */}
            <div className="bg-surface border border-border rounded-lg p-6 flex flex-col md:flex-row md:items-center justify-between gap-6">
              <div className="space-y-2">
                <div className="flex items-center gap-2 text-secondary-text text-xs">
                  <Briefcase size={14} />
                  <span className="font-semibold text-primary">{selectedResult.job.parsed_job_json.company}</span>
                  <span className="text-zinc-600">•</span>
                  <MapPin size={14} />
                  <span>{selectedResult.job.parsed_job_json.location}</span>
                </div>
                <h1 className="text-lg font-bold text-primary">{selectedResult.job.parsed_job_json.title}</h1>
                <p className="text-xs text-secondary-text font-mono leading-relaxed">
                  Experience: {selectedResult.job.parsed_job_json.experience_requirements}
                </p>
              </div>

              {/* Match Score Gauge */}
              <div className={`p-4 border rounded-xl flex items-center gap-4 ${getScoreColor(selectedResult.match_analysis.match_score)}`}>
                <div className="relative flex items-center justify-center">
                  {/* Radial Gauge SVG */}
                  <svg className="w-16 h-16 transform -rotate-90">
                    <circle
                      cx="32"
                      cy="32"
                      r="28"
                      className="stroke-zinc-800"
                      strokeWidth="5"
                      fill="transparent"
                    />
                    <circle
                      cx="32"
                      cy="32"
                      r="28"
                      strokeWidth="5"
                      fill="transparent"
                      strokeDasharray={175}
                      strokeDashoffset={175 - (175 * selectedResult.match_analysis.match_score) / 100}
                    />
                  </svg>
                  <span className="absolute text-sm font-extrabold text-primary">
                    {selectedResult.match_analysis.match_score}%
                  </span>
                </div>
                <div>
                  <span className="text-[10px] uppercase font-bold tracking-wider text-secondary-text block">Match score</span>
                  <span className="text-xs font-semibold text-primary">
                    {selectedResult.match_analysis.match_score >= 80 ? "Highly Compatible" : selectedResult.match_analysis.match_score >= 50 ? "Moderate Match" : "Significant Gaps"}
                  </span>
                </div>
              </div>
            </div>

            {/* Split layout: Strengths, Weaknesses, Recommendations */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              
              {/* Strengths panel */}
              <div className="bg-surface border border-border rounded-lg p-6 space-y-4">
                <h3 className="text-xs font-bold tracking-wider uppercase text-emerald-400 flex items-center gap-2 border-b border-border pb-3">
                  <CheckCircle2 size={14} /> Strengths
                </h3>
                <ul className="space-y-3">
                  {selectedResult.match_analysis.strengths.map((str, i) => (
                    <li key={i} className="text-xs text-secondary-text leading-relaxed flex gap-2">
                      <span className="text-emerald-500 font-bold">•</span>
                      <span>{str}</span>
                    </li>
                  ))}
                </ul>
              </div>

              {/* Weaknesses panel */}
              <div className="bg-surface border border-border rounded-lg p-6 space-y-4">
                <h3 className="text-xs font-bold tracking-wider uppercase text-rose-400 flex items-center gap-2 border-b border-border pb-3">
                  <XCircle size={14} /> Weaknesses
                </h3>
                <ul className="space-y-3">
                  {selectedResult.match_analysis.weaknesses.map((wk, i) => (
                    <li key={i} className="text-xs text-secondary-text leading-relaxed flex gap-2">
                      <span className="text-rose-500 font-bold">•</span>
                      <span>{wk}</span>
                    </li>
                  ))}
                </ul>
              </div>

              {/* Recommendations panel */}
              <div className="bg-surface border border-border rounded-lg p-6 space-y-4">
                <h3 className="text-xs font-bold tracking-wider uppercase text-amber-400 flex items-center gap-2 border-b border-border pb-3">
                  <TrendingUp size={14} /> Recommendations
                </h3>
                <ul className="space-y-3">
                  {selectedResult.match_analysis.recommendations.map((rec, i) => (
                    <li key={i} className="text-xs text-secondary-text leading-relaxed flex gap-2">
                      <span className="text-amber-500 font-bold">✓</span>
                      <span>{rec}</span>
                    </li>
                  ))}
                </ul>
              </div>
            </div>

            {/* Skills Panel */}
            <div className="bg-surface border border-border rounded-lg p-6 space-y-6">
              
              {/* Matched Skills */}
              <div className="space-y-3">
                <h3 className="text-xs font-bold uppercase tracking-wider text-secondary-text flex items-center gap-2">
                  <span className="w-1.5 h-1.5 rounded-full bg-emerald-500"></span>
                  Matched Skills ({selectedResult.match_analysis.matched_skills.length})
                </h3>
                <div className="flex flex-wrap gap-2">
                  {selectedResult.match_analysis.matched_skills.map((skill) => (
                    <span 
                      key={skill} 
                      className="bg-emerald-950/20 border border-emerald-900/30 text-emerald-400 px-2.5 py-1 rounded text-[11px] font-semibold"
                    >
                      {skill}
                    </span>
                  ))}
                  {selectedResult.match_analysis.matched_skills.length === 0 && (
                    <span className="text-xs text-zinc-600 italic">No matching skills detected.</span>
                  )}
                </div>
              </div>

              {/* Missing Skills */}
              <div className="space-y-3 border-t border-border pt-6">
                <h3 className="text-xs font-bold uppercase tracking-wider text-secondary-text flex items-center gap-2">
                  <span className="w-1.5 h-1.5 rounded-full bg-rose-500"></span>
                  Missing Skills ({selectedResult.match_analysis.missing_skills.length})
                </h3>
                <div className="flex flex-wrap gap-2">
                  {selectedResult.match_analysis.missing_skills.map((skill) => (
                    <span 
                      key={skill} 
                      className="bg-rose-950/20 border border-rose-900/30 text-rose-400 px-2.5 py-1 rounded text-[11px] font-semibold"
                    >
                      {skill}
                    </span>
                  ))}
                  {selectedResult.match_analysis.missing_skills.length === 0 && (
                    <span className="text-xs text-emerald-500 italic">Excellent candidate alignment! No missing skills.</span>
                  )}
                </div>
              </div>

              {/* Technologies Required */}
              <div className="space-y-3 border-t border-border pt-6">
                <h3 className="text-xs font-bold uppercase tracking-wider text-secondary-text flex items-center gap-2">
                  <Briefcase size={12} className="text-secondary-text" />
                  Technologies Mentioned
                </h3>
                <div className="flex flex-wrap gap-2">
                  {selectedResult.job.parsed_job_json.technologies.map((tech) => (
                    <span 
                      key={tech} 
                      className="bg-background border border-border text-secondary-text px-2.5 py-1 rounded text-[11px]"
                    >
                      {tech}
                    </span>
                  ))}
                </div>
              </div>
            </div>

          </div>
        )}

      </div>

      {/* History Sidebar Panel */}
      <aside className="w-80 bg-surface border-l border-border px-5 py-6 space-y-6 select-none h-screen overflow-y-auto shrink-0 hidden lg:block">
        <div>
          <h3 className="text-xs font-bold tracking-wider uppercase text-primary flex items-center gap-2">
            <Clock size={14} /> Recent Analyses
          </h3>
          <p className="text-[10px] text-secondary-text mt-1">Review your recent matches and gaps.</p>
        </div>

        {/* History List */}
        <div className="space-y-3">
          {loadingHistory ? (
            <div className="space-y-2.5">
              <div className="h-12 bg-border/40 rounded animate-pulse"></div>
              <div className="h-12 bg-border/40 rounded animate-pulse"></div>
              <div className="h-12 bg-border/40 rounded animate-pulse"></div>
            </div>
          ) : history.length > 0 ? (
            history.map((item) => {
              const isSelected = selectedResult?.job.id === item.job_id;
              return (
                <div
                  key={item.match_analysis_id}
                  onClick={() => selectHistoryItem(item.job_id)}
                  className={`border p-3.5 rounded-lg cursor-pointer transition-all hover:bg-zinc-900/50 flex flex-col gap-2 ${
                    isSelected ? "border-zinc-500 bg-background" : "border-border bg-background/50"
                  }`}
                >
                  <div className="flex justify-between items-start gap-3">
                    <h4 className="text-xs font-semibold text-primary line-clamp-1 flex-1 leading-normal" title={item.title}>
                      {item.title}
                    </h4>
                    <span className={`text-[10px] font-bold px-1.5 py-0.5 rounded leading-none shrink-0 ${getScoreColor(item.match_score)}`}>
                      {item.match_score}%
                    </span>
                  </div>
                  
                  <div className="flex items-center justify-between text-[9px] text-secondary-text">
                    <span className="truncate max-w-[120px] font-medium">{item.company}</span>
                    <span>{new Date(item.created_at).toLocaleDateString(undefined, {month: 'short', day: 'numeric'})}</span>
                  </div>
                </div>
              );
            })
          ) : (
            <div className="py-8 text-center text-xs text-zinc-600 border border-dashed border-border rounded-lg">
              No recent analyses.
            </div>
          )}
        </div>
      </aside>
    </div>
  );
}
