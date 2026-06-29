import React, { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { 
  FileText, 
  Upload, 
  Check, 
  Loader2, 
  TrendingUp, 
  AlertCircle, 
  Award, 
  Terminal, 
  Briefcase, 
  GraduationCap, 
  ShieldCheck,
  ChevronRight
} from "lucide-react";

const API_BASE = "http://localhost:8000/api/v1";

export default function ResumePage() {
  const queryClient = useQueryClient();
  const [activeTab, setActiveTab] = useState<"profile" | "evaluation">("profile");
  const [selectedResumeId, setSelectedResumeId] = useState<string | null>(null);
  
  // Upload state
  const [isDragging, setIsDragging] = useState(false);
  const [uploadProgress, setUploadProgress] = useState(0);
  const [isProcessing, setIsProcessing] = useState(false);
  const [errorMsg, setErrorMsg] = useState("");

  // 1. Fetch resumes
  const { data: resumes = [], isLoading: loadingResumes } = useQuery({
    queryKey: ["resumes"],
    queryFn: async () => {
      const res = await fetch(`${API_BASE}/resumes`);
      if (!res.ok) throw new Error("Failed to fetch resumes");
      const list = await res.json();
      return list;
    }
  });

  // Automatically select the active resume or first resume on load if none is selected
  React.useEffect(() => {
    if (resumes.length > 0 && !selectedResumeId) {
      const active = resumes.find((r: any) => r.is_active);
      setSelectedResumeId(active ? active.id : resumes[0].id);
    }
  }, [resumes, selectedResumeId]);

  const selectedResume = resumes.find((r: any) => r.id === selectedResumeId);

  // Fetch evaluations for selected resume
  const { data: evalData, refetch: refetchEval, isLoading: loadingEval } = useQuery({
    queryKey: ["evaluations", selectedResumeId],
    queryFn: async () => {
      if (!selectedResumeId) return null;
      const res = await fetch(`${API_BASE}/resumes/${selectedResumeId}/evaluate`, {
        method: "POST"
      });
      if (!res.ok) return null;
      const result = await res.json();
      return result.evaluations;
    },
    enabled: !!selectedResumeId
  });

  // 2. Set active mutation
  const setActiveMutation = useMutation({
    mutationFn: async (id: string) => {
      const res = await fetch(`${API_BASE}/resumes/${id}/active`, {
        method: "POST"
      });
      if (!res.ok) throw new Error("Failed to set active resume");
      return res.json();
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["resumes"] });
    }
  });

  // 3. File upload handler
  const handleFileUpload = async (file: File) => {
    setErrorMsg("");
    setIsProcessing(true);
    setUploadProgress(10);
    
    const formData = new FormData();
    formData.append("file", file);

    const interval = setInterval(() => {
      setUploadProgress((prev) => (prev < 80 ? prev + 15 : prev));
    }, 400);

    try {
      const response = await fetch(`${API_BASE}/resumes/upload`, {
        method: "POST",
        body: formData
      });
      
      clearInterval(interval);
      setUploadProgress(100);

      if (!response.ok) {
        const err = await response.json();
        throw new Error(err.detail || "Upload failed");
      }

      const newResume = await response.json();
      queryClient.invalidateQueries({ queryKey: ["resumes"] });
      setSelectedResumeId(newResume.id);
      
      // Delay reset
      setTimeout(() => {
        setIsProcessing(false);
        setUploadProgress(0);
      }, 500);
      
    } catch (e: any) {
      clearInterval(interval);
      setErrorMsg(e.message);
      setIsProcessing(false);
      setUploadProgress(0);
    }
  };

  const onDragOver = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(true);
  };

  const onDragLeave = () => {
    setIsDragging(false);
  };

  const onDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleFileUpload(e.dataTransfer.files[0]);
    }
  };

  return (
    <div className="grid grid-cols-1 xl:grid-cols-4 gap-8 min-h-[calc(100vh-80px)] animate-fade-in">
      
      {/* Sidebar: List & Uploader */}
      <div className="xl:col-span-1 space-y-6">
        {/* Upload Box */}
        <div 
          onDragOver={onDragOver}
          onDragLeave={onDragLeave}
          onDrop={onDrop}
          className={`bg-surface border-2 border-dashed rounded-lg p-6 text-center transition-colors relative overflow-hidden ${
            isDragging ? "border-primary bg-zinc-900" : "border-border hover:border-zinc-700"
          }`}
        >
          {isProcessing ? (
            <div className="py-6 space-y-3">
              <Loader2 className="mx-auto text-primary animate-spin" size={24} />
              <p className="text-xs text-primary">AI Parsing Candidate Profile...</p>
              <div className="w-full bg-border h-1 rounded-full overflow-hidden">
                <div 
                  className="bg-primary h-full transition-all duration-300" 
                  style={{ width: `${uploadProgress}%` }}
                ></div>
              </div>
            </div>
          ) : (
            <div className="py-4 space-y-2 cursor-pointer relative">
              <input 
                type="file" 
                accept=".pdf,.docx" 
                className="absolute inset-0 opacity-0 cursor-pointer"
                onChange={(e) => {
                  if (e.target.files && e.target.files[0]) {
                    handleFileUpload(e.target.files[0]);
                  }
                }}
              />
              <Upload className="mx-auto text-secondary-text mb-2" size={24} />
              <p className="text-xs font-semibold text-primary">Upload Resume</p>
              <p className="text-[10px] text-secondary-text">PDF or DOCX up to 10MB</p>
            </div>
          )}
        </div>

        {errorMsg && (
          <div className="bg-error/10 border border-error/20 p-3 rounded text-error text-[10px] flex items-center gap-2">
            <AlertCircle size={14} />
            <span>{errorMsg}</span>
          </div>
        )}

        {/* Resumes List */}
        <div className="bg-surface border border-border rounded-lg p-4 space-y-3">
          <h3 className="text-xs font-bold text-primary uppercase tracking-wider">Uploaded Resumes</h3>
          {loadingResumes ? (
            <div className="py-6 text-center text-xs text-secondary-text">Loading list...</div>
          ) : resumes.length === 0 ? (
            <div className="py-6 text-center text-xs text-secondary-text">No resumes uploaded yet.</div>
          ) : (
            <div className="space-y-1 max-h-[300px] overflow-y-auto pr-1">
              {resumes.map((r: any) => (
                <div
                  key={r.id}
                  onClick={() => setSelectedResumeId(r.id)}
                  className={`p-2.5 rounded border text-xs flex items-center justify-between cursor-pointer transition-colors ${
                    selectedResumeId === r.id 
                      ? "bg-border border-zinc-700 text-primary" 
                      : "bg-background/40 border-transparent text-secondary-text hover:bg-zinc-900"
                  }`}
                >
                  <div className="flex items-center gap-2 truncate">
                    <FileText size={14} className={r.is_active ? "text-primary" : "text-zinc-600"} />
                    <span className="truncate font-medium">{r.file_name}</span>
                  </div>
                  {r.is_active ? (
                    <span className="text-[9px] bg-zinc-800 text-primary px-1 py-0.5 rounded font-bold uppercase">Active</span>
                  ) : (
                    <button
                      onClick={(e) => {
                        e.stopPropagation();
                        setActiveMutation.mutate(r.id);
                      }}
                      className="text-[9px] hover:text-primary transition-colors text-zinc-500 font-bold uppercase"
                    >
                      Use
                    </button>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      {/* Main Panel: Intelligence Workspace */}
      <div className="xl:col-span-3 space-y-6">
        {selectedResume ? (
          <div className="bg-surface border border-border rounded-lg flex flex-col h-full">
            
            {/* Header Tabs */}
            <div className="flex border-b border-border px-6 select-none bg-background/25">
              <button
                onClick={() => setActiveTab("profile")}
                className={`py-4 text-xs font-semibold tracking-wide border-b-2 transition-colors mr-6 ${
                  activeTab === "profile" 
                    ? "border-primary text-primary" 
                    : "border-transparent text-secondary-text hover:text-primary"
                }`}
              >
                Candidate Profile
              </button>
              <button
                onClick={() => setActiveTab("evaluation")}
                className={`py-4 text-xs font-semibold tracking-wide border-b-2 transition-colors ${
                  activeTab === "evaluation" 
                    ? "border-primary text-primary" 
                    : "border-transparent text-secondary-text hover:text-primary"
                }`}
              >
                Extraction Evaluations
              </button>
            </div>

            {/* Content Body */}
            <div className="p-6">
              
              {/* TAB 1: PROFILE WORKSPACE */}
              {activeTab === "profile" && (
                <div className="space-y-8">
                  {/* Meta Details Row */}
                  <div className="grid grid-cols-1 md:grid-cols-3 gap-6 border-b border-border pb-6">
                    <div className="bg-background/50 border border-border p-4 rounded">
                      <span className="text-[10px] text-secondary-text uppercase tracking-wider font-bold">Role Classification</span>
                      <p className="text-sm font-semibold text-primary mt-1">{selectedResume.parsed_resume?.candidate_type || "N/A"}</p>
                    </div>
                    <div className="bg-background/50 border border-border p-4 rounded">
                      <span className="text-[10px] text-secondary-text uppercase tracking-wider font-bold">Seniority Level</span>
                      <p className="text-sm font-semibold text-primary mt-1">{selectedResume.parsed_resume?.seniority || "N/A"}</p>
                    </div>
                    <div className="bg-background/50 border border-border p-4 rounded">
                      <span className="text-[10px] text-secondary-text uppercase tracking-wider font-bold">Years of Experience</span>
                      <p className="text-sm font-semibold text-primary mt-1">{selectedResume.parsed_resume?.years_of_experience} Years</p>
                    </div>
                  </div>

                  {/* Career Summary */}
                  <div className="space-y-2">
                    <h4 className="text-xs font-bold uppercase tracking-wider text-primary">Career Summary</h4>
                    <p className="text-xs text-secondary-text leading-relaxed">
                      {selectedResume.parsed_resume?.career_summary || "No career summary available."}
                    </p>
                  </div>

                  {/* Stacks & Domains */}
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                    <div className="space-y-3">
                      <h4 className="text-xs font-bold uppercase tracking-wider text-primary">Technical Stacks</h4>
                      <div className="space-y-2">
                        <div>
                          <span className="text-[10px] text-secondary-text block mb-1">Primary Stack</span>
                          <div className="flex flex-wrap gap-1.5">
                            {selectedResume.parsed_resume?.primary_stack?.map((s: string) => (
                              <span key={s} className="bg-border text-primary text-[10px] px-2 py-0.5 rounded border border-zinc-700">{s}</span>
                            )) || <span className="text-xs text-zinc-600">None</span>}
                          </div>
                        </div>
                        <div>
                          <span className="text-[10px] text-secondary-text block mb-1">Secondary Stack</span>
                          <div className="flex flex-wrap gap-1.5">
                            {selectedResume.parsed_resume?.secondary_stack?.map((s: string) => (
                              <span key={s} className="bg-border/40 text-secondary-text text-[10px] px-2 py-0.5 rounded border border-zinc-800">{s}</span>
                            )) || <span className="text-xs text-zinc-600">None</span>}
                          </div>
                        </div>
                      </div>
                    </div>

                    <div className="space-y-3">
                      <h4 className="text-xs font-bold uppercase tracking-wider text-primary">Expert Domains</h4>
                      <div className="flex flex-wrap gap-1.5">
                        {selectedResume.parsed_resume?.domains?.map((d: string) => (
                          <span key={d} className="bg-zinc-900 border border-zinc-800 text-zinc-300 text-[10px] px-2.5 py-0.5 rounded-full">{d}</span>
                        )) || <span className="text-xs text-zinc-600">None</span>}
                      </div>
                    </div>
                  </div>

                  {/* Strengths & Weaknesses */}
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-6 border-t border-border pt-6">
                    <div className="space-y-2">
                      <h4 className="text-xs font-bold uppercase tracking-wider text-primary">Strengths</h4>
                      <ul className="space-y-1.5">
                        {selectedResume.parsed_resume?.strengths?.map((s: string) => (
                          <li key={s} className="text-xs text-secondary-text flex items-center gap-2">
                            <span className="w-1 h-1 rounded-full bg-zinc-400"></span> {s}
                          </li>
                        )) || <li className="text-xs text-zinc-600">None</li>}
                      </ul>
                    </div>

                    <div className="space-y-2">
                      <h4 className="text-xs font-bold uppercase tracking-wider text-primary">Weaknesses / Gaps</h4>
                      <ul className="space-y-1.5">
                        {selectedResume.parsed_resume?.weaknesses?.map((w: string) => (
                          <li key={w} className="text-xs text-secondary-text flex items-center gap-2">
                            <span className="w-1.5 h-0.5 bg-zinc-500"></span> {w}
                          </li>
                        )) || <li className="text-xs text-zinc-600">None</li>}
                      </ul>
                    </div>
                  </div>

                  {/* Experience Timeline */}
                  <div className="space-y-4 border-t border-border pt-6">
                    <h4 className="text-xs font-bold uppercase tracking-wider text-primary flex items-center gap-2">
                      <Briefcase size={14} /> Professional Experience
                    </h4>
                    <div className="space-y-6 relative border-l border-zinc-800 pl-4 ml-1">
                      {selectedResume.parsed_resume?.experience?.map((exp: any, idx: number) => (
                        <div key={idx} className="relative space-y-1">
                          <span className="absolute -left-[21px] top-1.5 w-2 h-2 rounded-full bg-zinc-600 border border-background"></span>
                          <div className="flex items-center justify-between">
                            <h5 className="text-xs font-bold text-primary">{exp.role}</h5>
                            <span className="text-[10px] text-secondary-text font-medium">{exp.years}</span>
                          </div>
                          <span className="text-[10px] text-zinc-400 block font-semibold">{exp.company}</span>
                          <p className="text-xs text-secondary-text leading-relaxed pt-1">{exp.description}</p>
                        </div>
                      )) || <p className="text-xs text-zinc-600">No experience extracted.</p>}
                    </div>
                  </div>

                  {/* Projects */}
                  <div className="space-y-4 border-t border-border pt-6">
                    <h4 className="text-xs font-bold uppercase tracking-wider text-primary flex items-center gap-2">
                      <Terminal size={14} /> Projects
                    </h4>
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                      {selectedResume.parsed_resume?.projects?.map((proj: any, idx: number) => (
                        <div key={idx} className="border border-border p-4 rounded bg-background/30 space-y-2">
                          <h5 className="text-xs font-bold text-primary">{proj.title}</h5>
                          <p className="text-xs text-secondary-text leading-relaxed">{proj.description}</p>
                          <div className="flex flex-wrap gap-1 pt-1">
                            {proj.technologies?.map((tech: string) => (
                              <span key={tech} className="bg-border text-zinc-400 text-[9px] px-1.5 py-0.5 rounded font-mono">{tech}</span>
                            ))}
                          </div>
                        </div>
                      )) || <p className="text-xs text-zinc-600">No projects extracted.</p>}
                    </div>
                  </div>

                  {/* Education & Certifications */}
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-6 border-t border-border pt-6">
                    <div className="space-y-4">
                      <h4 className="text-xs font-bold uppercase tracking-wider text-primary flex items-center gap-2">
                        <GraduationCap size={14} /> Education
                      </h4>
                      <div className="space-y-3">
                        {selectedResume.parsed_resume?.education?.map((edu: any, idx: number) => (
                          <div key={idx} className="space-y-0.5">
                            <div className="flex items-center justify-between text-xs">
                              <span className="font-bold text-primary">{edu.degree} in {edu.field_of_study}</span>
                              <span className="text-[10px] text-secondary-text font-medium">{edu.graduation_year}</span>
                            </div>
                            <span className="text-[10px] text-secondary-text block">{edu.institution}</span>
                          </div>
                        )) || <span className="text-xs text-zinc-600">None</span>}
                      </div>
                    </div>

                    <div className="space-y-4">
                      <h4 className="text-xs font-bold uppercase tracking-wider text-primary flex items-center gap-2">
                        <ShieldCheck size={14} /> Certifications
                      </h4>
                      <div className="space-y-2">
                        {selectedResume.parsed_resume?.certifications?.map((c: string, idx: number) => (
                          <div key={idx} className="text-xs text-secondary-text flex items-center gap-2">
                            <span className="w-1.5 h-1.5 rounded-full bg-zinc-600"></span>
                            <span>{c}</span>
                          </div>
                        )) || <span className="text-xs text-zinc-600">None</span>}
                      </div>
                    </div>
                  </div>

                </div>
              )}

              {/* TAB 2: EVALUATION WORKSPACE */}
              {activeTab === "evaluation" && (
                <div className="space-y-6">
                  {loadingEval ? (
                    <div className="py-12 text-center space-y-2">
                      <Loader2 className="mx-auto text-primary animate-spin" size={24} />
                      <p className="text-xs text-secondary-text">Running evaluation pipeline...</p>
                    </div>
                  ) : evalData ? (
                    <div className="space-y-6">
                      
                      {/* Grid Score Cards */}
                      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                        {/* Completeness Card */}
                        <div className="bg-surface border border-border p-6 rounded-lg space-y-2 relative">
                          <span className="text-[10px] text-secondary-text uppercase tracking-wider font-bold">Profile Completeness</span>
                          <div className="flex items-baseline gap-1">
                            <p className="text-3xl font-extrabold text-primary">{evalData.completeness.score.toFixed(0)}%</p>
                          </div>
                          <div className="w-full bg-border h-1 rounded-full overflow-hidden mt-2">
                            <div className="bg-primary h-full" style={{ width: `${evalData.completeness.score}%` }}></div>
                          </div>
                        </div>

                        {/* Accuracy Card */}
                        <div className="bg-surface border border-border p-6 rounded-lg space-y-2">
                          <span className="text-[10px] text-secondary-text uppercase tracking-wider font-bold">Extraction Accuracy</span>
                          <div className="flex items-baseline gap-1">
                            <p className="text-3xl font-extrabold text-primary">{evalData.accuracy.score.toFixed(0)}%</p>
                          </div>
                          <div className="w-full bg-border h-1 rounded-full overflow-hidden mt-2">
                            <div className="bg-primary h-full" style={{ width: `${evalData.accuracy.score}%` }}></div>
                          </div>
                        </div>

                        {/* Vector Card */}
                        <div className="bg-surface border border-border p-6 rounded-lg space-y-2">
                          <span className="text-[10px] text-secondary-text uppercase tracking-wider font-bold">Qdrant Indexing</span>
                          <div className="flex items-baseline gap-1.5 mt-2">
                            {evalData.embedding_success.vector_indexed ? (
                              <span className="text-xs bg-emerald-950/40 border border-emerald-900 text-success px-2 py-0.5 rounded font-bold uppercase">Success</span>
                            ) : (
                              <span className="text-xs bg-red-950/40 border border-red-900 text-error px-2 py-0.5 rounded font-bold uppercase">Failed</span>
                            )}
                          </div>
                          <p className="text-[10px] text-secondary-text mt-2">Embeddings successfully generated & indexed.</p>
                        </div>
                      </div>

                      {/* Detailed Metric Checklists */}
                      <div className="grid grid-cols-1 md:grid-cols-2 gap-6 border-t border-border pt-6">
                        {/* Completeness Checks */}
                        <div className="space-y-3">
                          <h4 className="text-xs font-bold uppercase tracking-wider text-primary">Completeness Attribute Checks</h4>
                          <div className="space-y-2 bg-background/20 border border-border p-4 rounded-lg">
                            {Object.entries(evalData.completeness.details).map(([field, status]: any) => (
                              <div key={field} className="flex items-center justify-between text-xs border-b border-border/50 pb-1.5 last:border-b-0 last:pb-0">
                                <span className="text-secondary-text font-mono">{field}</span>
                                {status === "extracted" ? (
                                  <span className="text-success text-[10px] font-semibold">Extracted</span>
                                ) : (
                                  <span className="text-warning text-[10px] font-semibold">{status}</span>
                                )}
                              </div>
                            ))}
                          </div>
                        </div>

                        {/* Accuracy Checks */}
                        <div className="space-y-3">
                          <h4 className="text-xs font-bold uppercase tracking-wider text-primary">Factual Alignment Checks</h4>
                          <div className="space-y-2 bg-background/20 border border-border p-4 rounded-lg">
                            {Object.entries(evalData.accuracy.details).map(([rule, status]: any) => (
                              <div key={rule} className="flex flex-col gap-1 text-xs border-b border-border/50 pb-1.5 last:border-b-0 last:pb-0">
                                <div className="flex items-center justify-between">
                                  <span className="text-primary font-medium">{rule.replace(/_/g, " ")}</span>
                                  {status === "Passed" ? (
                                    <span className="text-success text-[10px] font-semibold">Passed</span>
                                  ) : (
                                    <span className="text-error text-[10px] font-semibold">Failed</span>
                                  )}
                                </div>
                                {status !== "Passed" && (
                                  <span className="text-[10px] text-secondary-text">{status}</span>
                                )}
                              </div>
                            ))}
                          </div>
                        </div>
                      </div>

                      {/* Recalculate button */}
                      <div className="flex justify-end border-t border-border pt-4">
                        <button
                          onClick={() => refetchEval()}
                          className="bg-primary hover:bg-zinc-200 text-background px-4 py-2 rounded text-xs font-bold transition-colors"
                        >
                          Run Evaluation Again
                        </button>
                      </div>

                    </div>
                  ) : (
                    <div className="py-12 text-center text-xs text-secondary-text">
                      Failed to load evaluation metrics.
                    </div>
                  )}
                </div>
              )}

            </div>

          </div>
        ) : (
          <div className="bg-surface border border-border rounded-lg p-16 text-center select-none flex flex-col items-center justify-center min-h-[400px]">
            <FileText className="text-zinc-700 mb-4 animate-pulse" size={48} />
            <h3 className="font-semibold text-base text-primary">Select a candidate resume</h3>
            <p className="text-xs text-secondary-text mt-1 max-w-sm leading-relaxed">
              Upload a resume using the uploader on the left or select an already uploaded resume to parse it.
            </p>
          </div>
        )}
      </div>

    </div>
  );
}
