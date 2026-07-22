import React, { useState, useEffect } from 'react';
import { Header } from './components/Header';
import { ChatInterface } from './components/ChatInterface';
import { TraceVisualizer } from './components/TraceVisualizer';
import { SourcesViewer } from './components/SourcesViewer';
import { ArchitectureModal } from './components/ArchitectureModal';
import { Message, SourceItem, TraceStepItem } from './types';
import { sendQuestion, checkHealth } from './services/api';
import { MessageSquare, GitCommit, BookOpen, Layers } from 'lucide-react';

export const App: React.FC = () => {
  const [messages, setMessages] = useState<Message[]>([]);
  const [isLoading, setIsLoading] = useState<boolean>(false);
  const [isBackendConnected, setIsBackendConnected] = useState<boolean>(false);
  const [useMockMode, setUseMockMode] = useState<boolean>(false);

  // Active side panel tab ('none' | 'trace' | 'sources')
  const [activeSidePanel, setActiveSidePanel] = useState<'none' | 'trace' | 'sources'>('none');
  const [selectedTrace, setSelectedTrace] = useState<TraceStepItem[]>([]);
  const [selectedSources, setSelectedSources] = useState<SourceItem[]>([]);

  // Architecture modal state
  const [isArchModalOpen, setIsArchModalOpen] = useState<boolean>(false);

  // Check backend health on mount
  useEffect(() => {
    const pingBackend = async () => {
      const alive = await checkHealth();
      setIsBackendConnected(alive);
    };
    pingBackend();
    const interval = setInterval(pingBackend, 15000);
    return () => clearInterval(interval);
  }, []);

  const handleSendMessage = async (questionText: string) => {
    const userMsgId = Date.now().toString();
    const userMessage: Message = {
      id: userMsgId,
      sender: 'user',
      text: questionText,
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
    };

    setMessages((prev) => [...prev, userMessage]);
    setIsLoading(true);

    try {
      const responseData = await sendQuestion(questionText, useMockMode);

      const agentMessage: Message = {
        id: (Date.now() + 1).toString(),
        sender: 'agent',
        text: responseData.answer,
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
        sources: responseData.sources,
        trace: responseData.trace,
      };

      setMessages((prev) => [...prev, agentMessage]);

      // Automatically open sources or trace panel for rich user experience
      if (responseData.sources && responseData.sources.length > 0) {
        setSelectedSources(responseData.sources);
        setSelectedTrace(responseData.trace);
        setActiveSidePanel('sources');
      }
    } catch (error) {
      console.error('Erreur lors de la génération :', error);
      const errorMessage: Message = {
        id: (Date.now() + 1).toString(),
        sender: 'agent',
        text: "Désolé, une erreur s'est produite lors de la connexion au moteur de recherche JORADP.",
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
      };
      setMessages((prev) => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleSelectMessageTrace = (msg: Message) => {
    if (msg.trace) {
      setSelectedTrace(msg.trace);
      setActiveSidePanel('trace');
    }
  };

  const handleSelectMessageSources = (msg: Message) => {
    if (msg.sources) {
      setSelectedSources(msg.sources);
      setActiveSidePanel('sources');
    }
  };

  return (
    <div className="min-h-screen bg-navy-950 flex flex-col font-sans pb-8">
      
      {/* Header Bar */}
      <Header
        isBackendConnected={isBackendConnected}
        useMockMode={useMockMode}
        setUseMockMode={setUseMockMode}
        onOpenArchitecture={() => setIsArchModalOpen(true)}
      />

      {/* Main Container */}
      <main className="max-w-7xl w-full mx-auto px-4 lg:px-8 flex-1">
        
        {/* Navigation Tabs for Mobile / Side Panel Toggle */}
        <div className="flex items-center justify-between mb-4 border-b border-white/10 pb-3">
          <div className="flex items-center gap-2">
            <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider">Vue Active :</span>
            <div className="flex bg-slate-900/90 p-1 rounded-xl border border-white/10 text-xs">
              <button
                onClick={() => setActiveSidePanel('none')}
                className={`px-3 py-1.5 rounded-lg flex items-center gap-1.5 transition-all font-medium ${
                  activeSidePanel === 'none'
                    ? 'bg-emerald-500 text-slate-950 shadow-sm font-semibold'
                    : 'text-slate-400 hover:text-white'
                }`}
              >
                <MessageSquare className="w-3.5 h-3.5" />
                <span>Chat Principal</span>
              </button>
              
              <button
                onClick={() => setActiveSidePanel('sources')}
                className={`px-3 py-1.5 rounded-lg flex items-center gap-1.5 transition-all font-medium ${
                  activeSidePanel === 'sources'
                    ? 'bg-emerald-500 text-slate-950 shadow-sm font-semibold'
                    : 'text-slate-400 hover:text-white'
                }`}
              >
                <BookOpen className="w-3.5 h-3.5" />
                <span>Sources JORADP ({selectedSources.length})</span>
              </button>

              <button
                onClick={() => setActiveSidePanel('trace')}
                className={`px-3 py-1.5 rounded-lg flex items-center gap-1.5 transition-all font-medium ${
                  activeSidePanel === 'trace'
                    ? 'bg-amber-500 text-slate-950 shadow-sm font-semibold'
                    : 'text-slate-400 hover:text-white'
                }`}
              >
                <GitCommit className="w-3.5 h-3.5" />
                <span>Trace Raisonnement ({selectedTrace.length})</span>
              </button>
            </div>
          </div>
        </div>

        {/* Dynamic Grid Layout */}
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
          
          {/* Chat Window Column */}
          <div
            className={`${
              activeSidePanel !== 'none' ? 'lg:col-span-7' : 'lg:col-span-12'
            } transition-all duration-300`}
          >
            <ChatInterface
              messages={messages}
              onSendMessage={handleSendMessage}
              isLoading={isLoading}
              onSelectMessageTrace={handleSelectMessageTrace}
              onSelectMessageSources={handleSelectMessageSources}
            />
          </div>

          {/* Side Panel Column (Sources or Trace) */}
          {activeSidePanel !== 'none' && (
            <div className="lg:col-span-5 transition-all duration-300 space-y-6">
              {activeSidePanel === 'sources' ? (
                <SourcesViewer
                  sources={selectedSources}
                  onClose={() => setActiveSidePanel('none')}
                />
              ) : (
                <TraceVisualizer
                  trace={selectedTrace}
                  onClose={() => setActiveSidePanel('none')}
                />
              )}
            </div>
          )}

        </div>

      </main>

      {/* Architecture Modal */}
      <ArchitectureModal
        isOpen={isArchModalOpen}
        onClose={() => setIsArchModalOpen(false)}
      />

    </div>
  );
};
