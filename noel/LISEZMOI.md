# Vidéo de Noël iad : « Et si votre plus beau cadeau était une maison ? »

Reel 9:16, 1080 × 1920, 28 s, 30 i/s, MP4 (H.264 + AAC, -14 LUFS), prêt pour Instagram, Facebook et TikTok.

## Ajouter les biens (scène 4)
1. Déposer les photos dans `noel/assets/` (jpg ou png).
2. Dans `config.json`, remplir chaque bien avec **uniquement** les informations fournies :
   ```json
   { "photo": "assets/maison_hussigny.jpg", "commune": "Hussigny-Godbrange",
     "type": "Maison 5 pièces", "surface": "Surface habitable : 125 m²", "prix": "289 000 €" }
   ```
   De 1 à 4 biens (les 10 s de la scène sont réparties entre eux).
   Les photos horizontales sont montrées en entier sur un fond flou de la même photo ; les verticales
   remplissent l'écran. `"cadrage": "plein"` ou `"entier"` force l'un ou l'autre.
3. Optionnel : `"logo"` et `"portrait"` (chemins vers des PNG/JPG) pour l'écran final.
4. Lancer `./build.sh` → `sortie/noel_iad_laura_alvaro.mp4` (environ 4 min).

## Fichiers
- `scene.js` : toute l'animation (Canvas), dessinée image par image.
- `render.js` : rendu dans Chromium (Playwright) puis encodage par ffmpeg. `node render.js --stills 3,9,15` → aperçus PNG.
- `audio.py` : musique originale (valse en ré majeur, 90 BPM, une mesure = 2 s, calée sur les scènes) et bruitages,
  entièrement synthétisés : aucun échantillon externe, donc aucun droit tiers.
- Polices : Playfair Display et Montserrat (licence SIL OFL, usage commercial autorisé).
