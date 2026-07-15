import React, { useState, useRef } from "react";
import { Upload, File, AlertCircle, CheckCircle2 } from "lucide-react";
import { paperService, type Paper } from "../services/api";

interface UploadProps {
  onUploadSuccess: (paper: Paper) => void;
}

export const UploadPaper: React.FC<UploadProps> = ({ onUploadSuccess }) => {
  const [dragActive, setDragActive] = useState(false);
  const [file, setFile] = useState<File | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState(false);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleDrag = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === "dragenter" || e.type === "dragover") {
      setDragActive(true);
    } else if (e.type === "dragleave") {
      setDragActive(false);
    }
  };

  const validateAndSetFile = (selectedFile: File) => {
    setError(null);
    if (!selectedFile.name.toLowerCase().endsWith(".pdf")) {
      setError("Only PDF documents are supported.");
      setFile(null);
      return;
    }
    if (selectedFile.size > 15 * 1024 * 1024) {
      setError("File exceeds the 15MB maximum size limit.");
      setFile(null);
      return;
    }
    setFile(selectedFile);
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      validateAndSetFile(e.dataTransfer.files[0]);
    }
  };

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      validateAndSetFile(e.target.files[0]);
    }
  };

  const handleUploadSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!file) return;

    setIsLoading(true);
    setError(null);
    try {
      const result = await paperService.uploadPaper(file);
      setSuccess(true);
      setTimeout(() => {
        onUploadSuccess(result);
      }, 1000);
    } catch (err: any) {
      console.error(err);
      setError(
        err.response?.data?.detail || "An error occurred during upload. Please verify backend is running."
      );
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="max-w-xl mx-auto space-y-6 py-6">
      <div className="text-center space-y-2">
        <h2 className="text-2xl font-bold text-slate-900 tracking-tight">Upload Research Paper</h2>
        <p className="text-slate-500 text-sm">
          Supports research paper PDFs up to 15MB. Scanned images are not supported.
        </p>
      </div>

      <form onSubmit={handleUploadSubmit} className="space-y-4">
        {/* Drag and Drop Zone */}
        <div
          onDragEnter={handleDrag}
          onDragOver={handleDrag}
          onDragLeave={handleDrag}
          onDrop={handleDrop}
          onClick={() => fileInputRef.current?.click()}
          className={`relative flex flex-col items-center justify-center rounded-2xl border-2 border-dashed p-10 text-center cursor-pointer transition-all duration-300 ${
            dragActive
              ? "border-sky-500 bg-sky-50/50 shadow-inner"
              : file
              ? "border-emerald-400 bg-emerald-50/20"
              : "border-slate-300 bg-white hover:border-slate-400 hover:bg-slate-50/50"
          }`}
        >
          <input
            type="file"
            ref={fileInputRef}
            onChange={handleFileChange}
            accept=".pdf"
            className="hidden"
            disabled={isLoading}
          />

          {file ? (
            <div className="space-y-4 flex flex-col items-center">
              <div className="flex h-14 w-14 items-center justify-center rounded-full bg-emerald-100 text-emerald-600">
                <File className="h-7 w-7" />
              </div>
              <div className="space-y-1">
                <p className="font-semibold text-slate-800 text-sm max-w-sm line-clamp-1">{file.name}</p>
                <p className="text-xs text-slate-500">{(file.size / (1024 * 1024)).toFixed(2)} MB</p>
              </div>
              {!isLoading && (
                <button
                  type="button"
                  onClick={(e) => {
                    e.stopPropagation();
                    setFile(null);
                  }}
                  className="text-xs text-slate-400 hover:text-slate-600 underline"
                >
                  Choose a different file
                </button>
              )}
            </div>
          ) : (
            <div className="space-y-4 flex flex-col items-center">
              <div className="flex h-14 w-14 items-center justify-center rounded-2xl bg-slate-50 text-slate-500 border border-slate-100 shadow-sm">
                <Upload className="h-6 w-6" />
              </div>
              <div className="space-y-1">
                <p className="font-semibold text-slate-800 text-sm">
                  Drag & drop your PDF here, or <span className="text-sky-600 hover:text-sky-500">browse</span>
                </p>
                <p className="text-xs text-slate-400">PDF documents only, max 15MB</p>
              </div>
            </div>
          )}

          {dragActive && (
            <div className="absolute inset-0 rounded-2xl bg-sky-500/10 pointer-events-none"></div>
          )}
        </div>

        {/* Error Alert */}
        {error && (
          <div className="flex items-center gap-2 rounded-lg border border-red-200 bg-red-50 p-4 text-xs text-red-700">
            <AlertCircle className="h-4 w-4 shrink-0" />
            <div>
              <span className="font-semibold">Upload error:</span> {error}
            </div>
          </div>
        )}

        {/* Success Alert */}
        {success && (
          <div className="flex items-center gap-2 rounded-lg border border-emerald-200 bg-emerald-50 p-4 text-xs text-emerald-700">
            <CheckCircle2 className="h-4 w-4 shrink-0" />
            <div>
              <span className="font-semibold">Success!</span> PDF uploaded. Performing text extraction and NLP segmentation...
            </div>
          </div>
        )}

        {/* Action Button */}
        {file && !success && (
          <button
            type="submit"
            disabled={isLoading}
            className={`w-full flex items-center justify-center gap-2 rounded-xl py-3 text-sm font-semibold text-white shadow-lg transition-all duration-200 ${
              isLoading
                ? "bg-slate-700 cursor-not-allowed"
                : "bg-sky-600 hover:bg-sky-500 shadow-sky-600/10"
            }`}
          >
            {isLoading ? (
              <>
                <svg
                  className="animate-spin -ml-1 mr-3 h-4 w-4 text-white"
                  xmlns="http://www.w3.org/2000/svg"
                  fill="none"
                  viewBox="0 0 24 24"
                >
                  <circle
                    className="opacity-25"
                    cx="12"
                    cy="12"
                    r="10"
                    stroke="currentColor"
                    strokeWidth="4"
                  ></circle>
                  <path
                    className="opacity-75"
                    fill="currentColor"
                    d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
                  ></path>
                </svg>
                Extracting and Preprocessing...
              </>
            ) : (
              "Upload and Parse Paper"
            )}
          </button>
        )}
      </form>
    </div>
  );
};
