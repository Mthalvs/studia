# Gestion de projet : Studia

Version du 19/12/2026. Ce document décrit comment le projet a été organisé, suivi et sécurisé. Les itérations de la section 4 sont **reconstituées à partir de l'historique Git** (dates réelles des commits).

## 1. Contexte et cadre

| Élément | Description |
|---|---|
| Produit | Studia : application web d'aide aux révisions avec un assistant IA qui guide l'étudiant sans lui donner la réponse finale |
| Équipe | Projet individuel : un développeur, qui tient aussi les rôles de Product Owner et de responsable qualité |
| Contraintes | Données d'utilisateurs réelles (RGPD) ; coût d'hébergement réduit ; API d'IA externe soumise à quota |
| Durée | Démarré en juin 2026, travail en blocs (juin, août, décembre), mise en production en décembre 2026, soutenance prévue le 06/01/2027 |
| Cible | Étudiants ; accès par navigateur, y compris sur mobile |

## 2. Méthode de travail

Le cadre Scrum complet (équipe, Product Owner distinct, cérémonies) n'a pas de sens pour un projet individuel. J'ai travaillé en **développement itératif et incrémental, inspiré de l'agile** : un objectif par bloc de travail, une version qui fonctionne à la fin de chaque bloc, puis le bloc suivant.

