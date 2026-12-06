# Journal.md

## Suivi 28/11, Degorre

Sujet proposé : outil de propagation de contrainte pour résolution de puzzles

Danger : c'est un sujet déjà très connu. (Quelle est la différence avec un interpréteur Prolog ?)

-> Oui si vous montrez que vous mettez en œuvre des techniques nouvelles (mais déjà validées par un papier de recherche)

TODO

1. [ ] trouver papiers de recherche récents
2. [ ] en parallèle explorer autres sujets possibles
3. [ ] Si 1. réussit, rédiger le sujet sous la forme demandée.

Revenir dès que vous avez progressé.

## Suivi 23/01, Degorre

Nouveau sujet : simulation de ferme : répartition des animaux dans différents enclos, selon préférences, en évitant les conflits. -> on cherche la meilleure répartition

TODO

0. [ ] Décrire le problème à résoudre précisément et écrire le sujet dans les formes
1. [ ] Chercher dans la littérature la plus petite classe de problèmes contenant celui-ci
2. [ ] Expliquer l'algorithme standard
3. [ ] Expliquer votre algorithme
4. [ ] Donner un argument théorique en faveur du vôtre

L'idée du projet est qu'il faudra valider par l'expérimentation.

## Suivi 30/01, Degorre

DONE

0. [X] Décrire le problème à résoudre précisément et écrire le sujet dans les formes
1. [/] Chercher dans la littérature la plus petite classe de problèmes contenant celui-ci -> le nom de la classe a été donné
2. [X] Expliquer l'algorithme standard -> algo naïf
3. [X] Expliquer votre algorithme
4. [X] Donner un argument théorique en faveur du vôtre

TODO

[ ] Étayer avec des citations bibliographiques (pour la classe de problèmes considérés). Parler de leurs algorithmes et comparez. (Est-ce que ça ne vaudrait pas le coup de les implémenter aussi ?)
[ ] Définir le critère de qualité d'une solution
[ ] Ajouter critère de réussite dans le README
[ ] écrire des instances du problème à la main (~banque de tests)
[ ] Implémenter algos (viser un minimal working example)

## Suivi 13/02, Degorre

DONE

[X] Étayer avec des citations bibliographiques (pour la classe de problèmes considérés). Parler de leurs algorithmes et comparez. (Est-ce que ça ne vaudrait pas le coup de les implémenter aussi ?)
[X] Définir le critère de qualité d'une solution
[X] Ajouter critère de réussite dans le README
[X] écrire des instances du problème à la main (~banque de tests)
[X] Implémenter algos (viser un minimal working example) -> glouton + algo maison

TODO

[ ] plus grosses instances (tester efficacité)
[ ] modulariser le code
[ ] implémenter un ou des algos de la littérature (puis comparez)
[ ] cherchez s'il existe des benchmarks publics

## Suivi 10/04, Degorre

DONE

[X] plus grosses instances (tester efficacité) -> satisfaisant, meilleur que glouton, meilleur que RSD
[X] modulariser le code
[X] implémenter un ou des algos de la littérature (puis comparez) -> algo basé sur les graphes de flots, et autre algo, exponentiel
[!] cherchez s'il existe des benchmarks publics -> non, ça n'existe pas
[+] Visualisation -> des courbes ont été générées

TODO

[ ] analysez votre algorithme : quelles sont ses garanties, notamment en termes de précision
[ ] ajouter un moyen de sauvegarder les instances générées aléatoirement (pour pouvoir voir immédiatement et précisément l'effet d'une optimisation différente)
[ ] optimiser autre critère (celui dont il est question dans la bibliographie)

## Suivi 17/04, Degorre

Done

[X] analysez votre algorithme : quelles sont ses garanties, notamment en termes de précision -> garantie de terminaison, de correction, et empiriquement meilleur que le glouton
[X] ajouter un moyen de sauvegarder les instances générées aléatoirement (pour pouvoir voir immédiatement et précisément l'effet d'une optimisation différente)

Todo

[ ] améliorer l'heuristique
[ ] optimiser autre critère (celui dont il est question dans la bibliographie)
