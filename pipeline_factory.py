from typing import TypedDict
from langgraph.graph import StateGraph, END
from langchain_ollama import ChatOllama

# -- Modèle local --------------------------------------------------
llm = ChatOllama(model="qwen2.5-coder", temperature=0.3)

# -- State partagé entre tous les agents ---------------------------
class PipelineState(TypedDict):
    user_story: str
    specs: str
    code: str
    review: str
    documentation: str

def agent_analyste(state: PipelineState) -> PipelineState:
    print("\n [Agent analyste] Génération des spécifications techniques à partir de la user story...")
    prompt = f""" Tu es un analyste logiciel technique senior.
    A partir de cette user story, génére des spécification technique détaillées et structurées pour un développeur.
    
USER STORY:
{state['user_story']}
Réponds avec :
1. Objectif fonctionnel
2.Entrées / Sorties attendues
3. Contraintes techniques
4. Critères d'acceptation (Given / When / Then)
"""
    response = llm.invoke(prompt)
    return {"specs": response.content}


def agent_codeur(state: PipelineState) -> PipelineState:
    print("\n [Agent codeur] Génération du code source et des tests unitaires à partir des spécifications techniques...")
    prompt = f""" Tu es un développeur Python senior.
    A partir de ces spécifications techniques, génère le code Python et les tests unitaires pytest correspondants.

SPECIFICATIONS TECHNIQUES:
{state['specs']}
Réponds avec :
1. Le code source complet
2. Les tests unitaires pytest (fichier test_*.py)
"""
    response = llm.invoke(prompt)
    return {"code": response.content}


def agent_reviewer(state: PipelineState) -> PipelineState:
    print("\n [Agent reviewer] Revue de code source...")
    prompt = f""" Tu es un développeur senior et un expert en revue de code.
    A partir de ce code source et de ces spécifications techniques, effectue une revue de code complète et détaillée.
{state['code']}
{state['specs']}
Évalue avec :
1.Bugs potentiels
2.Sécurité
3.Améliorations possibles
4.Respect des spécifications techniques
5.Qualité du code (lisibilité, maintenabilité, performance) avec un score(0-10)
"""
    response = llm.invoke(prompt)
    return {"review": response.content}


def agent_doc(state: PipelineState) -> PipelineState:
    print("\n [Agent doc] Génération de la documentation technique...")
    prompt = f""" Tu es un rédacteur technique senior.
    A partir de ce livrable, génère une documentation technique complète et détaillée

USER STORY:
{state['user_story']}

SPÉCIFICATIONS TECHNIQUES:
{state['specs']}

CODE SOURCE:
{state['code']}

REVUE DE CODE:
{state['review']}


Génére :
1. Readme.md avec description et getStarted
2. Documentation des fonctions et classes (docstrings)
3. Instructions pour exécuter les tests unitaires et interpréter les résultats
"""
    response = llm.invoke(prompt)
    return {"documentation": response.content}


# -- Construction du graphe d'état pour le pipeline agentic ---------
def build_pipeline() -> StateGraph:
    graph = StateGraph(PipelineState)

    graph.add_node("analyste", agent_analyste)
    graph.add_node("codeur", agent_codeur)
    graph.add_node("reviewer", agent_reviewer)
    graph.add_node("doc", agent_doc)

    # -- Définition des liens ---------------------------------------
    graph.set_entry_point("analyste")
    graph.add_edge("analyste", "codeur")
    graph.add_edge("codeur", "reviewer")
    graph.add_edge("reviewer", "doc")
    graph.add_edge("doc", END)

    return graph.compile()

def run_pipeline(user_story: str) -> dict:

    pipeline = build_pipeline()
    
    initial_state: PipelineState = {
        "user_story": user_story,
        "specs": "",
        "code": "",
        "review": "",
        "documentation": ""
    }

    print("=" * 60)
    print("🚀 Lancement du pipeline agentic")
    print("=" * 60)
    print(f"📝 User Story : {user_story}")

    final_state = pipeline.invoke(initial_state)

    print("\n" + "=" * 60)
    print("✅ Pipeline terminé ! Résumé 😊")
    print("=" * 60)
    print(f"\n📋 SPECS :\n{final_state['specs'][:300]}...")
    print(f"\n💻 CODE :\n{final_state['code'][:300]}...")
    print(f"\n🔍 REVIEW :\n{final_state['review'][:300]}...")
    print(f"\n📚 DOC :\n{final_state['documentation'][:300]}...")

    return final_state

if __name__ == "__main__":
    user_story = (
        "En tant qu'utilisateur, je veux pouvoir calculer la moyenne, "
        "le minimum et le maximum d'une liste notes d'étudiant "
        "afin de générer un rapport de classe simple"
    )
    run_pipeline(user_story)
    result = run_pipeline(user_story)

    with open("livrable_final.md", "w", encoding="utf-8") as f:
        f.write("# Livrable final\n\n")
        f.write("## User Story\n")
        f.write(f"{result['user_story']}\n\n")
        f.write("## Spécifications techniques\n")
        f.write(f"{result['specs']}\n\n")
        f.write("## Code source\n")
        f.write(f"{result['code']}\n\n")
        f.write("## Revue de code\n")
        f.write(f"{result['review']}\n\n")
        f.write("## Documentation technique\n")
        f.write(f"{result['documentation']}\n")
 
    print("\n✅ Le livrable final a été généré dans le fichier 'livrable_final.md'.")
    