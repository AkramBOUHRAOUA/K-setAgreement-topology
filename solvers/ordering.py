# solvers/ordering.py

def get_normal_order(u_complex):
    """ 1. Approche de base (Aléatoire/Standard) """
    return u_complex.get_vertices()

def get_smallest_domain_order(u_complex):
    """ 2. Tri global par dimension uniquement (Mauvaise idée topologique) """
    vertices = u_complex.get_vertices()
    return sorted(vertices, key=lambda v: len(v))

def get_simplex_first_order(u_complex):
    """ 3. Tri par facette uniquement (Sans trier l'intérieur) """
    ordered_vertices = []
    visited = set()
    
    for facet in u_complex.maximal_simplices:
        # On ne trie pas l'intérieur de la facette
        for vertex in facet:
            if vertex not in visited:
                ordered_vertices.append(vertex)
                visited.add(vertex)
                
    return ordered_vertices

def get_optimized_order(u_complex):
    """ 4. Heuristique complète : Facet-first + Smallest domain """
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