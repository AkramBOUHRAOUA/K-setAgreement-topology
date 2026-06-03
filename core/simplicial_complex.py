# core/simplicial_complex.py

from core.simplex import Simplex

class SimplicialComplex:
    """
    Représente un complexe simplicial, défini par l'ensemble de ses simplexes maximaux (facettes).
    """

    def __init__(self, simplices=None):
        self.maximal_simplices = set()
        if simplices:
            for s in simplices:
                self.add_simplex(s)

    def add_simplex(self, simplex_data):
        """
        Ajoute un simplexe tout en conservant la propriété de maximalité.
        """
        simplex = Simplex(simplex_data) if not isinstance(simplex_data, Simplex) else simplex_data

        # Si le nouveau simplexe est inclus dans une facette existante, on l'ignore
        if any(simplex.issubset(existing) for existing in self.maximal_simplices):
            return

        # Si le nouveau simplexe englobe d'anciennes facettes, on les supprime
        self.maximal_simplices = {
            s for s in self.maximal_simplices 
            if not s.issubset(simplex)
        }
        
        # On ajoute le nouveau simplexe
        self.maximal_simplices.add(simplex)

    def get_vertices(self):
        """
        Extrait tous les sommets uniques du complexe.
        Remplace la fonction 'get_all_vertices' de ton ancien solver.py.
        """
        vertices = set()
        for simplex in self.maximal_simplices:
            vertices.update(simplex)
        return list(vertices)

    def __iter__(self):
        """Permet de faire `for simplex in complex:` directement."""
        return iter(self.maximal_simplices)

    def __len__(self):
        """Permet de faire `len(complex)` pour avoir le nombre de facettes."""
        return len(self.maximal_simplices)
        
    def __repr__(self):
        return f"<SimplicialComplex: {len(self.maximal_simplices)} facettes maximales>"