import React from 'react';
import { X, Cpu, Database, Search, ArrowRight, Layers, Bot, ShieldCheck, CheckCircle2 } from 'lucide-react';

interface ArchitectureModalProps {
  isOpen: boolean;
  onClose: () => void;
}

export const ArchitectureModal: React.FC<ArchitectureModalProps> = ({ isOpen, onClose }) => {
  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-950/80 backdrop-blur-md animate-fade-in">
      <div className="glass-panel border border-emerald-500/40 w-full max-w-4xl max-h-[90vh] overflow-y-auto p-6 lg:p-8 relative shadow-2xl space-y-6">
        
        {/* Close button */}
        <button
          onClick={onClose}
          className="absolute top-4 right-4 p-2 rounded-xl bg-slate-800 text-slate-400 hover:text-white hover:bg-slate-700 transition-all"
        >
          <X className="w-5 h-5" />
        </button>

        {/* Title */}
        <div className="flex items-center gap-3 border-b border-white/10 pb-4">
          <div className="p-3 rounded-xl bg-emerald-500/10 border border-emerald-500/30 text-emerald-400">
            <Cpu className="w-6 h-6" />
          </div>
          <div>
            <h2 className="text-xl font-bold text-white font-serif-title">
              Architecture RAG Agentique & Pipeline JORADP
            </h2>
            <p className="text-xs text-slate-400">
              Flux technique : LangGraph, Qdrant Vector DB, BM25 Lexical & LLM Qwen2.5-14B (Ollama)
            </p>
          </div>
        </div>

        {/* Interactive Diagram Boxes */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-xs">
          
          {/* Node 1 */}
          <div className="bg-slate-900/90 border border-emerald-500/30 rounded-xl p-4 space-y-3 relative group">
            <div className="flex items-center justify-between text-emerald-400 font-bold">
              <span className="flex items-center gap-1.5"><Bot className="w-4 h-4" /> 1. Compréhension</span>
              <span className="text-[10px] font-mono bg-emerald-950 px-2 py-0.5 rounded border border-emerald-500/30">Ollama Qwen2.5</span>
            </div>
            <p className="text-slate-300 leading-relaxed">
              Le nœud <code className="text-emerald-300 font-mono">understand_query</code> reformule la question en mots-clés administratifs et juridiques optimisés (température 0.0).
            </p>
            <div className="text-[11px] text-slate-400 bg-slate-950 p-2 rounded border border-white/5 font-mono">
              Output: Requête de recherche 5-10 mots-clés
            </div>
          </div>

          {/* Node 2 */}
          <div className="bg-slate-900/90 border border-amber-500/30 rounded-xl p-4 space-y-3 relative group">
            <div className="flex items-center justify-between text-amber-400 font-bold">
              <span className="flex items-center gap-1.5"><Database className="w-4 h-4" /> 2. Recherche Hybride</span>
              <span className="text-[10px] font-mono bg-amber-950 px-2 py-0.5 rounded border border-amber-500/30">Qdrant + BM25</span>
            </div>
            <p className="text-slate-300 leading-relaxed">
              Le nœud <code className="text-amber-300 font-mono">retrieve</code> exécute une recherche simultanée dans Qdrant (dense embedding FastEmbed) et BM25 (sparse lexical).
            </p>
            <div className="text-[11px] text-slate-400 bg-slate-950 p-2 rounded border border-white/5 font-mono">
              Fusion: Reciprocal Rank Fusion (RRF top_k=8)
            </div>
          </div>

          {/* Node 3 */}
          <div className="bg-slate-900/90 border border-blue-500/30 rounded-xl p-4 space-y-3 relative group">
            <div className="flex items-center justify-between text-blue-400 font-bold">
              <span className="flex items-center gap-1.5"><ShieldCheck className="w-4 h-4" /> 3. Synthèse & Citations</span>
              <span className="text-[10px] font-mono bg-blue-950 px-2 py-0.5 rounded border border-blue-500/30">Prompt Strict</span>
            </div>
            <p className="text-slate-300 leading-relaxed">
              Le nœud <code className="text-blue-300 font-mono">generate_answer</code> rédige la réponse finale basée uniquement sur les textes extraits avec citation obligatoire <code className="text-blue-300 font-mono">(Source N)</code>.
            </p>
            <div className="text-[11px] text-slate-400 bg-slate-950 p-2 rounded border border-white/5 font-mono">
              Garantie anti-hallucination stricte
            </div>
          </div>

        </div>

        {/* Technical Specs List */}
        <div className="bg-slate-950/80 border border-white/10 rounded-xl p-4 space-y-3 text-xs">
          <h4 className="font-semibold text-slate-200 flex items-center gap-2">
            <Layers className="w-4 h-4 text-emerald-400" /> Composants Clés de la Solution :
          </h4>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 text-slate-300">
            <div className="flex items-start gap-2">
              <CheckCircle2 className="w-4 h-4 text-emerald-400 flex-shrink-0 mt-0.5" />
              <span><strong>Backend FastAPI</strong> : Expose la route POST <code>/api/chat</code> et autorise CORS pour le frontend React.</span>
            </div>
            <div className="flex items-start gap-2">
              <CheckCircle2 className="w-4 h-4 text-emerald-400 flex-shrink-0 mt-0.5" />
              <span><strong>LangGraph StateEngine</strong> : Orchestre l'état et enregistre chaque étape dans le tableau de <code>trace</code>.</span>
            </div>
            <div className="flex items-start gap-2">
              <CheckCircle2 className="w-4 h-4 text-emerald-400 flex-shrink-0 mt-0.5" />
              <span><strong>Base Vectorielle Qdrant</strong> : Stocke les vecteurs d'embeddings numérisés du Journal Officiel.</span>
            </div>
            <div className="flex items-start gap-2">
              <CheckCircle2 className="w-4 h-4 text-emerald-400 flex-shrink-0 mt-0.5" />
              <span><strong>LLM Local Qwen2.5-14B</strong> : Hébergé sous Ollama sans fuite de données vers des API externes.</span>
            </div>
          </div>
        </div>

        {/* Footer */}
        <div className="flex justify-end pt-2">
          <button
            onClick={onClose}
            className="bg-emerald-500 hover:bg-emerald-400 text-slate-950 font-semibold px-5 py-2 rounded-xl transition-all"
          >
            Fermer le Schéma
          </button>
        </div>

      </div>
    </div>
  );
};
