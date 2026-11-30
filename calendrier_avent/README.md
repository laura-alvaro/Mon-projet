# Calendrier de l'avent de l'immobilier (Laura Alvaro · iad)

Modèle FIXE pour les 24 réels (même calendrier, mêmes animations, couleurs iad + touches de Noël).

1. Créer `jours/jourXX.json` (voir l'en-tête de `avent.py` pour les champs ; types : conseil / question / bien).
2. Pour un bien : mettre les photos dans `photos/` et les lister dans le JSON.
3. `python3 avent.py jours/jourXX.json` -> `sorties/jourXX_reel.mp4` + `sorties/jourXX_couverture.png`.

Structure de chaque réel (15 s) : calendrier (cases passées ouvertes) -> zoom sur la case du jour -> la case
s'ouvre (lumière dorée + paillettes) -> contenu du jour -> fin : « Rendez-vous demain pour la case n°X »,
Laura en entier + coordonnées. Couverture : la photo du calendrier avec la case du jour dorée + titre.
