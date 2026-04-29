# tests/S_gen_test.py
import sys, os

# Allow importing from the 'src' folder
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

from S_gen import generate_full_pseudosphere, generate_custom_subcomplex

if __name__ == "__main__":
    print("=== TESTING S_gen.py (Pseudosphere Generation) ===")

    # Test 1: Full Pseudosphere
    print("\n--- Test 1: Full Pseudosphere (2 Processes, Values 0 & 1) ---")
    processes = ['P1', 'P2']
    values = [0, 1]
    
    full_pseudo = generate_full_pseudosphere(values, processes)
    print(f"Generated {len(full_pseudo)} simplexes. Expected: 4 (2^2).")
    for simplex in full_pseudo:
        print(f"  -> {set(simplex)}")

    # Test 2: Custom Subcomplex
    print("\n--- Test 2: Custom Subcomplex ---")
    processes_custom = ['A', 'B', 'C']
    allowed_values = [[0, 1], 2, 3] # A can be 0 or 1, B is 2, C is 3
    
    custom_subcomplex = generate_custom_subcomplex(processes_custom, allowed_values)
    print(f"Generated {len(custom_subcomplex)} simplexes. Expected: 2.")
    for simplex in custom_subcomplex:
        print(f"  -> {set(simplex)}")