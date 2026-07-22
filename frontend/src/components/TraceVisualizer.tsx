import React from 'react';
import { GitCommit, Search, Brain, FileCheck, CheckCircle2, ArrowRight, Layers } from 'lucide-react';
import { TraceStepItem } from '../types';

interface TraceVisualizerProps {
  trace?: TraceStepItem[];
  onClose?: () => void;
}

export const TraceVisualizer: React.FC<TraceVisualizerProps> = ({ trace, onClose }) => {
  if (!trace || trace.length === 0) {
    return (
      <div className="glass-panel p-6 text-center text-slate-400 text-sm">
        <GitCommit className="w-8 h-8 text-amber-500/50 mx-auto mb-2" />
        <p>Sélectionnez une réponse dans le chat pour inspecter la trace du raisonnement LangGraph.</p>
      </div>
    );
  }

  const getStepIcon = (etape: string) => {
    switch (etape) {
      case 'comprehension':
        return <Brain className="w-4 h-4 text-emerald-400" />;
      case 'recherche':
        return <Search className="w-4 h-4 text-amber-400" />;
      case 'generation':
        return <FileCheck className="w-4 h-4 text-blue-400" />;
      default:
        return <Layers className="w-4 h-4 text-purple-400" />;
    }
  };

  const getStepTitle = (etape: string) => {
    switch (etape) {
      case 'comprehension':
        return 'Étape 1 : Reformulation & Compréhension LLM';
      case 'recherche':
        return 'Étape 2 : Recherche Hybride (Qdrant Vectoriel + BM25 Lexical)';
      case 'generation':
        return 'Étape 3 : Génération & Validation des Citations Juridiques';
      default:
        return `Étape : ${etape}`;
    }
  };

  return (
    <div className="glass-panel border border-amber-500/30 p-5 lg:p-6 space-y-6 shadow-2xl relative">
      
      {/* Header */}
      <div className="flex items-center justify-between border-b border-white/10 pb-4">
        <div className="flex items-center gap-2.5">
          <div className="p-2 rounded-lg bg-amber-500/10 border border-amber-500/30 text-amber-400">
            <GitCommit className="w-5 h-5" />
          </div>
          <div>
            <h3 className="text-base font-bold text-white flex items-center gap-2">
              Trace du Raisonnement Agentique
              <span className="text-[10px] font-mono bg-amber-950/80 text-amber-400 border border-amber-500/40 px-2 py-0.5 rounded">
                LangGraph State Engine
              </span>
            </h3>
            <p className="text-xs text-slate-400">
              Visualisation pas à pas du graphe de décision et du score RRF
            </p>
          </div>
        </div>
        {onClose && (
          <button
            onClick={onClose}
            className="text-xs px-2.5 py-1 rounded bg-slate-800 text-slate-400 hover:text-white"
          >
            Fermer
          </button>
        )}
      </div>

      {/* Timeline steps */}
      <div className="relative pl-6 space-y-6 before:absolute before:left-2.5 before:top-3 before:bottom-3 before:w-0.5 before:bg-gradient-to-b before:from-emerald-500 before:via-amber-500 before:to-blue-500">
        {trace.map((step, idx) => (
          <div key={idx} className="relative group">
            
            {/* Step Node Marker */}
            <div className="absolute -left-[30px] top-0 w-6 h-6 rounded-full bg-slate-900 border-2 border-amber-400 flex items-center justify-center text-amber-400 shadow-md">
              {getStepIcon(step.etape)}
            </div>

            {/* Step Content Card */}
            <div className="bg-slate-900/90 border border-white/10 rounded-xl p-4 space-y-3 hover:border-amber-500/40 transition-all">
              <div className="flex items-center justify-between">
                <span className="text-xs font-semibold text-amber-400 uppercase tracking-wider">
                  {getStepTitle(step.etape)}
                </span>
                <span className="text-[11px] font-mono text-slate-500 flex items-center gap-1">
                  <CheckCircle2 className="w-3 h-3 text-emerald-400" /> Succès
                </span>
              </div>

              <p className="text-sm text-slate-200 leading-relaxed font-sans">
                {step.detail}
              </p>

              {/* Sub-results (e.g. search scores) */}
              {step.resultats && step.resultats.length > 0 && (
                <div className="mt-3 pt-3 border-t border-white/5 space-y-2">
                  <span className="text-xs text-slate-400 font-semibold block">
                    Score de Fusion RRF (Reciprocal Rank Fusion) :
                  </span>
                  <div className="space-y-1.5">
                    {step.resultats.map((res, rIdx) => (
                      <div
                        key={rIdx}
                        className="flex items-center justify-between text-xs bg-slate-950/60 px-3 py-2 rounded-lg border border-white/5"
                      >
                        <span className="truncate text-slate-300 max-w-[75%] font-mono">
                          {res.titre}
                        </span>
                        <span className="font-mono text-emerald-400 font-bold bg-emerald-950/80 px-2 py-0.5 rounded border border-emerald-500/20">
                          score: {res.score}
                        </span>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>

          </div>
        ))}
      </div>

    </div>
  );
};
