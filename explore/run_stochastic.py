import time
import random
import json
import os

from src.S_gen import generate_full_pseudosphere
from src.U_gen import generate_U
from src.solver import search_simplicial_map, get_all_vertices
from src.tree_gen import get_domain

def format_facet(facet):
    """
    Formate une facette pour correspondre exactement à l'affichage souhaité.
    Ex: frozenset({('B', 1), ('A', 1), ('C', 0)}) -> "{('B', 1), ('C', 0), ('A', 1)}"
    """
    elements = [f"('{proc}', {val})" for proc, val in facet]
    return "{" + ", ".join(elements) + "}"

def generate_random_condition(base_pseudosphere):
    """Sélectionne un nombre aléatoire de facettes pour former une Condition K."""
    total_facets = len(base_pseudosphere)
    num_to_keep = random.randint(1, total_facets - 1)
    return random.sample(base_pseudosphere, num_to_keep)

def run_monte_carlo(processes, values, t, k, max_trials=1000, max_time_sec=120):
    # CORRECTION TOPOLOGIQUE : n est la dimension (nombre de processus - 1)
    num_procs = len(processes)
    n = num_procs - 1 

    print(f"=== Exploration Aléatoire (Timeout: {max_time_sec}s | Essais max: {max_trials}) ===")
    print(f"Paramètres : {num_procs} processus (dimension n={n}), t={t}, k={k}")
    
    start_time = time.time()
    base_pseudosphere = generate_full_pseudosphere(values, processes)
    
    # LA LISTE GLOBALE QUI VA TOUT CONTENIR
    interesting_conditions = []
    
    os.makedirs("json_logs/stochastic_runs", exist_ok=True)
    
    for trial in range(1, max_trials + 1):
        # Coupe-circuit temporel
        if time.time() - start_time > max_time_sec:
            print(f"\n[!] Timeout de {max_time_sec}s atteint. Arrêt de l'exploration.")
            break
            
        condition_K = generate_random_condition(base_pseudosphere)
        
        # /!\ On passe num_procs (3) pour ne pas casser ta logique dans U_gen.py
        U_complex = generate_U(condition_K, num_procs, t) 
        if not U_complex: 
            continue
            
        # Préparation des sommets (Heuristique MRV)
        vertices = get_all_vertices(U_complex)
        vertices.sort(key=lambda v: len(get_domain(v)))
        
        stats = search_simplicial_map(vertices, U_complex, k)
        
        ok_count = stats.get('OK', 0)
        minus_one_count = stats.get('-1', 0)
        
        # Si on est sur la frontière de calculabilité
        if ok_count >= 1 and minus_one_count >= 1:
            print(f"  [{trial}/{max_trials}] BINGO! | OK: {ok_count} | -1: {minus_one_count} | Taille K: {len(condition_K)}")
            
            # On construit l'objet exactement comme tu l'as demandé
            result = {
                "trial_number": trial,
                "n": n, # Affichera 2 pour 3 processus
                "t": t,
                "k": k,
                "kept_facets_count": len(condition_K),
                "condition_facets": [format_facet(f) for f in condition_K],
                "stats": {
                    "OK": ok_count,
                    "-1": minus_one_count
                }
            }
            # On ajoute le résultat à notre liste au lieu de l'écrire tout de suite
            interesting_conditions.append(result)

    # === EXPORT FINAL ===
    # On écrit toute la liste d'un seul coup à la fin de la boucle
    if interesting_conditions:
        filename = f"json_logs/stochastic_runs/all_bingos_n{n}_t{t}_k{k}.json"
        with open(filename, "w") as f:
            json.dump(interesting_conditions, f, indent=4)
        print(f"\n[+] Terminé. {len(interesting_conditions)} conditions sauvegardées dans {filename}")
    else:
        print("\n[-] Aucun cas BINGO trouvé dans le temps imparti.")

    return interesting_conditions