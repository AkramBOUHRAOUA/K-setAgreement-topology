# solvers/ordering.py

def get_normal_order(u_complex):
    """
    Retourne les sommets dans un ordre standard (non déterministe / aléatoire).
    Correspond à l'approche de base 'list(vertices)' de ton ancien code.
    """
    return u_complex.get_vertices()

def get_optimized_order(u_complex):
    """
    Vraie heuristique topologique : "Facet-first" + "Smallest domain".
    On regroupe par facette pour déclencher la contrainte topologique très vite,
    et au sein d'une facette, on colorie les sommets les plus petits en premier.
    """
    ordered_vertices = []
    visited = set()
    
    for facet in u_complex.maximal_simplices:
        # Trie les sommets de CETTE facette de la plus petite vue à la plus grande
        sorted_facet = sorted(facet, key=lambda v: len(v))
        
        for vertex in sorted_facet:
            if vertex not in visited:
                ordered_vertices.append(vertex)
                visited.add(vertex)
                
    return ordered_vertices