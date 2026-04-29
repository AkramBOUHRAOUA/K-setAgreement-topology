# tests/pipeline_test.py
import sys, os
import json

# Allow importing from the 'src' folder
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

from S_gen import generate_custom_subcomplex
from U_gen import generate_U
from tree_gen import build_derivation_tree

def get_sorted_vertices(complex_U):
    """
    Helper function to extract all unique vertices from U and sort them by size.
    Sorting helps the tree evaluate smaller views first.
    """
    vertices = list(set(vertex for facet in complex_U for vertex in facet))
    vertices.sort(key=len)
    return vertices

if __name__ == "__main__":
    
    print("=========================================================")
    print(" TEST: DOUBLE SIMPLEX (3 Processes, t=1, 2-Set Agreement)")
    print("=========================================================")
    
    # 1. Generate the subcomplex Ps (Condition K)
    processes = ['A', 'B', 'C']
    allowed_values = [[0, 1], 2, 3] # A can be 0 or 1, B is 2, C is 3
    
    pseudosphere = generate_custom_subcomplex(processes, allowed_values)
    print(f"1. Pseudosphere generated ({len(pseudosphere)} maximal simplexes).")

    # 2. Generate the Uncertainty Complex U
    U_complex = generate_U(pseudosphere, n=3, t=1)
    print(f"2. Uncertainty Complex U generated ({len(U_complex)} facets).")
    
    # 3. Extract variables for the CSP solver
    vertices = get_sorted_vertices(U_complex)
    
    # 4. Build the derivation tree (k=2)
    print("\n3. Building Derivation Tree (k=2)...")
    tree = build_derivation_tree(vertices, U_complex, k=2)
    
    # Print the result cleanly in JSON format
    print("\n[ Final Derivation Tree ]")
    print(json.dumps(tree, indent=4, ensure_ascii=False))