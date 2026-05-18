# src/utils/complexity.py
from src.tree_gen import get_domain

def calculate_theoretical_search_space(vertices):
    """
    Calcule la borne combinatoire exacte de l'espace de recherche
    en faisant le produit des tailles de tous les domaines (règle Delta) 
    des variables (sommets).
    """
    total_paths = 1
    for v in vertices:
        domain_size = len(get_domain(v))
        if domain_size > 0:
            total_paths *= domain_size
    return total_paths

def format_large_number(num):
    """Formate les nombres immenses en notation scientifique pour la lisibilité."""
    if num > 1_000_000:
        return f"{num:.2e}"
    return str(num)