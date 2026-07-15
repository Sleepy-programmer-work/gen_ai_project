import React, { useState, useEffect } from "react";
import { paperService, type Paper, type Summary, type Contribution, type QuestionsResponse, type QAResponse } from "../services/api";
import { LoadingSpinner } from "../components/LoadingSpinner";
import {
  FileText,
  Clock,
  Sparkles,
  Award,
  HelpCircle,
  MessageSquare,
  Send,
  ArrowLeft,
  ChevronRight,
  TrendingUp
} from "lucide-react";

interface PaperDetailsProps {
  paperId: number;
  onBack: () => void;
}

type TabType = "summary" | "contributions" | "questions" | "qa";

export const PaperDetails: React.FC<PaperDetailsProps> = ({ paperId, onBack }) => {
  const [paper, setPaper] = useState<Paper | null>(null);
  const [activeTab, setActiveTab] = useState<TabType>("summary");
  const [isLoadingPaper, setIsLoadingPaper] = useState(true);
  const [paperError, setPaperError] = useState<string | null>(null);

  // Summary state
  const [selectedStrategy, setSelectedStrategy] = useState<string>("zero_shot");
  const [generatedSummaries, setGeneratedSummaries] = useState<Record<string, Summary>>({});
  const [isGeneratingSummary, setIsGeneratingSummary] = useState(false);
  const [summaryError, setSummaryError] = useState<string | null>(null);
  const [compareMode, setCompareMode] = useState(false);

  // Contributions state
  const [contributions, setContributions] = useState<Contribution | null>(null);
  const [isExtractingContributions, setIsExtractingContributions] = useState(false);
  const [contributionsError, setContributionsError] = useState<string | null>(null);

  // Questions state
  const [questions, setQuestions] = useState<QuestionsResponse | null>(null);
  const [isGeneratingQuestions, setIsGeneratingQuestions] = useState(false);
  const [questionsError, setQuestionsError] = useState<string | null>(null);
  const [activeQuestionLevel, setActiveQuestionLevel] = useState<"beginner" | "intermediate" | "advanced">("beginner");

  // Q&A state
  const [customQuestion, setCustomQuestion] = useState("");
  const [chatHistory, setChatHistory] = useState<Array<{ question: string; answer: string; pages: number[]; sections: string[] }>>([]);
  const [isAsking, setIsAsking] = useState(false);
  const [qaError, setQaError] = useState<string | null>(null);

  // Fetch paper metadata initially
  useEffect(() => {
    const fetchPaperData = async () => {
      setIsLoadingPaper(true);
      setPaperError(null);
      try {
        const data = await paperService.getPaper(paperId);
        setPaper(data);
      } catch (err: any) {
        setPaperError("Failed to fetch paper details.");
        console.error(err);
      } finally {
        setIsLoadingPaper(false);
      }
    };
    fetchPaperData();
  }, [paperId]);

  // Handler: Summarization
  const handleGenerateSummary = async (strategy: string) => {
    setIsGeneratingSummary(true);
    setSummaryError(null);
    try {
      const summary = await paperService.generateSummary(paperId, strategy);
      setGeneratedSummaries((prev) => ({
        ...prev,
        [strategy]: summary,
      }));
    } catch (err: any) {
      setSummaryError(err.response?.data?.detail || "Failed to generate summary.");
      console.error(err);
    } finally {
      setIsGeneratingSummary(false);
    }
  };

  // Handler: Extract Contributions
  const handleExtractContributions = async () => {
    setIsExtractingContributions(true);
    setContributionsError(null);
    try {
      const data = await paperService.extractContributions(paperId);
      setContributions(data);
    } catch (err: any) {
      setContributionsError(err.response?.data?.detail || "Failed to extract contributions.");
      console.error(err);
    } finally {
      setIsExtractingContributions(false);
    }
  };

  // Handler: Generate Questions
  const handleGenerateQuestions = async () => {
    setIsGeneratingQuestions(true);
    setQuestionsError(null);
    try {
      const data = await paperService.generateQuestions(paperId);
      setQuestions(data);
    } catch (err: any) {
      setQuestionsError(err.response?.data?.detail || "Failed to generate sample questions.");
      console.error(err);
    } finally {
      setIsGeneratingQuestions(false);
    }
  };

  // Handler: Custom Question Answering
  const handleAskQuestion = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!customQuestion.trim() || isAsking) return;

    const userQ = customQuestion.trim();
    setCustomQuestion("");
    setIsAsking(true);
    setQaError(null);

    try {
      const response = await paperService.askQuestion(paperId, userQ);
      setChatHistory((prev) => [
        ...prev,
        {
          question: userQ,
          answer: response.answer,
          pages: response.pages,
          sections: response.relevant_sections,
        },
      ]);
    } catch (err: any) {
      setQaError(err.response?.data?.detail || "Failed to retrieve an answer.");
      console.error(err);
    } finally {
      setIsAsking(false);
    }
  };

  // Render Loading Paper State
  if (isLoadingPaper) {
    return <LoadingSpinner message="Loading paper workspace..." submessage="Parsing document segments" />;
  }

  if (paperError || !paper) {
    return (
      <div className="text-center py-12">
        <p className="text-red-600 font-semibold">{paperError || "Paper not found."}</p>
        <button onClick={onBack} className="mt-4 text-sky-600 font-medium hover:underline inline-flex items-center gap-1">
          <ArrowLeft className="h-4 w-4" /> Go back
        </button>
      </div>
    );
  }

  const sectionKeys = Object.keys(paper.sections).filter((k) => k !== "full_content" && paper.sections[k]);

  return (
    <div className="space-y-6">
      {/* Top action header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <button
          onClick={onBack}
          className="inline-flex items-center gap-1.5 text-sm font-medium text-slate-500 hover:text-slate-800 transition"
        >
          <ArrowLeft className="h-4 w-4" />
          Back to Dashboard
        </button>
        <div className="flex items-center gap-2 text-xs text-slate-500">
          <span className="font-semibold text-slate-700">Filename:</span> {paper.filename}
        </div>
      </div>

      {/* Paper title banner */}
      <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
        <div className="flex gap-4 items-start">
          <div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-xl bg-gradient-to-tr from-sky-500 to-indigo-600 text-white shadow-md shadow-sky-500/10">
            <FileText className="h-6 w-6" />
          </div>
          <div className="space-y-1">
            <h2 className="text-xl font-bold text-slate-900 leading-tight">{paper.title || paper.filename}</h2>
            <p className="text-xs text-slate-400">PDF Document • {sectionKeys.length} segments analyzed</p>
          </div>
        </div>
      </div>

      {/* Workspace Split Layout */}
      <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
        
        {/* Sidebar: Paper Section Navigation */}
        <div className="lg:col-span-1 space-y-4">
          <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
            <h3 className="text-xs font-bold text-slate-400 uppercase tracking-wider mb-3">Detected Sections</h3>
            {sectionKeys.length === 0 ? (
              <p className="text-xs text-slate-500 italic">No sections segmented.</p>
            ) : (
              <div className="space-y-1.5 max-h-[300px] overflow-y-auto pr-1">
                {sectionKeys.map((sectionName) => (
                  <div
                    key={sectionName}
                    className="flex items-center justify-between text-xs text-slate-600 bg-slate-50 rounded-lg p-2 hover:bg-slate-100 transition border border-slate-100"
                  >
                    <span className="capitalize font-medium">{sectionName.replace("_", " ")}</span>
                    <span className="text-[10px] text-slate-400 font-semibold">
                      {Math.ceil(paper.sections[sectionName].length / 1000)}k chars
                    </span>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>

        {/* Main Panel */}
        <div className="lg:col-span-3 space-y-6">
          {/* Tabs bar */}
          <div className="flex border-b border-slate-200 overflow-x-auto whitespace-nowrap scrollbar-none bg-white p-1 rounded-xl border">
            <button
              onClick={() => setActiveTab("summary")}
              className={`flex items-center gap-2 rounded-lg px-4 py-2.5 text-sm font-medium transition ${
                activeTab === "summary"
                  ? "bg-slate-900 text-white shadow-sm"
                  : "text-slate-600 hover:text-slate-900 hover:bg-slate-50"
              }`}
            >
              <Sparkles className="h-4 w-4" />
              Summary & Strategies
            </button>
            <button
              onClick={() => setActiveTab("contributions")}
              className={`flex items-center gap-2 rounded-lg px-4 py-2.5 text-sm font-medium transition ${
                activeTab === "contributions"
                  ? "bg-slate-900 text-white shadow-sm"
                  : "text-slate-600 hover:text-slate-900 hover:bg-slate-50"
              }`}
            >
              <Award className="h-4 w-4" />
              Contributions
            </button>
            <button
              onClick={() => setActiveTab("questions")}
              className={`flex items-center gap-2 rounded-lg px-4 py-2.5 text-sm font-medium transition ${
                activeTab === "questions"
                  ? "bg-slate-900 text-white shadow-sm"
                  : "text-slate-600 hover:text-slate-900 hover:bg-slate-50"
              }`}
            >
              <HelpCircle className="h-4 w-4" />
              Sample Q&A
            </button>
            <button
              onClick={() => setActiveTab("qa")}
              className={`flex items-center gap-2 rounded-lg px-4 py-2.5 text-sm font-medium transition ${
                activeTab === "qa"
                  ? "bg-slate-900 text-white shadow-sm"
                  : "text-slate-600 hover:text-slate-900 hover:bg-slate-50"
              }`}
            >
              <MessageSquare className="h-4 w-4" />
              Ask AI (Cited RAG)
            </button>
          </div>

          {/* Active Tab Panel */}
          <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm min-h-[400px]">
            
            {/* TAB: Summarization & Prompt Engineering Comparison */}
            {activeTab === "summary" && (
              <div className="space-y-6">
                <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-slate-100 pb-4">
                  <div className="space-y-1">
                    <h3 className="font-bold text-slate-900 text-base">Summarization Strategies</h3>
                    <p className="text-xs text-slate-500">Compare prompt engineering structures and latency measurements.</p>
                  </div>
                  
                  <div className="flex flex-wrap items-center gap-2">
                    <select
                      value={selectedStrategy}
                      onChange={(e) => {
                        setSelectedStrategy(e.target.value);
                        setCompareMode(false);
                      }}
                      className="rounded-lg border border-slate-200 bg-white px-3 py-1.5 text-xs font-semibold text-slate-700 shadow-sm focus:border-sky-500 focus:outline-none"
                    >
                      <option value="zero_shot">Zero Shot</option>
                      <option value="few_shot">Few Shot</option>
                      <option value="role_prompting">Role Prompting</option>
                      <option value="chain_of_thought">Chain of Thought</option>
                    </select>

                    <button
                      onClick={() => handleGenerateSummary(selectedStrategy)}
                      disabled={isGeneratingSummary}
                      className="inline-flex items-center gap-1.5 rounded-lg bg-sky-600 px-4 py-2 text-xs font-semibold text-white shadow-sm hover:bg-sky-500 disabled:bg-slate-300 disabled:cursor-not-allowed transition"
                    >
                      {isGeneratingSummary ? "Generating..." : "Generate Summary"}
                    </button>
                    
                    {Object.keys(generatedSummaries).length > 1 && (
                      <button
                        onClick={() => setCompareMode(!compareMode)}
                        className={`inline-flex items-center gap-1 text-xs font-semibold rounded-lg px-3 py-2 border transition ${
                          compareMode
                            ? "bg-indigo-50 border-indigo-200 text-indigo-700"
                            : "bg-white border-slate-200 text-slate-600 hover:bg-slate-50"
                        }`}
                      >
                        <TrendingUp className="h-3 w-3" />
                        {compareMode ? "Single View" : "Compare Strategies"}
                      </button>
                    )}
                  </div>
                </div>

                {summaryError && (
                  <p className="text-xs text-red-600 border border-red-100 bg-red-50 p-3 rounded-lg">{summaryError}</p>
                )}

                {/* Compare Mode */}
                {compareMode ? (
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-6 items-start">
                    {Object.entries(generatedSummaries).map(([strategy, summary]) => (
                      <div key={strategy} className="border border-slate-200 rounded-xl p-4 space-y-4 bg-slate-50/50">
                        <div className="flex items-center justify-between border-b pb-2">
                          <h4 className="font-bold text-slate-800 text-sm capitalize">{strategy.replace("_", " ")}</h4>
                          <span className="flex items-center gap-1 text-[10px] text-indigo-600 font-semibold bg-indigo-50 border border-indigo-100 rounded px-1.5 py-0.5">
                            <Clock className="h-3 w-3" />
                            {summary.response_time.toFixed(2)}s
                          </span>
                        </div>
                        <div className="space-y-3 text-xs">
                          <div>
                            <h5 className="font-bold text-slate-700">Short Summary</h5>
                            <p className="text-slate-600 mt-0.5 leading-relaxed">{summary.short_summary}</p>
                          </div>
                          <div>
                            <h5 className="font-bold text-slate-700">Detailed Summary</h5>
                            <p className="text-slate-600 mt-0.5 leading-relaxed line-clamp-6">{summary.detailed_summary}</p>
                          </div>
                          <div>
                            <h5 className="font-bold text-slate-700">Key Takeaways</h5>
                            <div className="text-slate-600 mt-1 space-y-1">
                              {summary.bullet_summary.split("\n").slice(0, 3).map((pt, i) => (
                                <p key={i}>{pt}</p>
                              ))}
                            </div>
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>
                ) : (
                  /* Single Summary View */
                  <div>
                    {isGeneratingSummary ? (
                      <LoadingSpinner message="Gemini model executing summarization strategy..." submessage="Compiling prompt engineering context" />
                    ) : generatedSummaries[selectedStrategy] ? (
                      <div className="space-y-6">
                        {/* Summary Header Metrics */}
                        <div className="flex items-center gap-4 bg-slate-50 border border-slate-100 rounded-xl p-3 text-xs">
                          <span className="flex items-center gap-1 text-slate-600 font-medium">
                            <Sparkles className="h-4 w-4 text-amber-500" />
                            Active Strategy: <strong className="capitalize">{selectedStrategy.replace("_", " ")}</strong>
                          </span>
                          <span className="text-slate-300">|</span>
                          <span className="flex items-center gap-1 text-slate-600 font-medium">
                            <Clock className="h-4 w-4 text-sky-500" />
                            Response Time: <strong>{generatedSummaries[selectedStrategy].response_time.toFixed(2)} seconds</strong>
                          </span>
                        </div>

                        {/* Short Summary */}
                        <div className="space-y-1.5 border-l-2 border-sky-500 pl-4">
                          <h4 className="text-xs font-bold text-slate-400 uppercase tracking-wider">Short Summary</h4>
                          <p className="text-sm font-semibold text-slate-800 leading-relaxed">
                            {generatedSummaries[selectedStrategy].short_summary}
                          </p>
                        </div>

                        {/* Detailed Summary */}
                        <div className="space-y-2">
                          <h4 className="text-xs font-bold text-slate-400 uppercase tracking-wider">Detailed Summary</h4>
                          <div className="text-sm text-slate-600 leading-relaxed space-y-3">
                            {generatedSummaries[selectedStrategy].detailed_summary.split("\n\n").map((para, i) => (
                              <p key={i}>{para}</p>
                            ))}
                          </div>
                        </div>

                        {/* Bullet Summary */}
                        <div className="space-y-2 border-t pt-4">
                          <h4 className="text-xs font-bold text-slate-400 uppercase tracking-wider">Key Takeaways</h4>
                          <ul className="text-sm text-slate-600 space-y-2 pl-5 list-disc marker:text-sky-500">
                            {generatedSummaries[selectedStrategy].bullet_summary
                              .split("\n")
                              .filter((pt) => pt.trim())
                              .map((pt, i) => (
                                <li key={i}>{pt.replace(/^-\s*/, "").replace(/^\*\s*/, "")}</li>
                              ))}
                          </ul>
                        </div>
                      </div>
                    ) : (
                      <div className="flex flex-col items-center justify-center py-16 text-center">
                        <div className="flex h-12 w-12 items-center justify-center rounded-full bg-slate-100 text-slate-400">
                          <Sparkles className="h-6 w-6" />
                        </div>
                        <h4 className="mt-4 text-sm font-semibold text-slate-800">No Summary Generated</h4>
                        <p className="mt-1 text-xs text-slate-500 max-w-xs">
                          Choose a prompt engineering strategy and run the summarizer to evaluate output differences.
                        </p>
                      </div>
                    )}
                  </div>
                )}
              </div>
            )}

            {/* TAB: Key Contributions */}
            {activeTab === "contributions" && (
              <div className="space-y-6">
                <div className="flex items-center justify-between border-b border-slate-100 pb-4">
                  <div className="space-y-1">
                    <h3 className="font-bold text-slate-900 text-base">Key Contributions</h3>
                    <p className="text-xs text-slate-500">Scientific findings and project constraints parsed from the paper.</p>
                  </div>
                  {!contributions && !isExtractingContributions && (
                    <button
                      onClick={handleExtractContributions}
                      className="rounded-lg bg-sky-600 px-4 py-2 text-xs font-semibold text-white shadow-sm hover:bg-sky-500 transition"
                    >
                      Extract Contributions
                    </button>
                  )}
                </div>

                {contributionsError && (
                  <p className="text-xs text-red-600 border border-red-100 bg-red-50 p-3 rounded-lg">{contributionsError}</p>
                )}

                {isExtractingContributions ? (
                  <LoadingSpinner message="Querying Gemini for structured key contributions..." submessage="Parsing scientific parameters" />
                ) : contributions ? (
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                    {/* Problem Statement */}
                    <div className="rounded-xl border border-slate-200 p-4 space-y-1 bg-slate-50/50">
                      <h4 className="text-xs font-bold text-slate-400 uppercase tracking-wider">Problem Statement</h4>
                      <p className="text-xs text-slate-700 leading-relaxed">{contributions.problem_statement}</p>
                    </div>

                    {/* Methodology */}
                    <div className="rounded-xl border border-slate-200 p-4 space-y-1 bg-slate-50/50">
                      <h4 className="text-xs font-bold text-slate-400 uppercase tracking-wider">Methodology</h4>
                      <p className="text-xs text-slate-700 leading-relaxed">{contributions.methodology}</p>
                    </div>

                    {/* Main Contributions */}
                    <div className="rounded-xl border border-slate-200 p-4 space-y-1 bg-slate-50/50">
                      <h4 className="text-xs font-bold text-slate-400 uppercase tracking-wider">Main Contributions</h4>
                      <ul className="text-xs text-slate-700 space-y-1.5 list-disc pl-4 marker:text-sky-500">
                        {contributions.contributions.map((con, i) => (
                          <li key={i}>{con}</li>
                        ))}
                      </ul>
                    </div>

                    {/* Dataset Used */}
                    <div className="rounded-xl border border-slate-200 p-4 space-y-1 bg-slate-50/50">
                      <h4 className="text-xs font-bold text-slate-400 uppercase tracking-wider">Dataset Used</h4>
                      <p className="text-xs text-slate-700 leading-relaxed">{contributions.dataset}</p>
                    </div>

                    {/* Limitations */}
                    <div className="rounded-xl border border-slate-200 p-4 space-y-1 bg-slate-50/50">
                      <h4 className="text-xs font-bold text-slate-400 uppercase tracking-wider">Limitations</h4>
                      <ul className="text-xs text-slate-700 space-y-1.5 list-disc pl-4 marker:text-sky-500">
                        {contributions.limitations.map((lim, i) => (
                          <li key={i}>{lim}</li>
                        ))}
                      </ul>
                    </div>

                    {/* Future Work */}
                    <div className="rounded-xl border border-slate-200 p-4 space-y-1 bg-slate-50/50">
                      <h4 className="text-xs font-bold text-slate-400 uppercase tracking-wider">Future Work</h4>
                      <p className="text-xs text-slate-700 leading-relaxed">{contributions.future_work}</p>
                    </div>
                  </div>
                ) : (
                  <div className="flex flex-col items-center justify-center py-16 text-center">
                    <div className="flex h-12 w-12 items-center justify-center rounded-full bg-slate-100 text-slate-400">
                      <Award className="h-6 w-6" />
                    </div>
                    <h4 className="mt-4 text-sm font-semibold text-slate-800">No Key Contributions Extracted</h4>
                    <p className="mt-1 text-xs text-slate-500 max-w-xs">
                      Run the extraction pipeline to summarize datasets, algorithms, and limitations.
                    </p>
                  </div>
                )}
              </div>
            )}

            {/* TAB: Generated Questions */}
            {activeTab === "questions" && (
              <div className="space-y-6">
                <div className="flex items-center justify-between border-b border-slate-100 pb-4">
                  <div className="space-y-1">
                    <h3 className="font-bold text-slate-900 text-base">Sample Questions & Answers</h3>
                    <p className="text-xs text-slate-500">Examine levels of question difficulties prepared automatically from the text.</p>
                  </div>
                  {!questions && !isGeneratingQuestions && (
                    <button
                      onClick={handleGenerateQuestions}
                      className="rounded-lg bg-sky-600 px-4 py-2 text-xs font-semibold text-white shadow-sm hover:bg-sky-500 transition"
                    >
                      Generate Questions
                    </button>
                  )}
                </div>

                {questionsError && (
                  <p className="text-xs text-red-600 border border-red-100 bg-red-50 p-3 rounded-lg">{questionsError}</p>
                )}

                {isGeneratingQuestions ? (
                  <LoadingSpinner message="Generating leveled academic questions..." submessage="Preparing difficulty tiers" />
                ) : questions ? (
                  <div className="space-y-4">
                    {/* Level Selector buttons */}
                    <div className="flex gap-2 bg-slate-50 p-1 border rounded-lg max-w-xs">
                      {(["beginner", "intermediate", "advanced"] as const).map((level) => (
                        <button
                          key={level}
                          onClick={() => setActiveQuestionLevel(level)}
                          className={`flex-1 rounded px-3 py-1.5 text-xs font-semibold capitalize transition ${
                            activeQuestionLevel === level
                              ? "bg-white text-slate-800 shadow"
                              : "text-slate-500 hover:text-slate-700"
                          }`}
                        >
                          {level}
                        </button>
                      ))}
                    </div>

                    {/* Question items */}
                    <div className="space-y-4 divide-y divide-slate-100">
                      {questions[activeQuestionLevel].map((qa, index) => (
                        <div key={index} className="pt-4 first:pt-0 space-y-2">
                          <div className="flex gap-3">
                            <span className="flex h-5 w-5 shrink-0 items-center justify-center rounded-full bg-sky-100 text-[10px] font-bold text-sky-700">
                              Q{index + 1}
                            </span>
                            <h4 className="font-semibold text-slate-900 text-sm leading-snug">{qa.question}</h4>
                          </div>
                          <div className="flex gap-3 pl-8">
                            <p className="text-xs text-slate-600 leading-relaxed bg-slate-50 rounded-xl p-3 border border-slate-100 w-full">
                              <strong className="text-slate-800 block mb-1">Answer:</strong>
                              {qa.answer}
                            </p>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                ) : (
                  <div className="flex flex-col items-center justify-center py-16 text-center">
                    <div className="flex h-12 w-12 items-center justify-center rounded-full bg-slate-100 text-slate-400">
                      <HelpCircle className="h-6 w-6" />
                    </div>
                    <h4 className="mt-4 text-sm font-semibold text-slate-800">No Sample Questions Generated</h4>
                    <p className="mt-1 text-xs text-slate-500 max-w-xs">
                      Run the generator to create beginner, intermediate, and advanced comprehension questions.
                    </p>
                  </div>
                )}
              </div>
            )}

            {/* TAB: Custom Q&A */}
            {activeTab === "qa" && (
              <div className="space-y-6">
                <div className="border-b border-slate-100 pb-4">
                  <h3 className="font-bold text-slate-900 text-base">Ask Custom Questions</h3>
                  <p className="text-xs text-slate-500">Ask any detailed question. The backend performs keyword RAG and cites references.</p>
                </div>

                {/* Chat Panel */}
                <div className="space-y-4 max-h-[350px] overflow-y-auto pr-1">
                  {chatHistory.length === 0 ? (
                    <div className="flex flex-col items-center justify-center py-12 text-center text-slate-400">
                      <MessageSquare className="h-8 w-8" />
                      <p className="mt-2 text-xs font-semibold">No questions asked yet.</p>
                      <p className="text-[10px] text-slate-500">Type a question below to start.</p>
                    </div>
                  ) : (
                    chatHistory.map((chat, idx) => (
                      <div key={idx} className="space-y-3">
                        {/* Question */}
                        <div className="flex justify-end">
                          <div className="rounded-2xl rounded-tr-none bg-slate-850 bg-slate-900 text-white px-4 py-2 text-xs max-w-[80%] leading-relaxed shadow-sm">
                            {chat.question}
                          </div>
                        </div>
                        {/* Answer */}
                        <div className="flex justify-start">
                          <div className="rounded-2xl rounded-tl-none bg-slate-50 border border-slate-100 px-4 py-3 text-xs max-w-[90%] leading-relaxed space-y-2 shadow-inner text-slate-700">
                            <p>{chat.answer}</p>
                            
                            {/* Citations */}
                            <div className="flex flex-wrap items-center gap-1.5 pt-1.5 border-t border-slate-200/50 text-[10px]">
                              <span className="font-semibold text-slate-500">Citations:</span>
                              {chat.sections.map((sec, i) => (
                                <span key={i} className="bg-slate-200 text-slate-700 px-1.5 py-0.5 rounded font-medium">
                                  {sec}
                                </span>
                              ))}
                              {chat.pages.map((p, i) => (
                                <span key={i} className="bg-sky-50 border border-sky-100 text-sky-700 px-1.5 py-0.5 rounded font-bold">
                                  Page {p}
                                </span>
                              ))}
                            </div>
                          </div>
                        </div>
                      </div>
                    ))
                  )}
                  {isAsking && (
                    <div className="flex justify-start items-center gap-2 text-xs text-slate-500 italic pl-2">
                      <div className="flex space-x-1">
                        <div className="h-1.5 w-1.5 bg-slate-400 rounded-full animate-bounce"></div>
                        <div className="h-1.5 w-1.5 bg-slate-400 rounded-full animate-bounce [animation-delay:0.2s]"></div>
                        <div className="h-1.5 w-1.5 bg-slate-400 rounded-full animate-bounce [animation-delay:0.4s]"></div>
                      </div>
                      AI is retrieving context and generating answer...
                    </div>
                  )}
                </div>

                {qaError && (
                  <p className="text-xs text-red-600 border border-red-100 bg-red-50 p-3 rounded-lg">{qaError}</p>
                )}

                {/* Input box */}
                <form onSubmit={handleAskQuestion} className="flex gap-2 pt-4 border-t border-slate-100">
                  <input
                    type="text"
                    value={customQuestion}
                    onChange={(e) => setCustomQuestion(e.target.value)}
                    placeholder="e.g. What is the batch size? How does the proposed method compare with VGG?"
                    disabled={isAsking}
                    className="flex-1 rounded-xl border border-slate-200 px-4 py-3 text-xs bg-white focus:border-sky-500 focus:outline-none placeholder-slate-400 shadow-sm"
                  />
                  <button
                    type="submit"
                    disabled={isAsking || !customQuestion.trim()}
                    className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-sky-600 text-white shadow-md shadow-sky-600/10 hover:bg-sky-500 disabled:bg-slate-200 disabled:text-slate-400 disabled:cursor-not-allowed transition"
                  >
                    <Send className="h-4 w-4" />
                  </button>
                </form>
              </div>
            )}
            
          </div>
        </div>

      </div>
    </div>
  );
};
