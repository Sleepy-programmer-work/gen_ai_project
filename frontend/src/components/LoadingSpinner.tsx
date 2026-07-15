import React from "react";
import { Loader2 } from "lucide-react";

interface LoadingSpinnerProps {
  message?: string;
  submessage?: string;
}

export const LoadingSpinner: React.FC<LoadingSpinnerProps> = ({
  message = "Loading...",
  submessage,
}) => {
  return (
    <div className="flex flex-col items-center justify-center py-12 text-center">
      <div className="relative flex items-center justify-center">
        {/* Glow behind loader */}
        <div className="absolute h-16 w-16 animate-pulse rounded-full bg-sky-400/20 blur-xl"></div>
        <Loader2 className="h-10 w-10 animate-spin text-sky-600 relative z-10" />
      </div>
      <h3 className="mt-4 text-base font-semibold text-slate-800">{message}</h3>
      {submessage && <p className="mt-1 text-xs text-slate-500 max-w-sm">{submessage}</p>}
    </div>
  );
};
