"""
Teste l'agent sur plusieurs questions choisies pour correspondre au
contenu reel du corpus actuel (arretes/decrets 2025-2026), plutot que
des questions structurelles type "code du commerce" que le corpus ne
couvre pas encore.
"""

from graph import ask

TEST_QUESTIONS = [
    "Quels arrêtés concernent l'agrément de sociétés de courtage d'assurance ?",
    "Qu'est-ce que l'incubateur créé par arrêté interministériel ?",
    "Quels décrets portent sur des transferts de crédits budgétaires en 2026 ?",
    "Y a-t-il eu des retraits d'agrément d'EURL en assurance ?",
]

if __name__ == "__main__":
    for i, question in enumerate(TEST_QUESTIONS, 1):
        print(f"\n{'='*70}")
        print(f"TEST {i}/{len(TEST_QUESTIONS)} : {question}")
        print('='*70)

        result = ask(question)

        print("\n--- Trace ---")
        for step in result["trace"]:
            print(f"  [{step['etape']}] {step['detail']}")

        print("\n--- Réponse ---")
        print(result["answer"])
        print()