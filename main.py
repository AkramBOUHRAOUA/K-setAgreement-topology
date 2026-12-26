import argparse
import itertools
import time
import json
import os

# Importation de notre nouvelle architecture propre
from topology.pseudosphere import generate_full_pseudosphere, pseudosphere_facets
from topology.protocol_complex import generate_u_complex
from solvers.ordering import get_normal_order, get_optimized_order
from solvers.backtracking import BacktrackingSolver
from solvers.fast_solver import (is_solvable, count_consensus_solutions, largest_condition,
                                 all_maximal_conditions)
from tree.json_tree import build_derivation_tree, save_tree_to_json
from tree.drawer import draw_derivation_tree

def main():
    parser = argparse.ArgumentParser(description="Exploration Topologique - k-set Agreement (Stage)")
    
    # Modes d'exécution pour tes deux missions de stage
    parser.add_argument('--mode', choices=['solve', 'compare', 'maximal', 'largest'], required=True, 
                        help="solve: Décide si l'instance est soluble (solveur rapide) | "
                             "compare: Compare Standard, Optimisé et solveur rapide (Mission 1) | "
                             "maximal: Liste toutes les conditions maximales (Mission 2) | "
                             "largest: Cherche une seule condition soluble de taille maximum")
    
    # Paramètres topologiques
    parser.add_argument('-n', type=int, default=2, help="Dimension topologique (Ex: n=2 -> 3 processus)")
    parser.add_argument('-t', type=int, default=1, help="Tolérance aux crashs (t)")
    parser.add_argument('-k', type=int, default=1, help="Niveau d'accord max (k)")
    parser.add_argument('-v', type=int, default=None, help="Nombre de valeurs (Par défaut: n+1)")
    
    parser.add_argument('--limit', type=int, default=100000,
                        help="maximal: arrête la liste après ce nombre de conditions (0 = sans limite)")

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
    if args.mode == 'compare':
        pseudosphere = generate_full_pseudosphere(processes, values)
    else:
        pseudosphere = pseudosphere_facets(processes, values)
    print(f"    -> {len(pseudosphere)} facettes initiales générées.")

    # =========================================================================
    # DÉCISION SEULE : solveur rapide
    # =========================================================================
    if args.mode == 'solve':
        print("\n[2] Décision avec le solveur rapide...")
        start_time = time.perf_counter()
        solvable = is_solvable(pseudosphere, args.t, args.k)
        elapsed = time.perf_counter() - start_time
        print(f"    -> {'SOLUBLE' if solvable else 'INSOLUBLE'} en {elapsed:.4f} sec")

    # =========================================================================
    # MISSION 1 : Comparaison de la coloration (Normal vs Optimisé)
    # =========================================================================
    elif args.mode == 'compare':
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

        # --- Test 3 : Solveur rapide (sans arbre de recherche pour k = 1) ---
        print("\n[4 bis] Exécution du solveur rapide...")
        start_time = time.perf_counter()
        fast_solvable = is_solvable(pseudosphere, args.t, args.k)
        time_fast = time.perf_counter() - start_time
        fast_stats = {"solvable": fast_solvable}
        if args.k == 1:
            fast_stats["OK"] = count_consensus_solutions(pseudosphere, args.t)
        print(f"    -> Temps  : {time_fast:.6f} sec")
        print(f"    -> Stats  : {fast_stats}")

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
                },
                "fast_solver": {
                    "time_seconds": round(time_fast, 6),
                    "statistics": fast_stats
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
    # MISSION 2 : Toutes les conditions maximales
    # =========================================================================
    elif args.mode == 'maximal':
        print("\n[2] Énumération de toutes les conditions maximales K...")
        start_time = time.perf_counter()
        # Une condition de plus que la limite : permet de savoir si la liste est complète
        found = list(itertools.islice(all_maximal_conditions(pseudosphere, args.t, args.k),
                                      args.limit + 1 if args.limit else None))
        elapsed = time.perf_counter() - start_time
        complete = not args.limit or len(found) <= args.limit
        if not complete:
            found = found[:args.limit]

        # Une facette s'écrit comme la suite des valeurs proposées par P0, P1, ..., Pn
        separator = "" if num_values <= 10 else ","
        conditions = [sorted(separator.join(str(val) for _, val in sorted(f)) for f in K) for K in found]
        conditions.sort(key=lambda c: (-len(c), c))
        sizes = {size: len(list(group)) for size, group in itertools.groupby(conditions, key=len)}

        print(f"    -> Temps : {elapsed:.4f} sec")
        if complete:
            print(f"    -> {len(conditions)} conditions maximales (liste complète)")
        else:
            print(f"    -> LISTE INCOMPLÈTE : arrêt après {args.limit} conditions (voir --limit)")
        for size, count in sizes.items():
            print(f"       {count} de taille {size} sur {len(pseudosphere)}")
        if len(conditions) <= 30:
            for condition in conditions:
                print(f"       {len(condition)} : {' '.join(condition)}")

        os.makedirs("json_logs", exist_ok=True)
        filename = f"json_logs/all_maximal_n{args.n}_t{args.t}_k{args.k}_v{num_values}.json"
        header = {
            "parameters": {"n": args.n, "t": args.t, "k": args.k, "values": values},
            "pseudosphere_facets": len(pseudosphere),
            "complete": complete,
            "count": len(conditions),
            "count_by_size": sizes
        }
        with open(filename, "w", encoding="utf-8") as f:
            # Une condition par ligne, pour que le fichier reste lisible
            f.write(json.dumps(header, indent=4)[:-2] + ',\n    "maximal_conditions": [\n')
            f.write(",\n".join("        " + json.dumps(c) for c in conditions))
            f.write("\n    ]\n}\n")
        print(f" Terminé ! Liste écrite dans : {filename}")

    # =========================================================================
    # Une seule condition de taille maximum
    # =========================================================================
    elif args.mode == 'largest':
        print("\n[2] Recherche d'une plus grande condition soluble K...")
        start_time = time.time()
        
        largest = largest_condition(pseudosphere, args.t, args.k)
        
        time_max = time.time() - start_time
        print(f"\n    -> Temps de recherche : {time_max:.4f} sec")
        print(f"    -> Taille maximum : {len(largest)} facettes sur {len(pseudosphere)}")

        # --- Génération du Rapport JSON ---
        report = {
            "experiment_info": {
                "mode": "largest_condition",
                "parameters": {"n": args.n, "t": args.t, "k": args.k, "values": values}
            },
            "performance": {
                "time_seconds": round(time_max, 4)
            },
            "pseudosphere_facets": len(pseudosphere),
            "largest_condition_size": len(largest),
            # Chaque facette = la valeur proposée par P0, P1, ..., Pn
            "largest_condition": sorted([val for _, val in sorted(f)] for f in largest)
        }
        
        os.makedirs("json_logs", exist_ok=True)
        filename = f"json_logs/largest_n{args.n}_t{args.t}_k{args.k}_v{num_values}.json"
        
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=4)
            
        print(f" Terminé ! Rapport généré dans : {filename}")

if __name__ == "__main__":
    main()