# tests/run_4way_benchmark.py
import time
import os
import sys
import json
import matplotlib.pyplot as plt
from collections import defaultdict

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.simplex import Simplex
from core.simplicial_complex import SimplicialComplex
from topology.protocol_complex import generate_u_complex
from solvers.ordering import get_normal_order, get_smallest_domain_order, get_simplex_first_order, get_optimized_order
from solvers.backtracking import BacktrackingSolver

def parse_complex_from_json(maximal_simplices_data):
    """Reconstruit un SimplicialComplex à partir des données JSON"""
    comp = SimplicialComplex()
    for simplex_data in maximal_simplices_data:
        vertices = [tuple(v) for v in simplex_data]
        comp.add_simplex(Simplex(vertices))
    return comp

def run_4way_benchmark(json_filepath):
    print("="*70)
    print("BENCHMARK 4 MÉTHODES SUR COMPLEXES JSON (SÉPARÉS)")
    print("="*70)
    
    with open(json_filepath, 'r', encoding='utf-8') as f:
        test_cases = json.load(f)

    MAX_BRANCHES = 1000000 
    
    # Structure pour séparer les données en deux catégories
    data = {
        'Pseudospheres': {'names': [], 'time': defaultdict(list), 'branch': defaultdict(list)},
        'Random': {'names': [], 'time': defaultdict(list), 'branch': defaultdict(list)}
    }

    for case in test_cases:
        name = case["name"]
        t = case["t"]
        k = case["k"]
        
        # Déterminer la catégorie du test
        category = 'Pseudospheres' if 'Pseudosphere' in name else 'Random'
        data[category]['names'].append(name)
        
        print(f"\n--- Test : {name} ---")
        
        initial_complex = parse_complex_from_json(case["maximal_simplices"])
        u_complex = generate_u_complex(initial_complex, t)
        print(f"Sommets dans U à colorier : {len(u_complex.get_vertices())}")
        
        methods = {
            'Naïf': get_normal_order(u_complex),
            'Smallest-Domain Global': get_smallest_domain_order(u_complex),
            'Simplex-First': get_simplex_first_order(u_complex),
            'Optimisé (Les deux)': get_optimized_order(u_complex)
        }
        
        for method_name, order in methods.items():
            solver = BacktrackingSolver(u_complex, k)
            start = time.time()
            
            stats = solver.solve_exhaustive(order, max_branches=MAX_BRANCHES)
            elapsed = time.time() - start
            
            branches = stats['total_Branches']
            data[category]['time'][method_name].append(elapsed)
            data[category]['branch'][method_name].append(branches)
            
            lim_text = " ⚠️ (LIMITE)" if stats.get('limit_reached') else ""
            print(f"{method_name:.<25} : {branches:8d} branches | {elapsed:.4f}s {lim_text}")

    print("\nGénération des graphiques séparés...")
    
    # Générer le graphique des Pseudosphères
    if data['Pseudospheres']['names']:
        draw_category_charts(
            "Pseudosphères", 
            data['Pseudospheres'], 
            'tests/outputs/benchmark_pseudospheres.png'
        )
        
    # Générer le graphique des Complexes Aléatoires
    if data['Random']['names']:
        draw_category_charts(
            "Complexes Aléatoires", 
            data['Random'], 
            'tests/outputs/benchmark_random_complexes.png'
        )

def draw_category_charts(title_category, category_data, save_path):
    names = category_data['names']
    results_time = category_data['time']
    results_branch = category_data['branch']
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
    
    colors = {
        'Naïf': 'red', 
        'Smallest-Domain Global': 'purple', 
        'Simplex-First': 'orange', 
        'Optimisé (Les deux)': 'green'
    }
    markers = {'Naïf': 'o', 'Smallest-Domain Global': 'v', 'Simplex-First': 's', 'Optimisé (Les deux)': '^'}
    
    x_positions = range(len(names))
    
    # Graphe 1 : Nombre de branches
    for name in results_branch.keys():
        if results_branch[name]: # Vérifier qu'il y a des données
            ax1.plot(x_positions, results_branch[name], marker=markers[name], color=colors[name], label=name, linewidth=2)
        
    ax1.set_title('Espace de Recherche Exploré', fontweight='bold')
    ax1.set_xticks(x_positions)
    ax1.set_xticklabels(names, rotation=15, ha='center')
    ax1.set_ylabel('Nombre de Branches')
    ax1.set_yscale('log')
    ax1.grid(True, which="both", ls="--", alpha=0.5)
    ax1.legend()

    # Graphe 2 : Temps d'exécution
    for name in results_time.keys():
        if results_time[name]:
            ax2.plot(x_positions, results_time[name], marker=markers[name], color=colors[name], label=name, linewidth=2)
        
    ax2.set_title("Temps d'exécution", fontweight='bold')
    ax2.set_xticks(x_positions)
    ax2.set_xticklabels(names, rotation=15, ha='center')
    ax2.set_ylabel('Temps (secondes)')
    ax2.set_yscale('log')
    ax2.grid(True, which="both", ls="--", alpha=0.5)
    ax2.legend()

    plt.suptitle(f"Évaluation des heuristiques sur {title_category} (Limite: 500k)", fontsize=16)
    plt.tight_layout()
    
    os.makedirs('tests/outputs', exist_ok=True)
    plt.savefig(save_path)
    print(f"Graphique sauvegardé dans : {save_path}")
    plt.close() # Libérer la mémoire après avoir dessiné

if __name__ == "__main__":
    json_file = 'tests/benchmark_complexes.json'
    if os.path.exists(json_file):
        run_4way_benchmark(json_file)
    else:
        print(f"Fichier {json_file} introuvable. Lancez d'abord generate_complexes.py !")