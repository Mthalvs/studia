# Gestion de projet : Studia

Version du 19/12/2026. Ce document résume comment le projet a été organisé, suivi et sécurisé. Les pages de référence sont dans l'espace Confluence « Studia » (créé le 10/06/2026) et le backlog dans le projet Jira « KAN ». Les dates de développement sont celles de l'historique Git.

## 1. Contexte et cadre

| Élément | Description |
|---|---|
| Produit | Studia : application web d'aide aux devoirs avec un assistant IA qui guide l'étudiant sans lui donner la réponse finale |
| Équipe | Projet individuel : un développeur, qui tient aussi les rôles de Product Owner et de responsable qualité |
| Durée | Démarré en juin 2026 (espace Confluence le 10/06, premier commit le 11/06), travail par blocs (juin, août, décembre), mise en production en décembre 2026, soutenance prévue le 06/01/2027 |
| Contraintes | Projet seul, temps limité ; données d'utilisateurs réelles (RGPD) ; API d'IA externe soumise à quota ; coût d'hébergement réduit |
| Cible | Étudiants ; accès par navigateur, y compris sur mobile |

## 2. Méthode : Kanban

J'ai choisi **Kanban plutôt que Scrum**. Pour un développeur seul, les cérémonies de Scrum (mêlée quotidienne, rétrospective de sprint, planification) n'apportent pas de valeur ; un flux continu de tâches avec une limite de travail en cours est mieux adapté.

- **Un tableau Jira** (projet KAN) avec 5 statuts : *Idée, À faire, En cours, En revue, Terminé*.
- **Un backlog structuré** : 5 épics et 34 tickets (tâches et stories), statuts tenus à jour pour refléter l'avancement réel.
- **Une seule tâche principale en cours à la fois**, pour limiter le travail en parallèle.
- **Des user stories** avec critères d'acceptation et priorité (section 3).
- **Une définition de « fait »** vérifiée automatiquement par la CI (section 5).
- **Une amélioration continue** : les erreurs rencontrées sont analysées, corrigées et documentées (section 7).

