import React, { useState, useRef, useEffect } from 'react';
import { Send, Bot, User, Sparkles, BookOpen, GitCommit, Copy, Check, ShieldCheck } from 'lucide-react';
import { Message } from '../types';

interface ChatInterfaceProps {
  messages: Message[];
  onSendMessage: (text: string) => void;
  isLoading: boolean;
  onSelectMessageTrace: (msg: Message) => void;
  onSelectMessageSources: (msg: Message) => void;
}

const PRESET_QUESTIONS = [
  "Comment créer une SARL en Algérie et quel est le capital social ?",
  "Quelles sont les conditions de validité du bail commercial ?",
  "Quelle est la procédure d'immatriculation au registre du commerce ?",
  "Quels sont les droits d'enregistrement pour les contrats d'entreprise ?"
];

export const ChatInterface: React.FC<ChatInterfaceProps> = ({
  messages,
  onSendMessage,
  isLoading,
  onSelectMessageTrace,
  onSelectMessageSources,
}) => {
  const [input, setInput] = useState('');
  const [copiedId, setCopiedId] = useState<string | null>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, isLoading]);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim() || isLoading) return;
    onSendMessage(input.trim());
    setInput('');
  };

  const handleCopy = (id: string, text: string) => {
    navigator.clipboard.writeText(text);
    setCopiedId(id);
    setTimeout(() => setCopiedId(null), 2000);
  };

  return (
    <div className="flex flex-col h-[78vh] glass-panel overflow-hidden border border-white/10 shadow-2xl relative">
      
      {/* Header Bar of Chat Panel */}
      <div className="px-6 py-4 border-b border-white/10 bg-slate-900/60 flex items-center justify-between">
        <div className="flex items-center gap-2.5">
          <div className="p-2 rounded-lg bg-emerald-500/10 border border-emerald-500/30 text-emerald-400">
            <Bot className="w-5 h-5" />
          </div>
          <div>
            <h2 className="text-base font-semibold text-slate-100 flex items-center gap-2">
              Assistant Juridique JORADP
              <span className="flex items-center gap-1 text-[11px] font-mono text-emerald-400 bg-emerald-950/60 px-2 py-0.5 rounded border border-emerald-500/30">
                <ShieldCheck className="w-3 h-3" /> Sources Officielles
              </span>
            </h2>
            <p className="text-xs text-slate-400">Posez vos questions sur le droit et la réglementation algérienne</p>
          </div>
        </div>
      </div>

      {/* Messages List Area */}
      <div className="flex-1 overflow-y-auto p-4 lg:p-6 space-y-6">
        {messages.length === 0 ? (
          <div className="h-full flex flex-col items-center justify-center text-center max-w-lg mx-auto py-10">
            <div className="w-16 h-16 rounded-2xl bg-gradient-to-br from-emerald-500/20 to-amber-500/20 border border-emerald-500/30 flex items-center justify-center text-emerald-400 mb-4 animate-float">
              <Bot className="w-8 h-8" />
            </div>
            <h3 className="text-lg font-bold text-white mb-2 font-serif-title">
              Bienvenue sur Agent JORADP
            </h3>
            <p className="text-sm text-slate-400 mb-6 leading-relaxed">
              Interrogez directement la base de textes officiels du Journal Officiel de la République Algérienne avec traçabilité complète des sources juridiques.
            </p>
            
            {/* Suggested Questions */}
            <div className="w-full space-y-2">
              <p className="text-xs font-semibold text-amber-400 uppercase tracking-wider mb-3">
                Exemples de questions fréquentes :
              </p>
              <div className="grid grid-cols-1 gap-2 text-left">
                {PRESET_QUESTIONS.map((q, idx) => (
                  <button
                    key={idx}
                    onClick={() => onSendMessage(q)}
                    className="glass-pill px-4 py-3 rounded-xl text-xs text-slate-200 text-left hover:text-emerald-300 transition-all flex items-center justify-between group"
                  >
                    <span>{q}</span>
                    <Sparkles className="w-3.5 h-3.5 text-slate-500 group-hover:text-emerald-400 transition-colors flex-shrink-0 ml-2" />
                  </button>
                ))}
              </div>
            </div>
          </div>
        ) : (
          messages.map((msg) => (
            <div
              key={msg.id}
              className={`flex gap-3 lg:gap-4 ${
                msg.sender === 'user' ? 'justify-end' : 'justify-start'
              }`}
            >
              {msg.sender === 'agent' && (
                <div className="w-9 h-9 rounded-xl bg-emerald-950 border border-emerald-500/40 text-emerald-400 flex items-center justify-center flex-shrink-0 shadow-md">
                  <Bot className="w-5 h-5" />
                </div>
              )}

              <div className={`max-w-[85%] lg:max-w-[75%] space-y-2`}>
                
                {/* Bubble Container */}
                <div
                  className={`p-4 lg:p-5 rounded-2xl text-sm leading-relaxed ${
                    msg.sender === 'user'
                      ? 'bg-gradient-to-r from-emerald-600 to-emerald-700 text-white shadow-lg shadow-emerald-950/40 rounded-br-none'
                      : 'bg-slate-900/90 border border-white/10 text-slate-100 rounded-bl-none shadow-xl'
                  }`}
                >
                  <div className="whitespace-pre-wrap font-sans">
                    {msg.text}
                  </div>
                </div>

                {/* Agent Action Bar (Sources + Trace Buttons) */}
                {msg.sender === 'agent' && (
                  <div className="flex flex-wrap items-center gap-2 pt-1 px-1">
                    
                    {/* Sources Badge & Button */}
                    {msg.sources && msg.sources.length > 0 && (
                      <button
                        onClick={() => onSelectMessageSources(msg)}
                        className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-emerald-950/80 hover:bg-emerald-900/80 border border-emerald-500/40 text-emerald-300 text-xs transition-all shadow-sm"
                      >
                        <BookOpen className="w-3.5 h-3.5 text-emerald-400" />
                        <span>Voir {msg.sources.length} sources JORADP</span>
                      </button>
                    )}

                    {/* Reasoning Trace Button */}
                    {msg.trace && msg.trace.length > 0 && (
                      <button
                        onClick={() => onSelectMessageTrace(msg)}
                        className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-amber-950/80 hover:bg-amber-900/80 border border-amber-500/40 text-amber-300 text-xs transition-all shadow-sm"
                      >
                        <GitCommit className="w-3.5 h-3.5 text-amber-400" />
                        <span>Inspecter la trace agentique</span>
                      </button>
                    )}

                    {/* Copy Response */}
                    <button
                      onClick={() => handleCopy(msg.id, msg.text)}
                      className="flex items-center gap-1 px-2.5 py-1.5 rounded-lg bg-slate-800/60 hover:bg-slate-700/60 text-slate-400 hover:text-white text-xs transition-all ml-auto"
                      title="Copier la réponse"
                    >
                      {copiedId === msg.id ? (
                        <>
                          <Check className="w-3.5 h-3.5 text-emerald-400" />
                          <span className="text-emerald-400">Copié</span>
                        </>
                      ) : (
                        <>
                          <Copy className="w-3.5 h-3.5" />
                          <span>Copier</span>
                        </>
                      )}
                    </button>

                  </div>
                )}

              </div>

              {msg.sender === 'user' && (
                <div className="w-9 h-9 rounded-xl bg-slate-800 border border-slate-700 text-slate-300 flex items-center justify-center flex-shrink-0 shadow-md">
                  <User className="w-5 h-5" />
                </div>
              )}
            </div>
          ))
        )}

        {/* Loading Indicator */}
        {isLoading && (
          <div className="flex gap-3 items-center text-slate-400 text-xs bg-slate-900/80 border border-emerald-500/30 p-4 rounded-xl max-w-md animate-pulse">
            <div className="w-7 h-7 rounded-lg bg-emerald-500/20 text-emerald-400 flex items-center justify-center">
              <Bot className="w-4 h-4 animate-spin" />
            </div>
            <div className="space-y-1">
              <p className="font-semibold text-emerald-400 flex items-center gap-1.5">
                Traitement en cours par l'Agent JORADP...
              </p>
              <p className="text-slate-400">
                Reformulation LLM → Recherche Hybride (Qdrant + BM25) → Synthèse des citations
              </p>
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Input Submit Form Bar */}
      <div className="p-4 border-t border-white/10 bg-slate-900/80 backdrop-blur-md">
        <form onSubmit={handleSubmit} className="flex gap-2 items-center">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Posez votre question juridique (ex: procédure de création d'entreprise)..."
            disabled={isLoading}
            className="flex-1 bg-slate-950/80 border border-white/15 rounded-xl px-4 py-3 text-sm text-slate-100 placeholder-slate-500 focus:outline-none focus:border-emerald-500 focus:ring-1 focus:ring-emerald-500 transition-all"
          />
          <button
            type="submit"
            disabled={!input.trim() || isLoading}
            className="bg-emerald-500 hover:bg-emerald-400 disabled:opacity-50 disabled:cursor-not-allowed text-slate-950 font-semibold px-5 py-3 rounded-xl transition-all flex items-center gap-2 shadow-lg shadow-emerald-500/20"
          >
            <span>Envoyer</span>
            <Send className="w-4 h-4" />
          </button>
        </form>
      </div>

    </div>
  );
};
