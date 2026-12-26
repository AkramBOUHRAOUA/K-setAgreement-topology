# tests/run_custom_tests.py
import json
import ast
import time
import sys
import os
import matplotlib.pyplot as plt
from collections import defaultdict

# Ajout du chemin parent pour importer les modules de ton projet
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.simplex import Simplex
from core.simplicial_complex import SimplicialComplex
from topology.protocol_complex import generate_u_complex
from solvers.ordering import get_normal_order, get_optimized_order
from solvers.backtracking import BacktrackingSolver
from solvers.fast_solver import count_consensus_solutions
from tests.true_brute_force import TrueBruteForceSolver

def parse_condition(facets_str_list):
    """Transforme la liste de chaînes de caractères du JSON en un vrai SimplicialComplex."""
    complex_k = SimplicialComplex()
    for f_str in facets_str_list:
        parsed_set = ast.literal_eval(f_str)
        complex_k.add_simplex(Simplex(parsed_set))
    return complex_k

def run_tests_and_benchmark(json_filepath):
    print("="*70)
    print("LANCEMENT DU BENCHMARK COMPLET SUR LES CONDITIONS K")
    print("="*70)
    
    with open(json_filepath, 'r', encoding='utf-8') as f:
        test_cases = json.load(f)
        
    print(f"[{len(test_cases)} tests chargés depuis {json_filepath}]\n")
    
    # Dictionnaire pour grouper les temps par taille de complexe
    # Structure : { taille: {'bf': [temps...], 'std': [temps...], 'opt': [temps...]} }
    times_by_size = defaultdict(lambda: {'bf': [], 'std': [], 'opt': [], 'fast': []})

    total_passed = 0

    for test in test_cases:
        trial_id = test['trial_number']
        t = test['t']
        k = test['k']
        size = test['kept_facets_count']
        expected_stats = test['stats']
        
        # 1. Reconstruction géométrique
        condition_k = parse_condition(test['condition_facets'])
        u_complex = generate_u_complex(condition_k, t)
        
        print(f"Test #{trial_id:03d} | Taille K: {size} simplexes | Sommets dans U: {len(u_complex.get_vertices())}")
        
        # --- A. VRAIE FORCE BRUTE ---
        # (Attention : l'algorithme génère tout l'arbre, ça peut prendre 1 à 2 secondes par test)
        solver_bf = TrueBruteForceSolver(u_complex, k)
        start = time.time()
        solver_bf.solve(get_normal_order(u_complex))
        t_bf = time.time() - start
        times_by_size[size]['bf'].append(t_bf)

        # --- B. BACKTRACKING STANDARD ---
        solver_std = BacktrackingSolver(u_complex, k)
        start = time.time()
        solver_std.solve_exhaustive(get_normal_order(u_complex))
        t_std = time.time() - start
        times_by_size[size]['std'].append(t_std)

        # --- C. BACKTRACKING OPTIMISÉ (Ton algo) ---
        solver_opt = BacktrackingSolver(u_complex, k)
        start = time.time()
        actual_stats = solver_opt.solve_exhaustive(get_optimized_order(u_complex))
        t_opt = time.time() - start
        times_by_size[size]['opt'].append(t_opt)
        
        # --- D. SOLVEUR RAPIDE (k = 1 : comptage par composantes connexes) ---
        start = time.perf_counter()
        fast_ok = count_consensus_solutions(condition_k, t) if k == 1 else None
        if k == 1:
            times_by_size[size]['fast'].append(time.perf_counter() - start)

        # --- VÉRIFICATION DE LA VÉRACITÉ ---
        ok_match = actual_stats['OK'] == expected_stats['OK'] and fast_ok in (None, expected_stats['OK'])
        if ok_match:
            total_passed += 1
            print(f"   Succès | Temps : BF={t_bf:.4f}s | STD={t_std:.4f}s | OPT={t_opt:.4f}s")
        else:
            print(f"   Échec mathématique | Attendu OK={expected_stats['OK']} | Obtenu OK={actual_stats['OK']}")

    print("\n" + "="*70)
    print(f"BILAN DES TESTS : {total_passed} / {len(test_cases)} réussis de manière identique.")
    print("Génération du graphique de complexité temporelle...")
    
    generate_graph(times_by_size)

def generate_graph(times_by_size):
    """Calcule les moyennes et dessine le graphique avec Matplotlib."""
    # On trie les tailles de complexes existantes (1, 2, 3, 4...)
    sizes = sorted(times_by_size.keys())
    
    # Calcul des moyennes pour chaque taille et chaque algo
    avg_bf = [sum(times_by_size[s]['bf']) / len(times_by_size[s]['bf']) for s in sizes]
    avg_std = [sum(times_by_size[s]['std']) / len(times_by_size[s]['std']) for s in sizes]
    avg_opt = [sum(times_by_size[s]['opt']) / len(times_by_size[s]['opt']) for s in sizes]
    
    # Création de la figure
    plt.figure(figsize=(10, 6))
    
    plt.plot(sizes, avg_bf, marker='o', label='Vraie Force Brute (Sans élagage)', color='red', linewidth=2)
    plt.plot(sizes, avg_std, marker='s', label='Méthode Standard (Élagage aléatoire)', color='orange', linewidth=2)
    plt.plot(sizes, avg_opt, marker='^', label='Méthode Optimisée (Élagage topologique)', color='green', linewidth=2)
    
    if all(times_by_size[s]['fast'] for s in sizes):
        avg_fast = [sum(times_by_size[s]['fast']) / len(times_by_size[s]['fast']) for s in sizes]
        plt.plot(sizes, avg_fast, marker='D', label='Solveur rapide (Composantes connexes)', color='#257de0', linewidth=2)
    
    # Personnalisation du graphique
    plt.xlabel('Taille du complexe initial (Nombre de facettes de K)', fontsize=12)
    plt.ylabel('Temps d\'exécution moyen (Secondes)', fontsize=12)
    plt.title('Temps de résolution du k-set agreement selon la taille du complexe (n=2, t=1, k=1)', fontsize=14, fontweight='bold')
    
    # On force l'axe X à n'afficher que des entiers (1, 2, 3, 4)
    plt.xticks(sizes)
    
    # UTILISATION DE L'ÉCHELLE LOGARITHMIQUE (Crucial pour voir la différence !)
    plt.yscale('log')
    plt.grid(True, which="both", ls="--", alpha=0.5)
    plt.legend(fontsize=11)
    
    # Sauvegarde
    os.makedirs('tests/outputs', exist_ok=True)
    graph_path = 'tests/outputs/complexity_graph.png'
    plt.tight_layout()
    plt.savefig(graph_path)
    
    print(f"Graphique généré avec succès dans : {graph_path}")
    print("="*70)

if __name__ == "__main__":
    filepath = os.path.join(os.path.dirname(__file__), 'large_test_data.json')
    if os.path.exists(filepath):
        run_tests_and_benchmark(filepath)
    else:
        print(f"Erreur : Le fichier {filepath} est introuvable.")