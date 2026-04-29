# tests/U_gen_test.py
import sys, os

# Allow importing from the 'src' folder
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

from U_gen import generate_U

if __name__ == "__main__":
    print("=== TESTING U_gen.py (Uncertainty Complex Generation) ===")

    # 1. Provide a hardcoded pseudosphere (1 simplex of 3 processes)
    # This represents: Process A=0, B=2, C=3
    mock_pseudosphere = [
        frozenset([('A', 0), ('B', 2), ('C', 3)])
    ]
    
    # 2. Run the generator with t=1 (1 crash max)
    # We expect views of size >= 2
    n_processes = 3
    t_crashes = 1
    
    print(f"\nGenerating U for n={n_processes}, t={t_crashes}...")
    U_complex = generate_U(mock_pseudosphere, n_processes, t_crashes)
    
    # 3. Print the results
    print(f"Generated {len(U_complex)} facets. Expected: 3.")
    for idx, facet in enumerate(U_complex):
        print(f"  Facet {idx + 1}:")
        for view in facet:
            print(f"    -> {set(view)}")