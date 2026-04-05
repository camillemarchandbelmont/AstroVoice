/**
 * SessionHeader — Top bar with ASTRA branding, status indicator, and session controls.
 *
 * Features:
 * - Animated status indicator with label
 * - New session button with confirmation
 * - Responsive layout
 */

import { useState } from "react";
import type { AgentStatus } from "../types";

interface SessionHeaderProps {
  status: AgentStatus;
  onReset: () => void;
}

function getStatusLabel(status: AgentStatus): { text: string; color: string; pulse: boolean } {
  switch (status) {
    case "idle":
      return { text: "Prêt", color: "bg-emerald-500", pulse: false };
    case "connecting":
      return { text: "Connexion...", color: "bg-yellow-400", pulse: true };
    case "streaming":
      return { text: "ASTRA répond...", color: "bg-purple-500", pulse: true };
    case "tool_calling":
      return { text: "Consultation en cours...", color: "bg-blue-500", pulse: true };
    case "finished":
      return { text: "Terminé", color: "bg-emerald-500", pulse: false };
    case "error":
      return { text: "Erreur", color: "bg-red-500", pulse: false };
  }
}

export default function SessionHeader({ status, onReset }: SessionHeaderProps) {
  const statusInfo = getStatusLabel(status);
  const [showConfirm, setShowConfirm] = useState(false);

  const handleReset = () => {
    if (showConfirm) {
      onReset();
      setShowConfirm(false);
    } else {
      setShowConfirm(true);
      // Auto-hide confirmation after 3 seconds
      setTimeout(() => setShowConfirm(false), 3000);
    }
  };

  return (
    <header className="border-b border-gray-800 bg-gray-900/90 backdrop-blur-md px-4 sm:px-6 py-3">
      <div className="max-w-3xl mx-auto flex items-center justify-between">
        {/* Logo and subtitle */}
        <div className="flex items-center gap-3">
          <div className="text-xl">🔮</div>
          <div>
            <h1 className="text-lg font-bold bg-gradient-to-r from-purple-400 via-violet-400 to-indigo-400 bg-clip-text text-transparent leading-tight">
              ASTRA
            </h1>
            <span className="text-[10px] text-gray-500 hidden sm:inline">
              Astrologie · Tarot
            </span>
          </div>
        </div>

        <div className="flex items-center gap-3 sm:gap-4">
          {/* Status indicator */}
          <div className="flex items-center gap-2">
            <div className="relative">
              <div className={`h-2 w-2 rounded-full ${statusInfo.color}`}></div>
              {statusInfo.pulse && (
                <div className={`absolute inset-0 h-2 w-2 rounded-full ${statusInfo.color} animate-ping opacity-50`}></div>
              )}
            </div>
            <span className="text-xs text-gray-400 hidden sm:inline">{statusInfo.text}</span>
          </div>

          {/* Reset button */}
          <button
            onClick={handleReset}
            className={`text-xs px-3 py-1.5 rounded-lg transition-all duration-200 ${
              showConfirm
                ? "bg-red-600/20 border border-red-500/50 text-red-300 hover:bg-red-600/30"
                : "text-gray-500 hover:text-gray-300 hover:bg-gray-800 border border-transparent"
            }`}
          >
            {showConfirm ? "Confirmer ?" : "Nouvelle session"}
          </button>
        </div>
      </div>
    </header>
  );
}
