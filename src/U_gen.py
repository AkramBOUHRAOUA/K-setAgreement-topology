# src/U_gen.py
import itertools

def get_valid_views(simplex, min_size, n):
    """
    Extracts all local views (combinations of processes) that survived the crash.
    The size of the view must be >= n - t (min_size).
    """
    valid_views = []
    for size in range(min_size, n + 1):
        for combo in itertools.combinations(simplex, size):
            valid_views.append(frozenset(combo))
    return valid_views

def build_inclusion_chains(valid_views, min_size):
    """
    Finds all strict inclusion chains (sigma_1 <= sigma_2 <= ...) using DFS.
    These chains become the maximal facets of U.
    """
    facets = set()

    def dfs(current_chain):
        last_view = current_chain[-1]
        chain_extended = False
        
        for view in valid_views:
            # If the new view is strictly larger AND contains the last view
            if len(view) > len(last_view) and last_view.issubset(view):
                dfs(current_chain + (view,))
                chain_extended = True
        
        # If we cannot extend the chain anymore, we found a maximal facet
        if not chain_extended:
            facets.add(frozenset(current_chain))

    # Start DFS from the smallest possible views
    for view in valid_views:
        if len(view) == min_size:
            dfs((view,))
            
    return facets

def generate_U(pseudosphere, n, t):
    """
    Main function to generate the uncertainty complex U(t, n, Ps).
    """
    min_view_size = n - t
    all_U_facets = set()
    
    for simplex in pseudosphere:
        valid_views = get_valid_views(simplex, min_view_size, n)
        simplex_facets = build_inclusion_chains(valid_views, min_view_size)
        
        # Merge the generated facets into the global set
        all_U_facets.update(simplex_facets)
                
    return list(all_U_facets)