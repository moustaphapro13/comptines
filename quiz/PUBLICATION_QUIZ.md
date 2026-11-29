# Quiz « Ding & Dang » — chaîne anglaise (Ding Dang Nursery Rhymes)

Mois de test du 3 déc. 2026 au 2 janv. 2027 : un Short quiz par jour à 11:00, un épisode long (6–7 min) lundi, mercredi, vendredi à 17:00 (heure de Paris).
Tout est déjà rendu et poussé : `out/en/quiz/<id>/quiz-<id>.mp4` + `meta.json` (titre, description, date, heure, miniature).
`quiz/planning.json` : liste des 44 vidéos dans l'ordre des dates, `scheduled: true` = déjà programmée.

Publication (navigateur intégré, chaîne anglaise, voir PUBLICATION.md pour changer de chaîne) :
coller `tools/studio_helpers.js`, puis pour chaque vidéo NON programmée, dans l'ordre des dates :
1. JS `await __F("out/en/quiz/<id>/meta.json")` (téléchargement)
2. JS `await __A2()` → doit renvoyer « <titre> | mfk true | trigger true »
3. JS `await __B()` → « focus … »
4. clavier réel : taper la date (« 10 déc. 2026 », mois abrégés : janv. févr. mars avr. mai juin juil. août sept. oct. nov. déc.), puis touche Entrée réelle
5. JS `await __C("10 déc. 2026", "11:00")` → doit commencer par la date et l'heure attendues
6. mettre `scheduled: true` dans quiz/planning.json, commit + push.
Au plus 9 mises en ligne par 24 h sur la chaîne (chaîne non validée par téléphone). Avant de commencer, vérifier dans Studio (Contenu > Shorts et Vidéos) qu'un titre n'est pas déjà présent : jamais de doublon.

Régénérer (si besoin) : `python3 -m quiz.build quiz.month e05 render` puis `python3 -m quiz.meta e05`. Voix : Kokoro v1.0 (sherpa-onnx, dossier /home/claude/voice/sherpa/kokoro-multi-lang-v1_0, voir README).
