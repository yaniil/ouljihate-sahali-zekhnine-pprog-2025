# core/models.py

from dataclasses import dataclass
from typing import List, Set, Tuple


@dataclass(frozen=True)
class Instance:
    """
    Représente une instance du problème.
    - n           : nombre d'animaux (et de ressources)
    - preferences : preferences[a] est une permutation des ressources 0..n-1
    - conflicts   : ensemble de couples (a, b) orientés — "a est en conflit avec b"
    """
    n: int
    preferences: List[List[int]]
    conflicts: Set[Tuple[int, int]]

    def validate(self) -> None:
        """Vérifie la cohérence de l'instance (m = n, préférences strictes, indices valides)."""
        n       = self.n
        all_res = set(range(n))

        if len(self.preferences) != n:
            raise ValueError(
                f"preferences doit contenir n={n} lignes, trouvé {len(self.preferences)}.")

        for a, prefs in enumerate(self.preferences):
            if len(prefs) != n:
                raise ValueError(f"Préférences animal {a} : longueur {len(prefs)} ≠ n={n}.")
            if set(prefs) != all_res:
                raise ValueError(
                    f"Préférences animal {a} : doit être une permutation de 0..{n-1}.")

        for (a, b) in self.conflicts:
            if not (0 <= a < n and 0 <= b < n):
                raise ValueError(f"Conflit ({a},{b}) hors bornes pour n={n}.")
            if a == b:
                raise ValueError("Conflit (a, a) interdit.")


@dataclass
class Solution:
    """Résultat : allocation bijective + coût C(S)."""
    allocation: List[int]
    cost: int
