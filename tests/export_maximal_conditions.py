# tests/export_maximal_conditions.py
import json
import os
import sys
from itertools import combinations

# Ajout du chemin parent
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from topology.pseudosphere import generate_full_pseudosphere
from topology.protocol_complex import generate_u_complex
from core.simplicial_complex import SimplicialComplex
from solvers.ordering import get_optimized_order
from solvers.backtracking import BacktrackingSolver

def find_and_export_maximal_conditions():
    print("="*70)
    print("RECHERCHE ET EXPORT DES CONDITIONS MAXIMALES")
    print("="*70)

    # Paramètres de la Mission 2 (3 processus, 1 crash, binaire)
    n = 2
    t = 1
    k = 1
    processes = [f"P{i}" for i in range(n + 1)]
    values = [0, 1]

    # 1. Génération de la Pseudosphère complète
    ps = generate_full_pseudosphere(processes, values)
    all_facets = list(ps.maximal_simplices)
    total_facets = len(all_facets)

    print(f"Pseudosphère initiale générée : {total_facets} facettes.")
    
    maximal_conditions = []

    # 2. Recherche Top-Down : On commence par la taille maximale (8) jusqu'à 1
    for size in range(total_facets, 0, -1):
        print(f"Test des sous-complexes de taille {size}...")
        found_at_this_size = False
        
        # On teste toutes les combinaisons possibles de cette taille
        for combo in combinations(all_facets, size):
            
            # Construction de la Condition K
            condition_k = SimplicialComplex()
            for facet in combo:
                condition_k.add_simplex(facet)

            # Évaluation géométrique
            u_complex = generate_u_complex(condition_k, t)
            solver = BacktrackingSolver(u_complex, k)
            
            # Utilisation de ton algorithme ultra-rapide
            stats = solver.solve_exhaustive(get_optimized_order(u_complex))

            if stats['OK'] > 0:
                # C'est soluble !
                maximal_conditions.append(combo)
                found_at_this_size = True
        
        # Dès qu'on trouve des solutions pour une taille donnée, ce sont les "maximales" !
        # Pas besoin de tester les tailles inférieures, on s'arrête.
        if found_at_this_size:
            print(f"\n✅ DÉCOUVERTE : Les conditions maximales contiennent {size} facettes !")
            break

    # 3. Exportation propre en JSON pour le dessin
    export_data = []
    for i, condition in enumerate(maximal_conditions):
        formatted_facets = []
        for facet in condition:
            # On transforme les tuples ('P0', 0) en listes ["P0", 0] pour le JSON
            formatted_facets.append([list(vertex) for vertex in facet])
        
        export_data.append({
            "condition_id": i + 1,
            "size": len(condition),
            "maximal_simplices": formatted_facets
        })

    os.makedirs('tests/outputs', exist_ok=True)
    filepath = 'tests/outputs/maximal_conditions_export.json'
    
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(export_data, f, indent=4)
    
    print(f"{len(maximal_conditions)} conditions maximales exportées dans : {filepath}")
    print("Prêt pour le module de dessin !")

if __name__ == "__main__":
    find_and_export_maximal_conditions()