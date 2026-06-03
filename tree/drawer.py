# tree/drawer.py
import graphviz

def parse_choice_key(choice_key):
    """Sépare la chaîne '{Sommet} = Valeur' en ('{Sommet}', 'Valeur')."""
    if " = " in choice_key:
        return choice_key.rsplit(" = ", 1)
    return choice_key, ""

def draw_derivation_tree(tree_dict, ordered_vertices, filename="output_tree"):
    """
    Dessine l'arbre de dérivation au format PNG avec une légende des générations.
    """
    # Création du graphe dirigé
    dot = graphviz.Digraph(comment='Derivation Tree', format='png')
    dot.attr(rankdir='TB', nodesep='0.4', ranksep='0.8')
    
    # Formatage des noms des sommets pour la légende
    vertices_names = [str(set(v)) for v in ordered_vertices]
    
    # 1. CRÉATION DE LA LÉGENDE LATÉRALE
    with dot.subgraph(name='cluster_legend') as c:
        c.attr(style='invis')
        for i, v_name in enumerate(vertices_names):
            # Ajout d'un nœud texte invisible pour chaque génération
            c.node(f"L{i}", label=f"Gen {i}:\n{v_name}", shape="none", 
                   fontsize="10", fontcolor="darkblue", fontname="bold")
            # Lien invisible pour forcer l'alignement vertical
            if i > 0:
                c.edge(f"L{i-1}", f"L{i}", style="invis")

    node_counter = [0]
    
    def add_nodes(subtree, depth=0, parent_id=None, edge_label=""):
        current_id = str(node_counter[0])
        node_counter[0] += 1

        # Alignement horizontal avec la légende
        with dot.subgraph() as s:
            s.attr(rank='same')
            if depth < len(vertices_names):
                s.node(f"L{depth}")
            
            if isinstance(subtree, dict):
                # Nœud de décision (Cercle bleu vide)
                dot.node(current_id, label="", shape="circle", width="0.15", 
                         style="filled", fillcolor="lightblue")
                
                if parent_id:
                    dot.edge(parent_id, current_id, label=edge_label, fontcolor="blue", fontsize="10")
                
                # Exploration des enfants
                for choice_key, child in subtree.items():
                    _, val = parse_choice_key(choice_key)
                    add_nodes(child, depth + 1, current_id, val)
                    
            else:
                # Nœuds feuilles terminaux (OK en vert, -1 en rouge)
                color = "lightgreen" if subtree == "OK" else "lightcoral"
                lbl = "OK" if subtree == "OK" else "-1"
                dot.node(current_id, label=lbl, shape="square", width="0.3", 
                         style="filled", fillcolor=color, fontsize="10", fontname="bold")
                
                if parent_id:
                    dot.edge(parent_id, current_id, label=edge_label, fontcolor="blue", fontsize="10")

    # Lancement de la récursion depuis la racine
    add_nodes(tree_dict)
    
    # Rendu et sauvegarde (génère un fichier .png et supprime le fichier source Graphviz avec cleanup=True)
    dot.render(filename, cleanup=True)
    print(f"[*] Arbre visuel généré avec succès : {filename}.png")