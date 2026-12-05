# Vidéo de Noël « Et si votre plus beau cadeau était une maison ? »

Reel vertical 1080 × 1920, 28 s, 30 i/s, MP4 H.264 + AAC (Instagram Reels, Facebook Reels, TikTok).
Laura Alvaro, conseillère indépendante en immobilier iad France.

## Fichiers

| Fichier | Rôle |
|---|---|
| `scene.html` + `scene.js` | Toute l'animation (canvas). `render(t)` dessine l'image exacte à l'instant t. |
| `render.js` | Rendu image par image avec Chromium (Playwright), encodage x264. |
| `music.py` | Musique originale + effets sonores, composés et synthétisés par le script (aucun droit tiers). |
| `build.sh` | Enchaîne tout et produit `output/noel_iad_laura_alvaro.mp4`. |
| `config.json` | Les biens, les coordonnées, le logo et le portrait. |
| `fonts/` | Playfair Display et Poppins (licence SIL OFL, usage commercial autorisé). |

## Intégrer les vrais biens (scène 4)

1. Déposez les photos dans `photos/` (JPG ou PNG, de préférence verticales ou bien cadrées au centre).
2. Dans `config.json`, une entrée par bien (1 à 4 biens ; la scène 4 dure 10 s, partagées entre les biens) :

```json
{"photo": "photos/maison_hussigny.jpg",
 "commune": "Hussigny-Godbrange",
 "type": "Maison 5 pièces",
 "surface": "120 m² habitables",
 "prix": "289 000 €",
 "mention": "Honoraires à la charge du vendeur"}
```

Seules les informations fournies sont affichées. `mention` est facultative mais recommandée :
l'affichage d'un prix de vente doit préciser à qui incombent les honoraires.

3. Logo et portrait (facultatifs) : `"logo": "photos/logo_iad.png"` (PNG transparent, idéalement version
   foncée ou bleue, l'écran final étant clair) et `"portrait": "photos/laura.jpg"`.
4. Lancez `./build.sh`. Rendu en 3 à 5 minutes.

Contrôle d'images fixes sans tout rendre : `node render.js config.json --stills 2,6,10,14,24,27.5`
(captures dans `output/stills/`).

## Découpage

| Temps | Scène |
|---|---|
| 0 – 4 s | Sapin illuminé, cadeau bleu pastel au ruban doré, travelling avant. « Et si cette année… » |
| 4 – 8 s | Le ruban se dénoue, le couvercle s'envole, lumière dorée. « Votre plus beau cadeau… » |
| 8 – 12 s | Maison miniature (illustration symbolique) qui émerge et pivote. « Était votre futur chez-vous ? » |
| 12 – 22 s | Plongée dans la lumière de la maison, puis les biens réels avec zoom lent et fiche. |
| 22 – 28 s | Écran final bleu pastel, clés dorées, nom, iad France, appel à l'action, coordonnées. |

Zones de sécurité : aucun texte dans les 250 px du haut ni les 380 px du bas, marge latérale de 90 px.
