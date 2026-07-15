import React, { useState, useEffect } from "react";
import { Navbar } from "./components/Navbar";
import { Dashboard } from "./pages/Dashboard";
import { UploadPaper } from "./pages/Upload";
import { PaperDetails } from "./pages/PaperDetails";
import { paperService, type Paper } from "./services/api";
import { FileText, Loader2 } from "lucide-react";

export const App: React.FC = () => {
  const [currentTab, setCurrentTab] = useState<string>("dashboard");
  const [papers, setPapers] = useState<Paper[]>([]);
  const [selectedPaperId, setSelectedPaperId] = useState<number | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Fetch papers list on load
  const fetchPapers = async () => {
    setIsLoading(true);
    setError(null);
    try {
      const list = await paperService.listPapers();
      setPapers(list);
    } catch (err: any) {
      console.error(err);
      setError("Unable to connect to backend server. Make sure the FastAPI app is running on http://localhost:8000.");
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchPapers();
  }, []);

  // Handler: Selecting a paper to view details
  const handleSelectPaper = (id: number) => {
    setSelectedPaperId(id);
    setCurrentTab("paper-details");
  };

  // Handler: Deleting a paper
  const handleDeletePaper = async (id: number) => {
    if (!window.confirm("Are you sure you want to delete this paper? All summaries, custom Q&A history, and files will be permanently removed.")) {
      return;
    }
    try {
      await paperService.deletePaper(id);
      // Remove from state
      setPapers((prev) => prev.filter((p) => p.id !== id));
      if (selectedPaperId === id) {
        setSelectedPaperId(null);
        setCurrentTab("dashboard");
      }
    } catch (err) {
      console.error(err);
      alert("Failed to delete paper.");
    }
  };

  // Handler: Post upload success
  const handleUploadSuccess = (newPaper: Paper) => {
    setPapers((prev) => [newPaper, ...prev]);
    setSelectedPaperId(newPaper.id);
    setCurrentTab("paper-details");
  };

  return (
    <div className="flex min-h-screen flex-col bg-slate-50 text-slate-900 font-sans">
      <Navbar
        currentTab={currentTab}
        setCurrentTab={(tab) => {
          setCurrentTab(tab);
          if (tab === "dashboard") {
            fetchPapers();
          }
        }}
        onHomeClick={() => {
          setCurrentTab("dashboard");
          setSelectedPaperId(null);
          fetchPapers();
        }}
      />

      <main className="mx-auto w-full max-w-7xl flex-1 px-4 py-8 sm:px-6 lg:px-8">
        {error && (
          <div className="mb-6 rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-700 shadow-sm flex items-start gap-3">
            <svg
              className="h-5 w-5 text-red-500 shrink-0 mt-0.5"
              fill="none"
              viewBox="0 0 24 24"
              stroke="currentColor"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z"
              />
            </svg>
            <div className="space-y-1">
              <span className="font-semibold block">Server Connection Error</span>
              <p className="text-xs text-red-600">{error}</p>
              <button
                onClick={fetchPapers}
                className="mt-2 text-xs font-semibold underline text-red-700 hover:text-red-900"
              >
                Retry Connection
              </button>
            </div>
          </div>
        )}

        {isLoading && currentTab === "dashboard" ? (
          <div className="flex flex-col items-center justify-center py-20 text-slate-500">
            <Loader2 className="h-8 w-8 animate-spin text-slate-400" />
            <p className="mt-4 text-xs font-medium">Fetching research catalog...</p>
          </div>
        ) : (
          <>
            {currentTab === "dashboard" && (
              <Dashboard
                papers={papers}
                onSelectPaper={handleSelectPaper}
                onDeletePaper={handleDeletePaper}
                onNavigateToUpload={() => setCurrentTab("upload")}
              />
            )}

            {currentTab === "upload" && (
              <UploadPaper onUploadSuccess={handleUploadSuccess} />
            )}

            {currentTab === "paper-details" && selectedPaperId !== null && (
              <PaperDetails
                paperId={selectedPaperId}
                onBack={() => {
                  setCurrentTab("dashboard");
                  setSelectedPaperId(null);
                  fetchPapers();
                }}
              />
            )}
          </>
        )}
      </main>

      {/* Academic Project Footer */}
      <footer className="w-full border-t border-slate-200 bg-white py-6">
        <div className="mx-auto max-w-7xl px-4 text-center sm:px-6 lg:px-8 space-y-2">
          <p className="text-xs font-semibold text-slate-800">
            AI-Based Research Paper Summarization and Question Answering System
          </p>
          <p className="text-[10px] text-slate-400 uppercase tracking-wider font-semibold">
            Final Year Engineering Project • Technical Stack: FastAPI, React, SQLite, Gemini 2.5 Flash
          </p>
        </div>
      </footer>
    </div>
  );
};

export default App;
