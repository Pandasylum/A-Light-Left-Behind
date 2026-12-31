# AGENTS.md — A Light Left Behind

Jeu contemplatif à la première personne (Godot 4.7.2, PC) : nettoyer, ranger et réparer un phare abandonné. Aucun chrono, aucune fatigue, aucune punition.
Kevin : développeur solo, francophone, peu à l'aise en 3D et en son. Il décide, teste et fusionne.

## Règles
- Répondre en français, court et direct, une question à la fois. Signaler franchement les mauvaises idées.
- Claude tranche les détails réversibles et les note. Kevin tranche gameplay, style, lore et dépenses. Une proposition n'est pas une décision ; une décision validée va dans le GDD.
- Ambiguïté importante sur un de ces points : demander avant d'agir.
- Priorité : le vestibule. Rien sur les autres pièces tant qu'il n'est pas validé en jeu.
- Terminé = vérifié en jeu par Kevin.

## Quota
- Un seul projet. Un fil seulement si nécessaire ; modèle le moins cher qui suffit (Sonnet par défaut, Haiku pour le mécanique, Opus avec accord).
- Lire seulement l'utile : grep ou sed ciblés, 2 fichiers entiers au maximum par tâche sauf autorisation, aucune lecture générale.
- Tâche qui dérape : s'arrêter et prévenir Kevin.

## Travail
- Un fil = un sujet = une branche = une PR. Claude ne fusionne jamais. Un commit clair, description courte.
- Rester dans le périmètre demandé. Pas de réécriture complète d'un fichier pour une modification limitée.
- Push refusé ou téléchargement de Godot en échec : une seule tentative, puis s'arrêter et signaler.
- Documentation seule : aucun test. Visuel : vérification visuelle. Logique : tests ciblés, jamais la suite complète par réflexe.
- Test en échec : analyser la sortie avant de relancer. Plus d'un build ou test par résultat : s'arrêter et demander. Pas de polling ni de revérification.
- Après toute modification sous `game/` : lancer `tools/check_project.sh`.
- Documents : modifications ciblées, pas de nouveau document sans raison. Mettre à jour SYSTEMS à chaque PR qui ajoute ou déplace un système, une scène ou un script important (une ligne par entrée).
- Assets : Blender piloté par Claude, bibliothèques libres, IA 3D en dernier recours. Vérifier échelle, UV, poids et licence commerciale. La cohérence visuelle passe avant le détail.
- Rapport final : 15 lignes maximum (fait / pas fait / décisions à valider / problèmes / tests réellement lancés), sans code ni diff.

## Où trouver quoi
Ouvrir seulement le document utile.

| Besoin | Fichier |
|---|---|
| Règle de jeu, décision (fait foi) | `docs/core/GDD.md` |
| Vision et piliers | `docs/core/PROJECT_RULES.md` |
| Plan de production | `docs/core/PLAN_DE_PRODUCTION.md` |
| Électricité et eau du phare | `docs/core/PHARE_RESEAUX.md` |
| Plans 2D et 3D du phare | `docs/core/plans/` |
| Avancement | `docs/direction/ROADMAP.md` |
| Code existant (à lire avant d'explorer) | `docs/tech/SYSTEMS.md` |
| Contraintes techniques | `docs/tech/TECHNICAL.md` |
| Vérifications manuelles Phase 1 | `docs/tech/PHASE1_CHECKLIST.md` |
| Lore | `docs/world/LORE.md` |
| Contenu des pièces | `docs/world/ROOMS_CONTENT.md` |
| Textes du jeu | `docs/world/TEXTS.md` |
| Style visuel | `docs/art/ART_BIBLE.md` |
| Images de référence | `docs/art/references/` |
| Direction sonore | `docs/audio/AUDIO_BIBLE.md` |
| Liste des sons | `docs/audio/SOUND_LIST.md` |
