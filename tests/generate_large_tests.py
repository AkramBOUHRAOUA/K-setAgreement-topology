# tests/generate_large_tests.py
import json
import random
import time
import sys
import os

# Ajout du chemin parent pour importer tes modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from topology.pseudosphere import generate_full_pseudosphere
from topology.protocol_complex import generate_u_complex
from solvers.ordering import get_optimized_order
from solvers.backtracking import BacktrackingSolver

def generate_stress_tests(output_filename="large_test_data.json"):
    print("="*60)
    print("🧬 GÉNÉRATEUR DE CONDITIONS K COMPLEXES (STRESS-TESTS)")
    print("="*60)
    
    # Paramètres de base
    n = 2
    t = 1
    k = 1
    processes = ['P0', 'P1', 'P2']
    values = [0, 1, 2]
    
    print("1. Génération de la Pseudosphère complète...")
    ps = generate_full_pseudosphere(processes, values)
    all_facets = list(ps.maximal_simplices)
    
    # On va générer des tests pour des tailles allant de 5 à 9 simplexes initiaux.
    # (À 9 simplexes, la Vraie Force Brute mettra environ 30 à 60 secondes).
    target_sizes = [5, 6, 7, 8, 9]
    tests_per_size = 3  # On veut 3 exemples par taille
    
    large_tests = []
    trial_counter = 200 # On commence à 200 pour ne pas confondre avec tes anciens tests
    
    print("\n2. Recherche de configurations valides (OK >= 1 et Coupes >= 1)...")
    
    for size in target_sizes:
        found = 0
        attempts = 0
        print(f"\n--- Recherche pour K de taille {size} ---")
        
        while found < tests_per_size:
            attempts += 1
            # Piocher des facettes au hasard
            sample = random.sample(all_facets, size)
            
            # Construire la géométrie
            from core.simplicial_complex import SimplicialComplex
            condition_k = SimplicialComplex(sample)
            u_complex = generate_u_complex(condition_k, t)
            
            # On utilise l'algorithme OPTIMISÉ pour calculer les stats en un éclair
            solver = BacktrackingSolver(u_complex, k)
            stats = solver.solve_exhaustive(get_optimized_order(u_complex))
            
            # Condition du sujet : Au moins 1 succès et au moins 1 coupe
            if stats['OK'] >= 1 and stats['-1'] >= 1:
                trial_counter += 1
                found += 1
                
                # On formate pour ton JSON
                test_case = {
                    "trial_number": trial_counter,
                    "n": n,
                    "t": t,
                    "k": k,
                    "kept_facets_count": size,
                    "condition_facets": [str(set(f)) for f in sample],
                    "stats": stats
                }
                large_tests.append(test_case)
                print(f"  [+] Trouvé ! (Essai #{attempts}) -> OK: {stats['OK']} | Coupes: {stats['-1']} | Sommets dans U: {len(u_complex.get_vertices())}")
                
                # Si on dépasse 25 sommets, la Force Brute va commencer à beaucoup transpirer !
                if len(u_complex.get_vertices()) >= 25:
                    print("      ⚠️ Attention : Ce test fera chauffer la Vraie Force Brute ! 🔥")

    # 3. Sauvegarde
    filepath = os.path.join(os.path.dirname(__file__), output_filename)
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(large_tests, f, indent=4)
        
    print("\n" + "="*60)
    print(f"✅ Terminé ! {len(large_tests)} tests massifs sauvegardés dans '{filepath}'.")
    print("Tu peux maintenant lancer : python3 tests/run_custom_tests.py")
    print("="*60)

if __name__ == "__main__":
    generate_stress_tests()