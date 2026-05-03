# main.py
import sys, os
import json  # N'oublie pas cet import pour le streaming !

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), 'src')))

from S_gen import *
from U_gen import generate_U
from tree_gen import build_derivation_tree
from src.json_exporter import save_tree_as_json
from graph.tree_drawer import draw_derivation_tree

def get_sorted_vertices(complex_U):
    vertices = list(set(v for f in complex_U for v in f))
    vertices.sort(key=len)
    return vertices

def main():
    # --- CONFIG ---
    procs = ['A', 'B', 'C']
    vals = [[0,1], [0,1], [0,1]]
    t, k = 1, 1


    pros = ['A', 'B', 'C']
    values = [[0, 1], [0, 1], [0, 1]]

    # --- GENERATION ---
    print("[*] Generating Pseudosphere...")
    ps = generate_custom_subcomplex(procs, vals) 
    # Pour tester un petit cas, décommente la ligne ci-dessous :
    # ps = generate_custom_subcomplex(procs, [[0, 1], 2, 3]) 
    
    print("[*] Generating U Complex...")
    u = generate_U(ps, len(procs), t)
    sorted_v = get_sorted_vertices(u)
    
    print(f"[*] Variables to assign: {len(sorted_v)}")
    display_complex(ps)  # Affiche le complexe U pour vérification visuelle

#    # --- CHOIX DU MODE SELON LA TAILLE DU COMPLEXE ---
#    if len(sorted_v) > 15:
#        print("\n[*] Complex is too large. Using STREAMING mode to save RAM...")
#        
#        # Sécurité : Créer le dossier s'il n'existe pas
#        if not os.path.exists("json_logs"):
#            os.makedirs("json_logs")
#            
#        # On utilise l'extension .jsonl (JSON Lines), parfaite pour les gros volumes
#        with open("json_logs/big_experiment.jsonl", "w", encoding="utf-8") as f:
#            # Le générateur crache les chemins un par un, sans saturer la RAM !
#            for path_result in stream_all_paths(sorted_v, u, k):
#                # On écrit la ligne directement sur le disque dur
#                f.write(json.dumps(path_result, ensure_ascii=False) + "\n")
#                
#        print("[+] Streaming export complete! Check 'json_logs/big_experiment.jsonl'")
#        print("[-] Skipping exhaustive tree and PNG drawing (tree too large).")
#        
#    else:
    print("\n[*] Complex is small. Building exhaustive tree in memory...")
    # Cette fonction ne s'exécute QUE si le complexe est petit
    tree = build_derivation_tree(sorted_v, u, k)

    print("[*] Exporting to standard JSON...")
    save_tree_as_json(tree, folder_name="json_logs", filename="experiment_small")
#
    print("[*] Drawing PNG...")
    v_names = [str(set(v)).replace('frozenset', '') for v in sorted_v]
    draw_derivation_tree(tree, v_names, filename="Tree_Diagram")
#
if __name__ == "__main__":
    main()