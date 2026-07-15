import React from "react";
import type { Paper } from "../services/api";
import { FileText, Calendar, Trash2, ArrowRight, BookOpen, Layers } from "lucide-react";

interface DashboardProps {
  papers: Paper[];
  onSelectPaper: (id: number) => void;
  onDeletePaper: (id: number) => void;
  onNavigateToUpload: () => void;
}

export const Dashboard: React.FC<DashboardProps> = ({
  papers,
  onSelectPaper,
  onDeletePaper,
  onNavigateToUpload,
}) => {
  const totalPapers = papers.length;
  
  // Format dates
  const formatDate = (dateStr: string) => {
    try {
      const date = new Date(dateStr);
      return date.toLocaleDateString("en-US", {
        year: "numeric",
        month: "short",
        day: "numeric",
      });
    } catch {
      return dateStr;
    }
  };

  return (
    <div className="space-y-8">
      {/* Hero Welcome Section */}
      <div className="rounded-2xl bg-gradient-to-r from-slate-900 via-slate-800 to-slate-950 p-6 md:p-8 text-white shadow-xl shadow-slate-950/20">
        <div className="max-w-2xl space-y-2">
          <h2 className="text-2xl md:text-3xl font-bold tracking-tight">Research Paper AI Workspace</h2>
          <p className="text-slate-300 text-sm md:text-base">
            Upload scientific literature to extract clean structures, generate custom summaries, extract scientific contributions, and perform cited Q&A using Gemini's language models.
          </p>
        </div>
      </div>

      {/* Metrics Row */}
      <div className="grid grid-cols-1 gap-5 sm:grid-cols-3">
        <div className="relative overflow-hidden rounded-xl border border-slate-200 bg-white p-5 shadow-sm transition-all duration-200 hover:shadow-md">
          <div className="flex items-center gap-4">
            <div className="flex h-12 w-12 items-center justify-center rounded-lg bg-sky-50 text-sky-600">
              <BookOpen className="h-6 w-6" />
            </div>
            <div>
              <p className="text-xs font-medium text-slate-500 uppercase tracking-wider">Papers Uploaded</p>
              <h3 className="text-2xl font-bold text-slate-900">{totalPapers}</h3>
            </div>
          </div>
          <div className="absolute bottom-0 right-0 h-16 w-16 translate-x-4 translate-y-4 rounded-full bg-sky-500/5"></div>
        </div>

        <div className="relative overflow-hidden rounded-xl border border-slate-200 bg-white p-5 shadow-sm transition-all duration-200 hover:shadow-md">
          <div className="flex items-center gap-4">
            <div className="flex h-12 w-12 items-center justify-center rounded-lg bg-indigo-50 text-indigo-600">
              <Layers className="h-6 w-6" />
            </div>
            <div>
              <p className="text-xs font-medium text-slate-500 uppercase tracking-wider">Detected Sections</p>
              <h3 className="text-2xl font-bold text-slate-900">
                {papers.reduce((acc, curr) => acc + Object.keys(curr.sections).filter(k => k !== "full_content").length, 0)}
              </h3>
            </div>
          </div>
          <div className="absolute bottom-0 right-0 h-16 w-16 translate-x-4 translate-y-4 rounded-full bg-indigo-500/5"></div>
        </div>

        <div className="relative overflow-hidden rounded-xl border border-slate-200 bg-white p-5 shadow-sm transition-all duration-200 hover:shadow-md">
          <div className="flex items-center gap-4">
            <div className="flex h-12 w-12 items-center justify-center rounded-lg bg-emerald-50 text-emerald-600">
              <FileText className="h-6 w-6" />
            </div>
            <div>
              <p className="text-xs font-medium text-slate-500 uppercase tracking-wider">Format Supported</p>
              <h3 className="text-2xl font-bold text-slate-900">PDF Documents</h3>
            </div>
          </div>
          <div className="absolute bottom-0 right-0 h-16 w-16 translate-x-4 translate-y-4 rounded-full bg-emerald-500/5"></div>
        </div>
      </div>

      {/* Main Papers Catalog */}
      <div className="rounded-xl border border-slate-200 bg-white shadow-sm">
        <div className="border-b border-slate-200 px-6 py-4 flex items-center justify-between">
          <h3 className="font-semibold text-slate-900 text-base">Uploaded Papers</h3>
          {totalPapers > 0 && (
            <button
              onClick={onNavigateToUpload}
              className="text-xs font-medium text-sky-600 hover:text-sky-700 transition"
            >
              Upload another file
            </button>
          )}
        </div>

        {totalPapers === 0 ? (
          <div className="flex flex-col items-center justify-center py-16 px-4 text-center">
            <div className="flex h-12 w-12 items-center justify-center rounded-full bg-slate-100 text-slate-400">
              <FileText className="h-6 w-6" />
            </div>
            <h4 className="mt-4 text-sm font-semibold text-slate-900">No papers found</h4>
            <p className="mt-1 text-xs text-slate-500 max-w-xs">
              Begin by uploading a research paper in PDF format to start analyzing.
            </p>
            <button
              onClick={onNavigateToUpload}
              className="mt-4 inline-flex items-center gap-2 rounded-lg bg-sky-600 px-4 py-2 text-xs font-semibold text-white shadow hover:bg-sky-500 transition"
            >
              Upload your first paper
              <ArrowRight className="h-3 w-3" />
            </button>
          </div>
        ) : (
          <div className="divide-y divide-slate-100">
            {papers.map((paper) => {
              const sectionCount = Object.keys(paper.sections).filter(k => k !== "full_content").length;
              return (
                <div
                  key={paper.id}
                  className="flex flex-col sm:flex-row sm:items-center justify-between p-6 gap-4 hover:bg-slate-50/50 transition-colors"
                >
                  <div className="space-y-1 max-w-xl">
                    <h4
                      onClick={() => onSelectPaper(paper.id)}
                      className="font-semibold text-slate-900 hover:text-sky-600 cursor-pointer transition line-clamp-1"
                    >
                      {paper.title || paper.filename}
                    </h4>
                    <div className="flex flex-wrap items-center gap-x-4 gap-y-1 text-xs text-slate-500">
                      <span className="flex items-center gap-1">
                        <FileText className="h-3 w-3" />
                        {paper.filename}
                      </span>
                      <span className="flex items-center gap-1">
                        <Calendar className="h-3 w-3" />
                        {formatDate(paper.upload_date)}
                      </span>
                      <span className="rounded bg-slate-100 px-1.5 py-0.5 font-medium text-slate-600 text-[10px]">
                        {sectionCount} sections detected
                      </span>
                    </div>
                  </div>

                  <div className="flex items-center gap-3">
                    <button
                      onClick={() => onSelectPaper(paper.id)}
                      className="inline-flex items-center gap-1.5 rounded-lg border border-slate-200 bg-white px-3.5 py-2 text-xs font-medium text-slate-700 shadow-sm hover:bg-slate-50 hover:text-slate-900 transition"
                    >
                      Analyze
                      <ArrowRight className="h-3 w-3" />
                    </button>
                    <button
                      onClick={() => onDeletePaper(paper.id)}
                      className="rounded-lg p-2 text-slate-400 hover:bg-red-50 hover:text-red-600 transition"
                      title="Delete Paper"
                    >
                      <Trash2 className="h-4 w-4" />
                    </button>
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </div>
    </div>
  );
};
