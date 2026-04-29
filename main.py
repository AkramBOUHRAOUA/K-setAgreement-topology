# main.py
import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), 'src')))

from S_gen import generate_custom_subcomplex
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
    vals = [[0, 1], 2, 3]
    t, k = 1, 2

    # --- GENERATION ---
    ps = generate_custom_subcomplex(procs, vals)
    u = generate_U(ps, len(procs), t)
    sorted_v = get_sorted_vertices(u)
    
    # Pre-format vertex names for the legend
    v_names = [str(set(v)).replace('frozenset', '') for v in sorted_v]

    # --- SOLVE ---
    tree = build_derivation_tree(sorted_v, u, k)

    # --- EXPORT JSON ---
    save_tree_as_json(tree, folder_name="json_logs", filename="experiment_1")

    # --- DRAW PNG ---
    draw_derivation_tree(tree, v_names, filename="Tree_Diagram")

if __name__ == "__main__":
    main()