| Pratique agile | Mise en œuvre dans Studia |
|---|---|
| Flux visible et priorisé | Tableau Jira à 5 statuts, priorités Haute / Moyenne / Basse |
| Livraison fréquente | Application conteneurisée (Docker) ; mise en production par `git pull` puis reconstruction |
| Intégration continue | GitHub Actions à chaque push : qualité du code, tests sur MySQL, audit des dépendances, image Docker |
| Adaptation au changement | Arbitrages documentés en section 7 (fonctions retirées, modèle d'IA retiré par le fournisseur) |
| Retour utilisateur | Tests d'acceptation avec des utilisateurs réels ([plan_de_tests.md](plan_de_tests.md), section 6) |

## 3. Backlog produit : user stories

Rédigées dans Confluence (page « User Stories – Studia »), chacune avec ses critères d'acceptation.

| ID | User story (résumé) | Priorité | Statut |
|---|---|---|---|
| US-01 | Créer un compte (prénom, nom, e-mail, mot de passe) | Haute | Fait |
| US-02 | Me connecter avec mon e-mail et mon mot de passe | Haute | Fait |
| US-03 | Me déconnecter | Haute | Fait |
| US-04 | Modifier mes informations personnelles | Moyenne | Fait |
| US-05 | Voir la liste des matières disponibles | Haute | Fait |
| US-06 | Choisir une matière avant de démarrer une conversation | Haute | Fait |
| US-07 | Poser une question à l'IA dans ma matière | Haute | Fait |
| US-08 | Que l'IA m'aide à réfléchir sans donner la réponse directement | Haute | Fait |
| US-09 | Enchaîner plusieurs messages dans la même conversation | Haute | Fait |
| US-10 | Que l'IA me recentre si je sors du sujet | Moyenne | Fait |
| US-11 | Voir un message de prévention sur l'usage de l'IA | Haute | Fait |
| US-12 | Accéder à un tableau de bord de mes conversations | Haute | Fait (version simplifiée : une conversation continue par matière) |
| US-13 | Rouvrir une conversation passée | Haute | Fait (version simplifiée, historique rechargé) |
| US-14 | Supprimer une conversation | Moyenne | Reporté en V2 |
| US-15 | Personnaliser le titre d'une conversation | Basse | Reporté en V2 |

**Évolutions ajoutées en cours de projet** (hors liste initiale) : matières personnalisées, import de cours (PDF et texte), durcissement de la sécurité (OWASP), mentions légales et suppression du compte (RGPD), intégrité des données, intégration continue, déploiement HTTPS, sauvegarde et restauration.

**Pourquoi la V2 est reportée.** L'historique multi-conversations (US-14, US-15) demande de repenser le modèle de données : aujourd'hui, un couple (utilisateur, matière) a au plus une conversation. Le reporter était un choix assumé pour garder un socle stable et testé dans les délais.

## 4. Plan de développement et déroulé

Le plan (Confluence, « Plan de développement ») suit les dépendances techniques : fondations, puis fonctionnalités, puis déploiement. Chaque phase est reliée à ses tickets Jira.

| Phase | Contenu | Tickets Jira |
|---|---|---|
| 1. Fondations | Initialisation Django, modèle de données, sécurité de base | KAN-2, KAN-11 |
| 2. Authentification | Inscription, connexion et déconnexion, profil | KAN-3, KAN-4, KAN-18 à KAN-21 |
| 3. Matières | Modèle et administration, sélection | KAN-5, KAN-6, KAN-22, KAN-23 |
| 4. Intégration IA | Client Groq, prompt pédagogique | KAN-7, KAN-25 |
| 5. Conversation | Interface de chat, multi-tours, message de prévention | KAN-8, KAN-24, KAN-26, KAN-28 |
| 6. Historique | Tableau de bord, réouverture (suppression et titre : V2) | KAN-9, KAN-10, KAN-29 à KAN-32 |
| 7. Tests | Tests automatisés, plan de tests, fuzzing, charge | KAN-13 |
| 8. Déploiement | VPS OVH, HTTPS, variables d'environnement, CI | KAN-12 |

**Calendrier réel (historique Git).** Le travail s'est fait par blocs, avec une pause de fin août à début décembre.

| Période | Contenu |
|---|---|
| 11 et 15/06 | Initialisation, structure Django, Bootstrap, page d'accueil |
| 20 et 26/08 | Modèles, tableau de bord, chat avec Groq, import de PDF, matières personnalisées, réglages de production |
| 09/12 | Profil, Docker, sécurité (DOMPurify, mots de passe, déconnexion en POST, anti brute force), CI GitHub Actions, préparation du déploiement |
| 11/12 | Mise en production : correctif des fichiers statiques, HTTPS (Caddy), serveur OVH |
| 19/12 | Chat IA activé, RGPD, intégrité des données, CI avec image Docker, schémas de base de données, jeu d'essai, sauvegarde et restauration, plan de tests, fuzzing, test de charge |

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
| Backlog et suivi des tâches | Jira (projet KAN), tableau Kanban à 5 statuts |
| Documentation | Confluence (cahier des charges, user stories, MCD/MLD, cas d'utilisation, architecture, plan de développement, guide d'installation) et fichiers Markdown versionnés avec le code |
| Gestion du code | Git, dépôt GitHub public |
| Intégration continue | GitHub Actions |
| Conteneurisation | Docker et Docker Compose |
| Hébergement et HTTPS | VPS OVH, Caddy (certificat automatique) |

**Pratique de versionnement, avec ses limites.** Chaque commit décrit un changement cohérent. Une branche `feature/page-accueil` a été utilisée au début ; ensuite, en travaillant seul, j'ai poussé directement sur `main`, la CI jouant le rôle de garde-fou. Dans une équipe, il faudrait des branches par fonctionnalité et des revues de code avant fusion.

## 7. Arbitrages, risques et amélioration continue

| Situation | Décision ou mesure |
|---|---|
| Vérification de l'e-mail à l'inscription : développée puis **retirée** | Sans fournisseur d'e-mail réel, elle n'apportait aucune valeur ; reste une piste de mise en production |
| Mode « pratique de langue » dans le chat : prototypé puis **abandonné** | Cas d'usage pas assez clair |
| Le fournisseur d'IA retire un modèle (août 2026) | Nom du modèle configurable (`GROQ_MODEL`), erreur affichée proprement |
| Échec de `collectstatic` en production (11/12) | Source maps retirées, étape ajoutée à la CI |
| Clé d'API exposée par erreur dans un échange | Clé révoquée et recréée ; règle : les secrets ne sont jamais copiés dans les échanges ni dans le dépôt (`.env.prod` hors Git) |
| Bugs trouvés par fuzzing (4 cas) | Corrigés et couverts par des tests de non-régression ([plan_de_tests.md](plan_de_tests.md)) |
| Perte de données | Sauvegarde `mysqldump` et restauration testée |
| Dépassement du quota de l'IA | Limites de 10 messages par minute et 200 par jour par utilisateur |
| Dépassement du périmètre | Fonctions « historique avancé » reportées en V2 |

## 8. Phase finale jusqu'à la soutenance

Le développement est gelé (sauf bug). Le travail restant suit le même tableau Kanban, avec des jalons hebdomadaires pour garder un rythme régulier.

| Jalon | Dates | Objectif | Tâches |
|---|---|---|---|
| Jalon 1 | 19 au 26/12 | Mettre à jour la documentation et les preuves | Mettre à jour le dossier Confluence (tests, CI, déploiement, RGPD) ; schémas d'architecture et UML ; MCD dessiné ; tests d'acceptation avec 2 ou 3 utilisateurs ; captures d'écran |
| Jalon 2 | 27/12 au 02/01 | Assembler et relire | Dossier complet relu ; documentation de déploiement en anglais ; veille technologique ; corrections issues des tests d'acceptation |
| Jalon 3 | 03 au 05/01 | Préparer la soutenance | Répétitions chronométrées avec démonstration ; questions types (sécurité, RGPD, choix techniques) ; aucun nouveau contenu |

À chaque jalon, une note courte consigne ce qui est fait, ce qui ne l'est pas, et ce qui change ensuite :

| | Jalon 1 | Jalon 2 | Jalon 3 |
|---|---|---|---|
| Tâches terminées | | | |
| Tâches non terminées et pourquoi | | | |
| Ce que je change ensuite | | | |

## 9. Points faibles identifiés

- **Maquettes** : l'interface a été construite directement en HTML et CSS, sans maquette préalable. Des wireframes des écrans principaux (tableau de bord, chat, profil) seront réalisés a posteriori pour documenter les parcours.
- **Revue de code** : projet individuel, donc pas de revue par un pair.
