# core/simplex.py

class Simplex(frozenset):
    """
    Représente un simplexe géométrique (une face), qui est un ensemble immuable de sommets.
    Dans le cadre du k-set agreement, un sommet est souvent un tuple (processus, valeur).
    """

    @property
    def dimension(self):
        """
        Retourne la dimension topologique du simplexe.
        Rappel : dimension = nombre de sommets - 1.
        """
        return len(self) - 1

    def __repr__(self):
        """
        Rend l'affichage lors du print() ou du debug beaucoup plus lisible.
        Au lieu de frozenset({('P0', 0), ('P1', 1)}), cela affichera :
        Simplex({('P0', 0), ('P1', 1)})
        """
        # On trie pour avoir un affichage constant et prédictible
        try:
            elements = ", ".join(str(v) for v in sorted(self))
        except TypeError:
            # Sécurité au cas où les sommets ne seraient pas triables entre eux
            elements = ", ".join(str(v) for v in self)
            
        return f"Simplex({{{elements}}})"