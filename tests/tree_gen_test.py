# tests/tree_gen_test.py
import sys, os
import json

# Allow importing from the 'src' folder
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

from tree_gen import build_derivation_tree

if __name__ == "__main__":
    print("=== TESTING tree_gen.py (CSP Solver) ===")

    # 1. Create a fake, tiny U complex manually
    # View 1: A sees 0. View 2: A sees 0 and B sees 1.
    v_small = frozenset([('A', 0)])
    v_large = frozenset([('A', 0), ('B', 1)])
    
    # One facet representing the inclusion: v_small is subset of v_large
    mock_facets_U = [
        frozenset([v_small, v_large])
    ]
    
    # The list of variables to assign
    mock_vertices = [v_small, v_large]

    # 2. Test the tree generator for Consensus (k=1)
    # We expect a conflict because A must pick 0, but the large view can pick 0 or 1.
    # If the large view picks 1, the facet will have {0, 1}, which exceeds k=1.
    print("\n--- Test 1: Consensus (k=1) ---")
    tree_k1 = build_derivation_tree(mock_vertices, mock_facets_U, k=1)
    print(json.dumps(tree_k1, indent=4, ensure_ascii=False))

    # 3. Test the tree generator for 2-Set Agreement (k=2)
    # We expect "OK" everywhere because the facet only has 2 vertices, 
    # so it can never exceed 2 distinct values!
    print("\n--- Test 2: 2-Set Agreement (k=2) ---")
    tree_k2 = build_derivation_tree(mock_vertices, mock_facets_U, k=2)
    print(json.dumps(tree_k2, indent=4, ensure_ascii=False))