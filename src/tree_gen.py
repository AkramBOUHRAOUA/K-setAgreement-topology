# src/tree_gen.py

def is_simplicial(current_assignment, facets_U, k):
    """
    Checks if the current coloring tears the geometry (exceeds k values on any facet).
    Returns False if it is NOT simplicial.
    """
    for facet in facets_U:
        # Get all distinct assigned values in this specific facet
        distinct_values = set()
        for vertex in facet:
            if vertex in current_assignment:
                distinct_values.add(current_assignment[vertex])
                
        # If we exceed k distinct values, the geometry is torn apart
        if len(distinct_values) > k:
            return False
            
    return True

def get_domain(vertex):
    """
    Extracts the valid domain for a vertex (Delta rule).
    A process can only decide a value it has seen in its local view.
    """
    return set(val for proc, val in vertex)

def build_derivation_tree(vertices, facets_U, k, v_idx=0, current_assignment=None):
    """
    Recursive function to build the complete derivation tree (CSP solver).
    Returns a dictionary representing the tree, or -1 if the branch fails.
    """
    if current_assignment is None:
        current_assignment = {}

    # CONDITION 2: Must be simplicial
    if not is_simplicial(current_assignment, facets_U, k):
        return -1

    # SUCCESS: Reached the end without tearing the geometry
    if v_idx == len(vertices):
        return "OK"

    current_vertex = vertices[v_idx]
    
    # CONDITION 1: Respect Delta (Domain restriction)
    domain = get_domain(current_vertex)
    tree_node = {}
    
    for val in domain:
        # Make a choice
        current_assignment[current_vertex] = val
        
        # Go deeper in the tree
        subtree = build_derivation_tree(vertices, facets_U, k, v_idx + 1, current_assignment)
        
        # Format the vertex name for readable output
        vertex_name = str(set(current_vertex)).replace('frozenset', '')
        tree_node[f"{vertex_name} = {val}"] = subtree
        
        # Backtrack: undo the choice to test the next value
        del current_assignment[current_vertex]
        
    return tree_node