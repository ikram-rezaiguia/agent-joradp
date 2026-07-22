"""
Etat partage entre les noeuds du graphe de l'agent JORADP.
Chaque noeud lit et/ou modifie ce dictionnaire au fil de l'execution.
"""

from typing import TypedDict


class AgentState(TypedDict):
    question: str                  # question originale de l'utilisateur
    reformulated_query: str        # question reformulee pour la recherche
    search_results: list[dict]     # resultats bruts du retriever hybride
    answer: str                    # reponse finale generee
    sources: list[dict]            # sources citees dans la reponse
    trace: list[dict]              # journal des etapes, pour l'interface (explicabilite)