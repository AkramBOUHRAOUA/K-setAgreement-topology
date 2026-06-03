# tests/benchmark_graph.py
import time
import os
import matplotlib.pyplot as plt
import sys

# Ajout du chemin parent pour importer les modules de ton projet
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from topology.pseudosphere import generate_full_pseudosphere
from topology.protocol_complex import generate_u_complex
from solvers.ordering import get_normal_order, get_optimized_order
from solvers.backtracking import BacktrackingSolver
from tests.true_brute_force import TrueBruteForceSolver

def run_benchmark():
    # PARAMÈTRES RÉDUITS (n=1) sinon la vraie force brute prend des années
    n = 1
    t = 1
    k = 1
    processes = ['P0', 'P1']
    values = [0, 1]

    print(f"Génération de la topologie pour n={n}, t={t}, k={k}...")
    pseudosphere = generate_full_pseudosphere(processes, values)
    u_complex = generate_u_complex(pseudosphere, t)
    
    print(f"Sommets à colorier : {len(u_complex.get_vertices())}\n")

    results = {}

    # 1. Vraie Force Brute (Aucun élagage)
    print("Exécution : Vraie Force Brute...")
    solver_bf = TrueBruteForceSolver(u_complex, k)
    start = time.time()
    stats_bf = solver_bf.solve(get_normal_order(u_complex))
    time_bf = time.time() - start
    results['Force Brute'] = {'time': time_bf, 'branches': stats_bf['total_Branches']}

    # 2. Méthode Standard (Élagage tardif)
    print("Exécution : Backtracking Standard...")
    solver_std = BacktrackingSolver(u_complex, k)
    start = time.time()
    stats_std = solver_std.solve_exhaustive(get_normal_order(u_complex))
    time_std = time.time() - start
    results['Standard'] = {'time': time_std, 'branches': stats_std['total_Branches']}

    # 3. Méthode Optimisée (Élagage immédiat par facette)
    print("Exécution : Backtracking Optimisé...")
    solver_opt = BacktrackingSolver(u_complex, k)
    start = time.time()
    stats_opt = solver_opt.solve_exhaustive(get_optimized_order(u_complex))
    time_opt = time.time() - start
    results['Optimisée'] = {'time': time_opt, 'branches': stats_opt['total_Branches']}

    # --- GÉNÉRATION DES GRAPHIQUES ---
    print("\nGénération des graphiques de comparaison...")
    draw_charts(results)

def draw_charts(results):
    labels = list(results.keys())
    branches = [results[label]['branches'] for label in labels]
    times = [results[label]['time'] for label in labels]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 6))

    # Graphe 1 : Nombre de Branches
    ax1.bar(labels, branches, color=['red', 'orange', 'green'])
    ax1.set_title('Espace de Recherche Exploré\n(Nombre de branches)', fontweight='bold')
    ax1.set_ylabel('Branches explorées')
    # On utilise une échelle logarithmique car la différence est colossale
    ax1.set_yscale('log') 
    
    # Ajout des valeurs au-dessus des barres
    for i, v in enumerate(branches):
        ax1.text(i, v, str(v), ha='center', va='bottom', fontweight='bold')

    # Graphe 2 : Temps d'exécution
    ax2.bar(labels, times, color=['red', 'orange', 'green'])
    ax2.set_title("Temps d'exécution", fontweight='bold')
    ax2.set_ylabel('Temps (secondes)')
    
    for i, v in enumerate(times):
        ax2.text(i, v, f"{v:.5f}s", ha='center', va='bottom', fontweight='bold')

    plt.suptitle("Impact de l'Optimisation Topologique sur le k-set Agreement", fontsize=16)
    plt.tight_layout()
    
    os.makedirs('tests/outputs', exist_ok=True)
    plt.savefig('tests/outputs/benchmark_comparison.png')
    print("Graphique sauvegardé dans : tests/outputs/benchmark_comparison.png")
    
if __name__ == "__main__":
    run_benchmark()