export interface SourceItem {
  titre: string;
  texte: string;
  numero_jo: number;
  annee: number;
  score?: number;
  rrf_score?: number;
}

export interface TraceStepItem {
  etape: 'comprehension' | 'recherche' | 'generation' | string;
  detail: string;
  resultats?: Array<{
    titre: string;
    score: number;
  }>;
}

export interface ChatResponseData {
  question: string;
  answer: string;
  sources: SourceItem[];
  trace: TraceStepItem[];
}

export interface Message {
  id: string;
  sender: 'user' | 'agent';
  text: string;
  timestamp: string;
  sources?: SourceItem[];
  trace?: TraceStepItem[];
  isLoading?: boolean;
}

export interface SystemStatus {
  fastApi: boolean;
  qdrant: boolean;
  ollama: boolean;
  model: string;
}
