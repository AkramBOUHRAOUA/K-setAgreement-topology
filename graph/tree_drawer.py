# graph/tree_drawer.py
import graphviz

def parse_choice_key(choice_key):
    """Splits '{Vertex} = Value' into ('Vertex', 'Value')."""
    if " = " in choice_key:
        return choice_key.rsplit(" = ", 1)
    return choice_key, ""

def draw_derivation_tree(tree_dict, vertices_names, filename="output_tree"):
    """
    Draws the tree as a PNG with a side legend for generations.
    """
    dot = graphviz.Digraph(comment='Derivation Tree', format='png')
    dot.attr(rankdir='TB', nodesep='0.5', ranksep='1.0')
    
    # 1. CREATE SIDE LEGEND (Generations)
    # This creates a vertical column of labels on the far left
    with dot.subgraph(name='cluster_legend') as c:
        c.attr(style='invis')
        for i, v_name in enumerate(vertices_names):
            # Legend node: invisible box, just text
            c.node(f"L{i}", label=f"Gen {i}:\n{v_name}", shape="none", 
                   fontsize="12", fontcolor="darkgreen", fontname="bold")
            if i > 0:
                # Invisible edge to keep them vertically aligned
                c.edge(f"L{i-1}", f"L{i}", style="invis")

    node_counter = [0]
    
    def add_nodes(subtree, depth=0, parent_id=None, edge_label=""):
        current_id = str(node_counter[0])
        node_counter[0] += 1

        # Use Graphviz rank to force the legend node and tree nodes on the same line
        with dot.subgraph() as s:
            s.attr(rank='same')
            # If the depth exists in the legend, we 'mention' it to align
            if depth < len(vertices_names):
                s.node(f"L{depth}")
            
            if isinstance(subtree, dict):
                # Empty circle for decision nodes
                dot.node(current_id, label="", shape="circle", width="0.15", 
                         style="filled", fillcolor="lightblue")
                
                if parent_id:
                    dot.edge(parent_id, current_id, label=edge_label, fontcolor="blue")
                
                for choice_key, child in subtree.items():
                    _, val = parse_choice_key(choice_key)
                    add_nodes(child, depth + 1, current_id, val)
            else:
                # Leaf nodes (OK / -1)
                color = "lightgreen" if subtree == "OK" else "lightcoral"
                lbl = "OK" if subtree == "OK" else "-1"
                dot.node(current_id, label=lbl, shape="square", width="0.3", 
                         style="filled", fillcolor=color, fontsize="10")
                if parent_id:
                    dot.edge(parent_id, current_id, label=edge_label, fontcolor="blue")

    # Start recursion
    add_nodes(tree_dict)
    
    dot.render(filename, view=True)
    print(f"[*] Visual PNG generated: {filename}.png")