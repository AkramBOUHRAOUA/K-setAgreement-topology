# src/solver.py
from src.tree_gen import is_simplicial, get_domain

def get_all_vertices(complex_U):
    """Extrait tous les sommets uniques d'un complexe."""
    vertices = set()
    for facet in complex_U:
        for vertex in facet:
            vertices.add(vertex)
    return list(vertices)

def search_simplicial_map(vertices, facets_U, k):
    """
    Parcourt l'espace des solutions par Backtracking.
    Retourne un dictionnaire avec le nombre de succès (OK) et d'échecs (-1).
    """
    stats = {'OK': 0, '-1': 0}
    current_assignment = {}

    def backtrack(v_idx):
        # Topologie brisée
        if not is_simplicial(current_assignment, facets_U, k):
            stats['-1'] += 1
            return False

        # Succès : tous les sommets sont colorés sans briser la topologie
        if v_idx == len(vertices):
            stats['OK'] += 1
            return True

        current_vertex = vertices[v_idx]
        domain = get_domain(current_vertex)
        
        found_valid_branch = False
        
        for val in domain:
            current_assignment[current_vertex] = val
            
            # On descend dans l'arbre
            if backtrack(v_idx + 1):
                found_valid_branch = True
                # Optimisation : On s'arrête si on a déjà trouvé au moins 1 OK et 1 '-1' globalement
                if stats['OK'] >= 1 and stats['-1'] >= 1:
                    return True
            
            # Backtrack : on annule le choix pour explorer la branche suivante
            del current_assignment[current_vertex]
            
        return found_valid_branch

    backtrack(0)
    return stats