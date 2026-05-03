import time
import itertools
import json
import os

from src.S_gen import generate_full_pseudosphere
from src.U_gen import generate_U
from src.solver import search_simplicial_map, get_all_vertices
from src.tree_gen import get_domain

def format_facet(facet):
    """Formate une facette pour un affichage lisible."""
    elements = [f"('{proc}', {val})" for proc, val in facet]
    return "{" + ", ".join(elements) + "}"

def run_exhaustive(processes, values, t, k, max_time_sec=120):
    num_procs = len(processes)
    n = num_procs - 1  # Dimension topologique

    print(f"=== Exploration Déterministe Exhaustive (Timeout: {max_time_sec}s) ===")
    print(f"Paramètres : {num_procs} processus (dimension n={n}), t={t}, k={k}")
    
    start_time = time.time()
    base_pseudosphere = generate_full_pseudosphere(values, processes)
    facets = list(base_pseudosphere)
    total_facets = len(facets)
    
    interesting_conditions = []
    os.makedirs("json_logs/deterministic_runs", exist_ok=True)
    
    # Parcours ordonné : on retire 1 facette, puis 2, etc.
    # On commence par les plus grands sous-complexes (les plus proches de Ps(I))
    for num_removed in range(1, total_facets):
        print(f"\n[+] Test des conditions avec {num_removed} facette(s) retirée(s)...")
        
        for removed_combo in itertools.combinations(facets, num_removed):
            # Coupe-circuit temporel
            if time.time() - start_time > max_time_sec:
                print(f"\n[!] Timeout de {max_time_sec}s atteint. Arrêt de l'exploration.")
                return interesting_conditions
                
            # Création de la condition K en filtrant les facettes retirées
            condition_K = [f for f in facets if f not in removed_combo]
            
            U_complex = generate_U(condition_K, num_procs, t)
            if not U_complex:
                continue
                
            # Préparation des sommets (Heuristique MRV)
            vertices = get_all_vertices(U_complex)
            vertices.sort(key=lambda v: len(get_domain(v)))
            
            # Recherche de l'application simpliciale
            stats = search_simplicial_map(vertices, U_complex, k)
            
            ok_count = stats.get('OK', 0)
            minus_one_count = stats.get('-1', 0)
            
            # Frontière de calculabilité
            if ok_count >= 1 and minus_one_count >= 1:
                print(f"  -> BINGO! (Maximal possible) | OK: {ok_count} | -1: {minus_one_count}")
                
                result = {
                    "n": n, "t": t, "k": k,
                    "removed_facets_count": num_removed,
                    "removed_facets": [format_facet(f) for f in removed_combo],
                    "condition_facets": [format_facet(f) for f in condition_K],
                    "stats": {
                        "OK": ok_count,
                        "-1": minus_one_count
                    }
                }
                interesting_conditions.append(result)

    # Export final
    if interesting_conditions:
        filename = f"json_logs/deterministic_runs/exhaustive_bingos_n{n}_t{t}_k{k}.json"
        with open(filename, "w") as f:
            json.dump(interesting_conditions, f, indent=4)
        print(f"\n[+] Terminé. {len(interesting_conditions)} conditions sauvegardées dans {filename}")
    else:
        print("\n[-] Aucun cas BINGO trouvé dans le temps imparti.")

    return interesting_conditions