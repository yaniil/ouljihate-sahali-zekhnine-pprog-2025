# instance_io.py

from typing import Set, Tuple, List
from models import Instance


def read_instance(filename: str) -> Instance:
    """
    Lit une instance depuis un fichier texte.

    Format :
      n m
      n lignes de préférences (m entiers)
      k
      k lignes 'a b'
    """
    with open(filename, "r", encoding="utf-8") as f:
        line = ""
        while line.strip() == "":
            line = f.readline()
            if line == "":
                raise ValueError("Fichier vide ou mal formé.")
        n, m = map(int, line.strip().split())

        preferences: List[List[int]] = []
        for _ in range(n):
            preferences.append(list(map(int, f.readline().strip().split())))

        k = int(f.readline().strip())
        conflicts: Set[Tuple[int, int]] = set()
        for _ in range(k):
            a, b = map(int, f.readline().strip().split())
            conflicts.add((a, b))
            conflicts.add((b, a))  # symétrique

    if m != n:
        raise ValueError(f"Incohérence : m={m} ressources mais n={n} animaux (le sujet impose m=n).")

    inst = Instance(n=n, preferences=preferences, conflicts=conflicts)
    inst.validate()
    return inst


def write_instance(inst: Instance, filename: str) -> None:
    """
    Sauvegarde une instance dans un fichier texte (même format que read_instance).

    Format :
      n m
      n lignes de préférences (m entiers)
      k
      k lignes 'a b'  (uniquement les paires non ordonnées, i < j)
    """
    # Dédupliquer les conflits : garder uniquement (a, b) avec a < b
    seen: Set[Tuple[int, int]] = set()
    for (a, b) in inst.conflicts:
        if a < b:
            seen.add((a, b))

    with open(filename, "w", encoding="utf-8") as f:
        f.write(f"{inst.n} {inst.n}\n")
        for prefs in inst.preferences:
            f.write(" ".join(map(str, prefs)) + "\n")
        f.write(f"{len(seen)}\n")
        for (a, b) in sorted(seen):
            f.write(f"{a} {b}\n")