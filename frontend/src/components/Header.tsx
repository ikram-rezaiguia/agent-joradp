import React from 'react';
import { Scale, Cpu, Activity, Sparkles, Server, HelpCircle } from 'lucide-react';

interface HeaderProps {
  isBackendConnected: boolean;
  useMockMode: boolean;
  setUseMockMode: (val: boolean) => void;
  onOpenArchitecture: () => void;
}

export const Header: React.FC<HeaderProps> = ({
  isBackendConnected,
  useMockMode,
  setUseMockMode,
  onOpenArchitecture,
}) => {
  return (
    <header className="sticky top-0 z-40 w-full glass-panel border-b border-white/10 px-4 lg:px-8 py-3 mb-6">
      <div className="max-w-7xl mx-auto flex flex-col md:flex-row items-center justify-between gap-4">
        
        {/* Brand & Logo */}
        <div className="flex items-center gap-3">
          <div className="relative flex items-center justify-center w-11 h-11 rounded-xl bg-gradient-to-br from-emerald-500/20 to-amber-500/20 border border-emerald-500/40 text-emerald-400 shadow-lg shadow-emerald-950/50">
            <Scale className="w-6 h-6 text-emerald-400" />
            <div className="absolute -top-1 -right-1 w-3 h-3 bg-amber-400 rounded-full border-2 border-slate-900 animate-pulse" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h1 className="text-xl font-bold tracking-tight text-white font-serif-title">
                Agent <span className="text-emerald-400 font-sans">JORADP</span>
              </h1>
              <span className="text-[10px] font-semibold uppercase px-2 py-0.5 rounded-full bg-emerald-950/80 text-emerald-300 border border-emerald-500/30">
                v1.0 RAG
              </span>
            </div>
            <p className="text-xs text-slate-400 flex items-center gap-1.5">
              <span>Journal Officiel de la République Algérienne Démocratique et Populaire</span>
            </p>
          </div>
        </div>

        {/* Action Controls & Status */}
        <div className="flex flex-wrap items-center justify-end gap-3 text-xs">
          
          {/* Architecture Modal Button */}
          <button
            onClick={onOpenArchitecture}
            className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-slate-800/80 hover:bg-slate-700/80 border border-white/10 text-slate-200 transition-all shadow-sm"
            title="Voir le schéma du workflow LangGraph + Qdrant + Ollama"
          >
            <Cpu className="w-3.5 h-3.5 text-amber-400" />
            <span className="hidden sm:inline font-medium">Architecture RAG</span>
          </button>

          {/* Toggle Live API / Mock Demo */}
          <div className="flex items-center bg-slate-900/90 p-1 rounded-lg border border-white/10">
            <button
              onClick={() => setUseMockMode(false)}
              className={`px-2.5 py-1 rounded-md transition-all font-medium flex items-center gap-1 ${
                !useMockMode
                  ? 'bg-emerald-500 text-slate-950 shadow-sm'
                  : 'text-slate-400 hover:text-white'
              }`}
            >
              <Server className="w-3 h-3" />
              <span>FastAPI Live</span>
            </button>
            <button
              onClick={() => setUseMockMode(true)}
              className={`px-2.5 py-1 rounded-md transition-all font-medium flex items-center gap-1 ${
                useMockMode
                  ? 'bg-amber-500 text-slate-950 shadow-sm'
                  : 'text-slate-400 hover:text-white'
              }`}
            >
              <Sparkles className="w-3 h-3" />
              <span>Mode Démo</span>
            </button>
          </div>

          {/* Backend Status Indicator */}
          <div className="flex items-center gap-2 px-3 py-1.5 rounded-lg bg-slate-900/60 border border-white/10 text-slate-300">
            <Activity className="w-3.5 h-3.5 text-slate-400" />
            <div className="flex items-center gap-1.5">
              <span
                className={`w-2 h-2 rounded-full ${
                  isBackendConnected
                    ? 'bg-emerald-400 shadow-[0_0_8px_#10b981]'
                    : 'bg-amber-400 shadow-[0_0_8px_#f59e0b]'
                }`}
              />
              <span className="font-mono text-[11px]">
                {isBackendConnected ? 'API :8000 (Actif)' : 'API (Simulé)'}
              </span>
            </div>
          </div>

        </div>

      </div>
    </header>
  );
};
