import argparse
import time
import json
import os

# Importation de notre nouvelle architecture propre
from topology.pseudosphere import generate_full_pseudosphere
from topology.protocol_complex import generate_u_complex
from solvers.ordering import get_normal_order, get_optimized_order
from solvers.backtracking import BacktrackingSolver
from solvers.maximal_conditions import find_all_maximal_conditions
from tree.json_tree import build_derivation_tree, save_tree_to_json
from tree.drawer import draw_derivation_tree

def main():
    parser = argparse.ArgumentParser(description="Exploration Topologique - k-set Agreement (Stage)")
    
    # Modes d'exécution pour tes deux missions de stage
    parser.add_argument('--mode', choices=['compare', 'maximal'], required=True, 
                        help="compare: Compare Standard vs Optimisé (Mission 1) | maximal: Cherche les conditions maximales (Mission 2)")
    
    # Paramètres topologiques
    parser.add_argument('-n', type=int, default=2, help="Dimension topologique (Ex: n=2 -> 3 processus)")
    parser.add_argument('-t', type=int, default=1, help="Tolérance aux crashs (t)")
    parser.add_argument('-k', type=int, default=1, help="Niveau d'accord max (k)")
    parser.add_argument('-v', type=int, default=None, help="Nombre de valeurs (Par défaut: n+1)")
    
    args = parser.parse_args()

    # Configuration initiale
    processes = [f"P{i}" for i in range(args.n + 1)]
    num_values = args.v if args.v is not None else (args.n + 1)
    values = list(range(num_values))
    
    print("="*60)
    print(f" DÉMARRAGE DE L'EXPÉRIENCE - Mode : {args.mode.upper()}")
    print(f" Paramètres : {len(processes)} processus (n={args.n}), t={args.t}, k={args.k}")
    print(f" Valeurs possibles : {values}")
    print("="*60)

    # 1. Génération de la Pseudosphère (Base commune)
    print("\n[1] Construction de la pseudosphère initiale I...")
    pseudosphere = generate_full_pseudosphere(processes, values)
    print(f"    -> {len(pseudosphere)} facettes initiales générées.")

    # =========================================================================
    # MISSION 1 : Comparaison de la coloration (Normal vs Optimisé)
    # =========================================================================
    if args.mode == 'compare':
        print("\n[2] Construction du complexe d'incertitude U(t, n, Ps)...")
        u_complex = generate_u_complex(pseudosphere, args.t)
        
        print(f"    -> {len(u_complex)} simplexes maximaux dans U.")
        print(f"    -> {len(u_complex.get_vertices())} sommets (variables) uniques à colorier.")

        solver = BacktrackingSolver(u_complex, args.k)

        # --- Test 1 : Méthode Standard ---
        print("\n[3] Exécution de la méthode Standard (Ordre de base)...")
        standard_order = get_normal_order(u_complex)
        
        start_time = time.time()
        stats_std = solver.solve_exhaustive(standard_order)
        time_std = time.time() - start_time
        
# Vers la ligne 48 de main.py (Test Standard)
        print(f"    -> Temps  : {time_std:.4f} sec")
        print(f"    -> Stats  : OK = {stats_std['OK']} | Coupes (-1) = {stats_std['-1']} | Branches = {stats_std['total_Branches']}")

        # --- Test 2 : Méthode Optimisée ---
        print("\n[4] Exécution de la méthode Optimisée (Tri par dimension / Fail-first)...")
        optimized_order = get_optimized_order(u_complex)
        
        start_time = time.time()
        stats_opt = solver.solve_exhaustive(optimized_order)
        time_opt = time.time() - start_time
        
# Vers la ligne 56 de main.py (Test Optimisé)
        print(f"    -> Temps  : {time_opt:.4f} sec")
        print(f"    -> Stats  : OK = {stats_opt['OK']} | Coupes (-1) = {stats_opt['-1']} | Branches = {stats_opt['total_Branches']}")

        # --- Génération du Rapport JSON ---
        print("\n[5] Sauvegarde du rapport JSON...")
        report = {
            "experiment_info": {
                "mode": "compare",
                "parameters": {"n": args.n, "processes": len(processes), "t": args.t, "k": args.k, "values": values}
            },
            "geometry_metrics": {
                "pseudosphere_facets": len(pseudosphere),
                "U_complex_facets": len(u_complex),
                "variables_to_color": len(u_complex.get_vertices())
            },
            "results": {
                "standard_method": {
                    "time_seconds": round(time_std, 4),
                    "statistics": stats_std
                },
                "optimized_method": {
                    "time_seconds": round(time_opt, 4),
                    "statistics": stats_opt
                }
            },
            "conclusion": {
                "branches_saved": stats_std['-1'] - stats_opt['-1'],
                "time_saved_seconds": round(time_std - time_opt, 4)
            }
        }

        # Création du dossier d'export s'il n'existe pas
        os.makedirs("json_logs", exist_ok=True)
        filename = f"json_logs/compare_n{args.n}_t{args.t}_k{args.k}.json"
        
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=4)
            
        print(f" Terminé ! Rapport généré dans : {filename}")

        print("\n[6] Génération et dessin des arbres de dérivation...")
        os.makedirs("tree_outputs", exist_ok=True)
        # Arbre Standard
        print("    -> Arbre Standard en cours...")
        tree_std = build_derivation_tree(u_complex, args.k, standard_order)
        save_tree_to_json(tree_std, "tree_outputs/tree_standard.json")
        draw_derivation_tree(tree_std, standard_order, "tree_outputs/tree_standard")

        # Arbre Optimisé
        print("    -> Arbre Optimisé en cours...")
        tree_opt = build_derivation_tree(u_complex, args.k, optimized_order)
        save_tree_to_json(tree_opt, "tree_outputs/tree_optimized.json")
        draw_derivation_tree(tree_opt, optimized_order, "tree_outputs/tree_optimized")

    # =========================================================================
    # MISSION 2 : Recherche des Conditions Maximales
    # =========================================================================
    elif args.mode == 'maximal':
        print("\n[2] Lancement de la recherche de conditions maximales K...")
        start_time = time.time()
        
        maximal_conditions = find_all_maximal_conditions(pseudosphere, args.t, args.k)
        
        time_max = time.time() - start_time
        print(f"\n    -> Temps de recherche : {time_max:.4f} sec")
        print(f"    -> Nombre de conditions maximales trouvées : {len(maximal_conditions)}")

        # --- Génération du Rapport JSON ---
        report = {
            "experiment_info": {
                "mode": "maximal_conditions",
                "parameters": {"n": args.n, "t": args.t, "k": args.k}
            },
            "performance": {
                "time_seconds": round(time_max, 4),
                "total_conditions_found": len(maximal_conditions)
            },
            # On stocke la taille de chaque condition (nombre de simplexes)
            "maximal_conditions_sizes": [len(c) for c in maximal_conditions]
        }
        
        os.makedirs("json_logs", exist_ok=True)
        filename = f"json_logs/maximal_n{args.n}_t{args.t}_k{args.k}.json"
        
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=4)
            
        print(f" Terminé ! Rapport généré dans : {filename}")

if __name__ == "__main__":
    main()