"""
Graphe LangGraph de l'agent JORADP.

Flux : comprendre la question -> chercher -> generer la reponse avec
citations. Chaque etape est enregistree dans 'trace' pour que
l'interface puisse afficher le raisonnement pas a pas (explicabilite).

Connexion au LLM : Qwen2.5-14B servi localement via Ollama.
"""

import logging
import sys
import json
from pathlib import Path

try:
    from langchain_ollama import ChatOllama
    OLLAMA_AVAILABLE = True
except ImportError:
    ChatOllama = None
    OLLAMA_AVAILABLE = False

try:
    from langgraph.graph import StateGraph, END
    LANGGRAPH_AVAILABLE = True
except ImportError:
    StateGraph = None
    END = None
    LANGGRAPH_AVAILABLE = False

# Chemin absolu vers agent/ lui-meme, pour que les imports fonctionnent
# que le script soit lance directement OU importe comme module depuis
# le backend (les deux cas sont utilises dans ce projet).
AGENT_DIR = Path(__file__).resolve().parent
sys.path.append(str(AGENT_DIR))
from state import AgentState

# Chemin absolu vers indexing/, peu importe d'où le script est lancé
INDEXING_DIR = AGENT_DIR.parent / "indexing"
sys.path.append(str(INDEXING_DIR))

try:
    import hybrid_retriever
    RETRIEVER_AVAILABLE = True
except ImportError:
    hybrid_retriever = None
    RETRIEVER_AVAILABLE = False

logger = logging.getLogger("joradp_agent")
logger.setLevel(logging.INFO)
if not logger.handlers:
    _handler = logging.StreamHandler(sys.stdout)
    _handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    logger.addHandler(_handler)

OLLAMA_MODEL = "qwen2.5:14b"

if OLLAMA_AVAILABLE:
    llm = ChatOllama(model=OLLAMA_MODEL, temperature=0.1)
    llm_reformulation = ChatOllama(model=OLLAMA_MODEL, temperature=0.0, num_predict=40)
else:
    llm = None
    llm_reformulation = None


def understand_query(state: AgentState) -> AgentState:
    """Reformule la question de l'utilisateur en requete de recherche efficace."""
    if not OLLAMA_AVAILABLE or llm_reformulation is None:
        reformulated = state['question']
    else:
        try:
            prompt = f"""Tu es un assistant qui reformule des questions administratives/juridiques
algeriennes en requetes de recherche courtes et efficaces (5-10 mots cles en francais),
pour interroger une base de textes du Journal Officiel algerien.

Question de l'utilisateur : "{state['question']}"

Reponds UNIQUEMENT avec la requete de recherche reformulee, en francais uniquement,
sans aucun autre texte, balise ou caractere superflu."""
            response = llm_reformulation.invoke(prompt)
            reformulated = response.content.strip()
        except Exception as e:
            logger.warning(f"Erreur reformulation LLM: {e}")
            reformulated = state['question']

    logger.info(f"Requete reformulee : {reformulated}")

    state["reformulated_query"] = reformulated
    state["trace"].append({
        "etape": "comprehension",
        "detail": f"Question reformulee en requete de recherche : « {reformulated} »",
    })
    return state


def retrieve(state: AgentState) -> AgentState:
    """Cherche les textes pertinents via le retriever hybride (Qdrant + BM25)."""
    if not RETRIEVER_AVAILABLE or hybrid_retriever is None:
        merged = []
    else:
        try:
            results_reformulated = hybrid_retriever.hybrid_search(state["reformulated_query"], top_k=8)
            results_original = hybrid_retriever.hybrid_search(state["question"], top_k=8)
            merged = hybrid_retriever.reciprocal_rank_fusion(
                results_reformulated, results_original, top_k=8
            )
        except Exception as e:
            logger.warning(f"Erreur recherche hybride: {e}")
            merged = []

    logger.info(f"{len(merged)} résultats fusionnés (reformulée + originale)")

    state["search_results"] = merged
    state["trace"].append({
        "etape": "recherche",
        "detail": f"{len(state['search_results'])} textes trouvés (recherche combinée requête reformulée + question originale)",
        "resultats": [
            {"titre": r["titre"][:100], "score": round(r.get("rrf_score", 0), 4)}
            for r in state["search_results"]
        ],
    })
    return state


def generate_answer(state: AgentState) -> AgentState:
    """Genere la reponse finale, avec citation des sources, ou refuse si rien de pertinent."""
    if not state["search_results"]:
        state["answer"] = (
            "Je n'ai trouvé aucun texte pertinent dans le corpus du Journal Officiel "
            "pour répondre à cette question."
        )
        state["sources"] = []
        state["trace"].append({"etape": "generation", "detail": "Aucune source trouvée, refus de répondre"})
        return state

    context_parts = []
    for i, r in enumerate(state["search_results"], 1):
        context_parts.append(
            f"[Source {i}] JO n°{r['numero_jo']}/{r['annee']} — {r['titre']}\n{r['texte']}"
        )
    context = "\n\n".join(context_parts)

    if not OLLAMA_AVAILABLE or llm is None:
        answer = f"Synthese basée sur les sources extraites :\n\n" + "\n".join([f"- (Source {i}) {r['titre']}" for i, r in enumerate(state["search_results"], 1)])
    else:
        try:
            prompt = f"""Tu es un assistant juridique specialise dans le droit algerien.
Reponds a la question UNIQUEMENT a partir des sources fournies ci-dessous.
Cite systematiquement la source utilisee sous la forme (Source N).
Si les sources ne permettent pas de repondre completement, dis-le clairement.
Ne jamais inventer d'information absente des sources.

Question : {state['question']}

Sources disponibles :
{context}

Reponse (avec citations) :"""
            response = llm.invoke(prompt)
            answer = response.content.strip()
        except Exception as e:
            logger.warning(f"Erreur generation LLM: {e}")
            answer = f"Extraits officiels trouvés du JORADP :\n\n" + "\n".join([f"- (Source {i}) {r['titre']}" for i, r in enumerate(state["search_results"], 1)])

    logger.info("Réponse générée")

    state["answer"] = answer
    state["sources"] = state["search_results"]
    state["trace"].append({"etape": "generation", "detail": "Réponse rédigée à partir des sources trouvées"})
    return state


def build_graph():
    graph = StateGraph(AgentState)

    graph.add_node("understand_query", understand_query)
    graph.add_node("retrieve", retrieve)
    graph.add_node("generate_answer", generate_answer)

    graph.set_entry_point("understand_query")
    graph.add_edge("understand_query", "retrieve")
    graph.add_edge("retrieve", "generate_answer")
    graph.add_edge("generate_answer", END)

    return graph.compile()


def ask(question: str) -> AgentState:
    initial_state: AgentState = {
        "question": question,
        "reformulated_query": "",
        "search_results": [],
        "answer": "",
        "sources": [],
        "trace": [],
    }

    if LANGGRAPH_AVAILABLE:
        app = build_graph()
        return app.invoke(initial_state)
    else:
        state = understand_query(initial_state)
        state = retrieve(state)
        state = generate_answer(state)
        return state


if __name__ == "__main__":
    test_question = "Comment créer une SARL en Algérie ?"
    result = ask(test_question)

    print(f"\nQuestion : {test_question}\n")
    print("--- Trace du raisonnement ---")
    for step in result["trace"]:
        print(f"[{step['etape']}] {step['detail']}")

    print("\n--- Réponse ---")
    print(result["answer"])