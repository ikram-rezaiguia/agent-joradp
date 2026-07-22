import React, { useState } from 'react';
import { BookOpen, ExternalLink, ShieldCheck, Copy, Check, FileText, Calendar } from 'lucide-react';
import { SourceItem } from '../types';

interface SourcesViewerProps {
  sources?: SourceItem[];
  onClose?: () => void;
}

export const SourcesViewer: React.FC<SourcesViewerProps> = ({ sources, onClose }) => {
  const [copiedIdx, setCopiedIdx] = useState<number | null>(null);

  if (!sources || sources.length === 0) {
    return (
      <div className="glass-panel p-6 text-center text-slate-400 text-sm">
        <BookOpen className="w-8 h-8 text-emerald-500/50 mx-auto mb-2" />
        <p>Aucune source juridique sélectionnée. Cliquez sur "Voir les sources" dans une réponse pour afficher les extraits officiels du JORADP.</p>
      </div>
    );
  }

  const handleCopyCitation = (idx: number, src: SourceItem) => {
    const citation = `Source : JORADP N°${src.numero_jo} (${src.annee}) — ${src.titre}\n"${src.texte}"`;
    navigator.clipboard.writeText(citation);
    setCopiedIdx(idx);
    setTimeout(() => setCopiedIdx(null), 2000);
  };

  return (
    <div className="glass-panel border border-emerald-500/30 p-5 lg:p-6 space-y-6 shadow-2xl relative">
      
      {/* Header */}
      <div className="flex items-center justify-between border-b border-white/10 pb-4">
        <div className="flex items-center gap-2.5">
          <div className="p-2 rounded-lg bg-emerald-500/10 border border-emerald-500/30 text-emerald-400">
            <BookOpen className="w-5 h-5" />
          </div>
          <div>
            <h3 className="text-base font-bold text-white flex items-center gap-2 font-serif-title">
              Corpus Officiel du JORADP
              <span className="text-[10px] font-sans font-semibold bg-emerald-950/80 text-emerald-300 border border-emerald-500/40 px-2 py-0.5 rounded flex items-center gap-1">
                <ShieldCheck className="w-3 h-3" /> {sources.length} Extraits Vérifiés
              </span>
            </h3>
            <p className="text-xs text-slate-400">Textes de lois et décrets de la République Algérienne</p>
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

      {/* List of Sources */}
      <div className="space-y-4 max-h-[65vh] overflow-y-auto pr-1">
        {sources.map((src, idx) => (
          <div
            key={idx}
            className="bg-slate-900/90 border border-white/10 hover:border-emerald-500/40 rounded-xl p-4 lg:p-5 space-y-3 transition-all shadow-md group"
          >
            
            {/* Title & Badges */}
            <div className="flex flex-wrap items-start justify-between gap-2">
              <h4 className="text-sm font-semibold text-emerald-300 flex-1 leading-snug font-sans">
                {src.titre}
              </h4>
              <div className="flex items-center gap-2 flex-shrink-0">
                <span className="text-[11px] font-mono bg-emerald-950 text-emerald-400 border border-emerald-500/30 px-2 py-0.5 rounded flex items-center gap-1">
                  <FileText className="w-3 h-3" /> JO n°{src.numero_jo}
                </span>
                <span className="text-[11px] font-mono bg-slate-800 text-amber-400 border border-amber-500/20 px-2 py-0.5 rounded flex items-center gap-1">
                  <Calendar className="w-3 h-3" /> {src.annee}
                </span>
              </div>
            </div>

            {/* Extracted Legal Text */}
            <blockquote className="text-xs text-slate-300 italic bg-slate-950/70 p-3.5 rounded-lg border-l-2 border-emerald-500 font-serif leading-relaxed">
              "{src.texte}"
            </blockquote>

            {/* Footer Metadata & Action */}
            <div className="flex items-center justify-between text-xs text-slate-400 pt-2 border-t border-white/5">
              {src.rrf_score && (
                <span className="font-mono text-[11px] text-slate-400">
                  Pertinence RRF : <strong className="text-emerald-400">{src.rrf_score}</strong>
                </span>
              )}
              
              <button
                onClick={() => handleCopyCitation(idx, src)}
                className="flex items-center gap-1 text-slate-400 hover:text-emerald-300 transition-colors ml-auto text-xs"
              >
                {copiedIdx === idx ? (
                  <>
                    <Check className="w-3.5 h-3.5 text-emerald-400" />
                    <span className="text-emerald-400 font-semibold">Citation copiée</span>
                  </>
                ) : (
                  <>
                    <Copy className="w-3.5 h-3.5" />
                    <span>Copier la citation</span>
                  </>
                )}
              </button>
            </div>

          </div>
        ))}
      </div>

    </div>
  );
};
