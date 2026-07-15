import axios from "axios";

// Default local FastAPI backend address
const API = axios.create({
  baseURL: "http://localhost:8000",
  headers: {
    "Content-Type": "application/json",
  },
});

export interface Paper {
  id: number;
  filename: string;
  title: string | null;
  upload_date: string;
  sections: Record<string, string>;
}

export interface Summary {
  id: number;
  paper_id: number;
  short_summary: string;
  detailed_summary: string;
  bullet_summary: string;
  prompt_strategy: string;
  response_time: number;
}

export interface QuestionAnswer {
  question: string;
  answer: string;
}

export interface QuestionsResponse {
  beginner: QuestionAnswer[];
  intermediate: QuestionAnswer[];
  advanced: QuestionAnswer[];
}

export interface QAResponse {
  answer: string;
  relevant_sections: string[];
  pages: number[];
}

export interface Contribution {
  problem_statement: string;
  methodology: string;
  contributions: string[];
  dataset: string;
  limitations: string[];
  future_work: string;
}

export interface PromptDetail {
  name: string;
  description: string;
  prompt_template: string;
}

export const paperService = {
  uploadPaper: async (file: File): Promise<Paper> => {
    const formData = new FormData();
    formData.append("file", file);
    const response = await API.post<Paper>("/upload", formData, {
      headers: {
        "Content-Type": "multipart/form-data",
      },
    });
    return response.data;
  },

  listPapers: async (): Promise<Paper[]> => {
    const response = await API.get<Paper[]>("/papers");
    return response.data;
  },

  getPaper: async (id: number): Promise<Paper> => {
    const response = await API.get<Paper>(`/paper/${id}`);
    return response.data;
  },

  deletePaper: async (id: number): Promise<{ detail: string }> => {
    const response = await API.delete<{ detail: string }>(`/paper/${id}`);
    return response.data;
  },

  generateSummary: async (paperId: number, strategy: string): Promise<Summary> => {
    const response = await API.post<Summary>("/summarize", {
      paper_id: paperId,
      prompt_strategy: strategy,
    });
    return response.data;
  },

  extractContributions: async (paperId: number): Promise<Contribution> => {
    const response = await API.post<Contribution>("/extract-contributions", {
      paper_id: paperId,
    });
    return response.data;
  },

  generateQuestions: async (paperId: number): Promise<QuestionsResponse> => {
    const response = await API.post<QuestionsResponse>("/generate-questions", {
      paper_id: paperId,
    });
    return response.data;
  },

  askQuestion: async (paperId: number, question: string): Promise<QAResponse> => {
    const response = await API.post<QAResponse>("/ask", {
      paper_id: paperId,
      question: question,
    });
    return response.data;
  },

  getPrompts: async (): Promise<Record<string, PromptDetail>> => {
    const response = await API.get<Record<string, PromptDetail>>("/prompts");
    return response.data;
  },
};
