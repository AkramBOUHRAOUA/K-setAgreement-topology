# src/S_gen.py
import itertools

# ==============================================================================
# HELPER FUNCTIONS (Single Responsibility)
# ==============================================================================

def create_simplex(processes, values):
    """
    Creates a single maximal simplex from a list of processes and their chosen values.
    Example: processes=['A', 'B'], values=[0, 1] -> frozenset({('A', 0), ('B', 1)})
    """
    return frozenset(zip(processes, values))

def normalize_value_list(possible_values):
    """
    Ensures that every element in the list is an iterable (like a list).
    Converts single integers/strings into a list containing that item.
    Example: [[0, 1], 2, 3] -> [[0, 1], [2], [3]]
    """
    normalized = []
    for val in possible_values:
        if isinstance(val, (list, tuple, set)):
            normalized.append(val)
        else:
            normalized.append([val])
    return normalized

def display_complex(complex):
    """
    Utility function to print the complex in a readable format.
    """
    i= 1
    displayer = set()
    for simplex in complex:
        displayer.add(str(set(simplex)).replace('frozenset', ''))
    for item in displayer:
        print(f"{i}: {item}")
        i += 1


# ==============================================================================
# MAIN GENERATOR FUNCTIONS
# ==============================================================================

def generate_full_pseudosphere(possible_values, processes):
    """
    Generates the complete pseudosphere Ps(I) = I x Pi.
    Every process can propose any value from the 'possible_values' list.
    """
    pseudosphere = []
    
    # Generate all possible combinations of values
    all_combinations = itertools.product(possible_values, repeat=len(processes))
    
    for combination in all_combinations:
        simplex = create_simplex(processes, combination)
        pseudosphere.append(simplex)
        
    return pseudosphere


def generate_custom_subcomplex(processes, possible_values_per_process):
    """
    Generates a restricted subcomplex (a specific Condition K).
    Each process has its own specific list of allowed values.
    """
    pseudosphere = []
    
    # 1. Normalize the input so every process has a list of choices
    normalized_values = normalize_value_list(possible_values_per_process)
    
    # 2. Generate the Cartesian product of these specific lists
    all_combinations = itertools.product(*normalized_values)
    
    for combination in all_combinations:
        simplex = create_simplex(processes, combination)
        pseudosphere.append(simplex)
        
    return pseudosphere


