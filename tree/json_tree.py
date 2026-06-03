# tree/json_tree.py
import json

def get_domain(vertex):
    """Règle Delta : Un processus ne peut décider qu'une valeur de sa vue."""
    return {val for proc, val in vertex}

def is_simplicial(current_assignment, u_complex, k):
    """Vérifie si la coloration actuelle déchire la topologie."""
    for facet in u_complex.maximal_simplices:
        distinct_values = set()
        for v in facet:
            if v in current_assignment:
                distinct_values.add(current_assignment[v])
        if len(distinct_values) > k:
            return False
    return True

def build_derivation_tree(u_complex, k, vertices, v_idx=0, current_assignment=None):
    """
    Construit l'arbre de dérivation récursivement.
    Retourne un dictionnaire imbriqué représentant l'arbre, "OK" ou "-1".
    """
    if current_assignment is None:
        current_assignment = {}

    # 1. Vérification topologique : Si ça casse, on coupe la branche
    if not is_simplicial(current_assignment, u_complex, k):
        return "-1"

    # 2. Succès : On a atteint la fin sans rien casser
    if v_idx == len(vertices):
        return "OK"

    current_vertex = vertices[v_idx]
    domain = get_domain(current_vertex)
    
    tree_node = {}
    
    for val in domain:
        # On fait le choix
        current_assignment[current_vertex] = val
        
        # On descend dans l'arbre
        subtree = build_derivation_tree(u_complex, k, vertices, v_idx + 1, current_assignment)
        
        # Formatage propre du nom du sommet (ex: "{('P0', 0), ('P1', 1)}")
        vertex_name = str(set(current_vertex))
        
        # On enregistre le choix et le sous-arbre correspondant
        tree_node[f"{vertex_name} = {val}"] = subtree
        
        # Backtrack
        del current_assignment[current_vertex]
        
    return tree_node

def save_tree_to_json(tree_dict, filename):
    """Exporte l'arbre généré dans un fichier JSON."""
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(tree_dict, f, indent=4)