- **Le besoin** a été exprimé en fonctionnalités, que j'ai ensuite formalisées en user stories priorisées avec la méthode MoSCoW (section 3). Ce backlog a été **formalisé en fin de projet** à partir de ce qui a été réalisé ; pendant le développement, le suivi se faisait par les commits Git et la documentation.
- **Des itérations incrémentales** : chacune livre une version utilisable et testée, sans casser la précédente (section 4). Leur rythme a été irrégulier : le travail a été fait par blocs, selon ma disponibilité.
- **Une définition de « fait »** appliquée à toute fonctionnalité (section 5), vérifiée automatiquement par la CI.
- **Une amélioration continue** : après chaque bloc, les problèmes rencontrés sont analysés et corrigés (section 7).
- **Pour la dernière phase** (jusqu'à la soutenance), un tableau Kanban simple (section 8) pilote le travail restant.

| Pratique agile | Mise en œuvre dans Studia |
|---|---|
| Livraison fréquente | Chaque itération est déployable (Docker) ; la production est mise à jour par `git pull` puis reconstruction |
| Intégration continue | GitHub Actions à chaque push : qualité du code, tests sur MySQL, audit des dépendances, image Docker |
| Retour utilisateur | Tests d'acceptation avec des utilisateurs réels (voir [plan_de_tests.md](plan_de_tests.md), section 6) |
| Adaptation au changement | Exemples en section 7 (modèle d'IA retiré par le fournisseur) |

## 3. Backlog produit

Priorité MoSCoW : **M** doit être fait, **S** devrait l'être, **C** pourrait l'être, **W** ne sera pas fait cette fois.

| ID | User story | Priorité | Statut |
|---|---|---|---|
| US1 | En tant que visiteur, je veux découvrir le service sur une page d'accueil | M | Fait |
| US2 | En tant que visiteur, je veux créer un compte et me connecter | M | Fait |
| US3 | En tant qu'étudiant, je veux voir mes matières sur un tableau de bord | M | Fait |
| US4 | En tant qu'étudiant, je veux discuter avec un assistant IA qui me guide dans une matière | M | Fait |
| US5 | En tant qu'étudiant, je veux importer mon cours (PDF ou texte) pour que l'assistant s'appuie dessus | M | Fait |
| US6 | En tant qu'étudiant, je veux créer mes propres matières | S | Fait |
| US7 | En tant qu'étudiant, je veux modifier mon profil et mon mot de passe | S | Fait |
| US8 | En tant qu'utilisateur, je veux que mes données soient protégées (mots de passe, accès, attaques) | M | Fait |
| US9 | En tant qu'utilisateur, je veux connaître l'usage de mes données et pouvoir supprimer mon compte (RGPD) | M | Fait |
| US10 | En tant qu'exploitant, je veux déployer l'application de façon reproductible et sécurisée (HTTPS) | M | Fait |
| US11 | En tant qu'exploitant, je veux sauvegarder et restaurer la base de données | M | Fait |
| US12 | En tant que développeur, je veux des tests automatiques et une intégration continue | M | Fait |
| US13 | En tant qu'étudiant, je veux m'entraîner avec des quiz ou des fiches de révision | C | Non fait (hors périmètre) |
| US14 | En tant qu'utilisateur, je veux réinitialiser mon mot de passe par e-mail | C | Non fait (nécessite un service d'e-mail) |
| US15 | En tant qu'utilisateur, je veux utiliser l'application en plusieurs langues | W | Non fait |

Les besoins « doit être fait » (M) sont tous livrés. Les fonctions « pourrait » (C) et « ne sera pas fait » (W) sont écartées volontairement pour tenir le calendrier et garder une base testée et sécurisée.

## 4. Itérations (reconstituées depuis Git)

| Itération | Période (commits) | Objectif | Livrables | User stories |
|---|---|---|---|---|
| 1. Initialisation | 11 et 15/06 | Poser la base technique | Projet Django, structure, Bootstrap, page d'accueil | US1 |
| 2. Cœur fonctionnel | 20 et 26/08 | Rendre le service utilisable | Modèles de données, tableau de bord, chat avec Groq, import de PDF, matières personnalisées, réglages de production | US2 à US6 |
| 3. Qualité et sécurité | 09/12 | Rendre le service fiable et sûr | Page profil, Docker (MySQL et gunicorn), protection XSS (DOMPurify), validation des mots de passe, déconnexion en POST, anti brute force, limitation de débit, CI GitHub Actions, préparation du déploiement, documentation OWASP | US7, US8, US10, US12 |
| 4. Mise en production | 11/12 | Mettre en ligne | Correctif du déploiement (fichiers statiques), HTTPS automatique (Caddy), serveur OVH, nom de domaine | US10 |
| 5. Conformité, données et preuves | 19/12 | Rendre le projet défendable | Chat IA activé et modèle configurable, mentions légales, suppression du compte, transactions, contrainte d'unicité, image Docker archivée en CI, schémas MCD/MLD/MPD, jeu d'essai, sauvegarde et restauration, plan de tests, fuzzing, test de charge | US9, US11, US12 |
| 6. Finalisation | 20/12 au 06/01 | Livrer le dossier et préparer l'oral | Schémas d'architecture et UML, tests d'acceptation, gestion de projet, préparation de la soutenance | Dossier |

Le projet a connu une **pause de fin août à début décembre** (projet mené en parallèle de la formation), puis une reprise le 09/12 avec une phase intensive. Les itérations 1 et 2 relèvent de la phase d'été, les suivantes de la phase de reprise. L'historique Git (dates des commits) en fait foi.

## 5. Définition de « fait »

Une fonctionnalité est terminée quand toutes ces conditions sont remplies :

1. Le code respecte les règles de `ruff` (aucune erreur).
2. Des tests automatiques couvrent le cas nominal et au moins un cas d'erreur.
3. Les 50 tests et `manage.py check` passent, localement puis dans la CI.
4. L'audit des dépendances (`pip-audit`) ne signale aucune vulnérabilité connue.
5. Les entrées de l'utilisateur sont validées côté serveur et l'accès est contrôlé.
6. La documentation concernée est mise à jour.
7. L'application démarre dans Docker comme en production.

## 6. Outils et organisation

| Besoin | Outil |
|---|---|
| Gestion du code | Git, dépôt GitHub public |
| Intégration continue | GitHub Actions |
| Conteneurisation | Docker et Docker Compose |
| Hébergement et HTTPS | VPS OVH, Caddy (certificat automatique) |
| Suivi du travail | Historique Git (un commit par changement cohérent) ; backlog de ce document ; tableau Kanban GitHub Projects mis en place le 19/12/2026 pour la phase finale |
| Documentation | Fichiers Markdown versionnés avec le code |

**Pratique de versionnement, avec ses limites.** Chaque commit porte un message qui décrit un changement cohérent. En travaillant seul, j'ai poussé directement sur `main` ; la CI joue le rôle de garde-fou. Dans une équipe, il faudrait des branches par fonctionnalité et des revues de code avant fusion.

## 7. Risques et amélioration continue

| Risque ou incident | Impact | Mesure ou correction |
|---|---|---|
| Le fournisseur d'IA retire un modèle (cas réel en août 2026) | Chat indisponible | Nom du modèle configurable (`GROQ_MODEL`), erreur affichée proprement |
| Échec de `collectstatic` en production (cas réel, 11/12) | Site inaccessible | Source maps retirées, étape `collectstatic` ajoutée à la CI |
| Clé d'API exposée par erreur dans une conversation (cas réel) | Usage frauduleux possible | Clé révoquée et recréée ; règle : les secrets ne sont jamais copiés dans les échanges ni le dépôt (`.env.prod` hors Git) |
| Bug découvert par fuzzing (4 cas) | Erreurs 500 | Corrections et tests de non-régression ([plan_de_tests.md](plan_de_tests.md), section 4.2) |
| Perte de données | Perte des comptes et conversations | Sauvegarde `mysqldump` et restauration testée |
| Dépassement du quota de l'IA | Coût, indisponibilité | Limites de 10 messages par minute et 200 par jour par utilisateur |
| Charge de travail avant l'échéance | Dossier incomplet | Priorisation MoSCoW, arrêt des développements, Kanban de la section 8 |

## 8. Pilotage de la phase finale : 3 sprints (19/12/2026 au 05/01/2027)

Pour la dernière phase, j'applique un rythme régulier : trois sprints courts, avec un objectif, une revue de fin de sprint (ce qui est fait ou non) et une rétrospective (ce que je change). Le suivi se fait dans GitHub Projects (mis en place le 19/12/2026).

| Sprint | Dates | Objectif | Tâches |
|---|---|---|---|
| Sprint 1 | 19 au 26/12 | Compléter les preuves du dossier | Schémas d'architecture et UML ; MCD dessiné ; tests d'acceptation avec 2 ou 3 utilisateurs ; captures d'écran |
| Sprint 2 | 27/12 au 02/01 | Assembler et relire le dossier | Dossier complet relu ; documentation de déploiement en anglais ; veille technologique ; corrections issues des tests d'acceptation |
| Sprint 3 | 03 au 05/01 | Préparer la soutenance | Répétitions chronométrées de l'oral avec démonstration ; questions types (sécurité, RGPD, choix techniques) ; aucun nouveau contenu |

### Revue et rétrospective (à remplir à la fin de chaque sprint)

| | Sprint 1 | Sprint 2 | Sprint 3 |
|---|---|---|---|
| Tâches terminées | | | |
| Tâches non terminées et pourquoi | | | |
| Ce qui a bien fonctionné | | | |
| Ce que je change au sprint suivant | | | |
