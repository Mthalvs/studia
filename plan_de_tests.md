# Plan de tests et compte rendu : Studia

Version du 19/12/2026. Application testée : Studia (Django 6, MySQL 8, déployée sur https://studia.ovh). Ce document est à la fois le **plan de tests** (ce qui est testé, comment, sur quel environnement) et le **compte rendu** (ce qui a été exécuté et obtenu).

## 1. Stratégie de test

| Niveau | Objectif | Outil | Où et quand |
|---|---|---|---|
| Unitaire et intégration | Vérifier chaque vue et son interaction avec la base | Tests Django (`python manage.py test studia_app`), base MySQL temporaire | À chaque push (CI GitHub Actions) et en local |
| Non-régression | S'assurer qu'une correction ne casse rien | Les mêmes 50 tests, relancés à chaque push | CI |
| Sécurité | Vérifier les protections (authentification, CSRF, contrôle d'accès, limitation de débit, entrées hostiles) | Tests automatiques, **fuzzing** et vérifications en conditions réelles (`curl`) | CI + session de test du 19/12/2026 |
| Charge | Mesurer le comportement sous forte affluence | `scripts/test_charge.py` | Instance de test locale |
| Acceptation | Faire valider le parcours par de vrais utilisateurs | Scénarios de la section 6 | **À réaliser** (non encore faite) |
| Qualité du code | Détecter les erreurs avant exécution | `ruff`, `manage.py check`, `pip-audit` (dépendances vulnérables) | CI |

Les appels à l'API d'intelligence artificielle (Groq) sont **simulés** dans les tests automatiques : un test ne doit ni dépendre d'un service externe ni consommer de quota.

## 2. Environnements de test

| Environnement | Description | Usage |
|---|---|---|
| Intégration continue | Machine GitHub Actions, MySQL 8 en service, Python 3.14, configuration jetable | Exécution automatique des tests, de la qualité de code, de l'audit des dépendances, construction et contrôle de l'image Docker |
| Développement local | `docker compose up` : même image Docker et même MySQL qu'en production | Tests manuels, charge, sécurité |
| Base de test avec jeu d'essai | Base `studia_jeu_essai` chargée par `charger_jeu_essai` (4 utilisateurs, 10 matières, 5 conversations, 18 messages), sauvegardée et restaurable (`scripts/jeu_essai.sh`) | Tests de charge et de sécurité avec des données réalistes |
| Production | https://studia.ovh (VPS OVH) | Vérifications non destructives uniquement (en-têtes, ports, parcours) |

La base de production n'est jamais utilisée pour les tests : la commande de chargement du jeu d'essai refuse toute base dont le nom ne contient pas « essai » ou « test ».

## 3. Couverture fonctionnelle : tests automatiques (50)

Tous les tests sont dans `studia_app/tests.py`. L'explication détaillée de chacun est dans [tests_studia_app.md](tests_studia_app.md).

| Fonctionnalité | Tests | Cas couverts |
|---|---|---|
| Pages publiques | 1 | Accueil accessible |
| Inscription | 1 + 2 | Création du compte ; refus des champs absents, e-mail invalide, valeurs trop longues |
| Connexion | 2 | Succès et redirection ; échec avec message |
| Accès protégé | 2 | Tableau de bord et chat refusés sans connexion |
| Profil | 5 + 1 | Modification, e-mail déjà pris, mots de passe différents, session conservée ; prénom trop long refusé |
| Mots de passe | 2 | Refus d'un mot de passe faible (inscription et profil) |
| Déconnexion | 2 | Refusée en GET, effective en POST |
| Limitation de débit | 3 | Blocage après échecs de connexion, remise à zéro après succès, limite de messages du chat |
| Mentions légales (RGPD) | 2 | Page publique avec éditeur et contact ; aucune ressource externe sur les pages publiques |
| Suppression du compte | 4 | Mauvais mot de passe refusé ; effacement complet des données ; POST et connexion exigés ; essais limités |
| Intégrité des données | 3 + 1 | Une seule conversation par utilisateur et matière ; deux utilisateurs sur la même matière ; transaction annulée en cas d'erreur du chat |
| Matières | 4 + 1 | Ajout, couleur hors palette, suppression et accès refusés sur la matière d'un autre ; nom très long |
| Import de cours | 6 + 1 | TXT, PDF, format refusé, fichier trop gros, vide, retrait du cours ; PDF corrompu refusé proprement |
| Chat | 2 | Création de la conversation, matière invalide |
| Déploiement | 1 | Adresse IP du client lue derrière le proxy |
| Jeu d'essai | 2 | Chargement rejouable ; refus sur une base qui n'est pas de test |
| Tests aléatoires (fuzzing) | 2 | Voir section 4.2 |

## 4. Tests de sécurité

### 4.1 Vérifications en conditions réelles (19/12/2026)

Attaques simulées avec `curl` contre l'instance de test ; exposition réseau relevée sur la production.

| # | Test | Résultat attendu | Résultat obtenu |
|---|---|---|---|
| 1 | Accéder au tableau de bord, au profil et au chat sans être connecté | Redirection vers la connexion | ✅ 302 vers `/login/` |
| 2 | Envoyer le formulaire de connexion sans jeton CSRF | Refus | ✅ 403 |
| 3 | Un utilisateur demande la matière personnelle d'un autre | Pas d'accès | ✅ 302 vers le tableau de bord ; sa propre matière : 200 |
| 4 | Se déconnecter par un simple lien (GET) | Refus | ✅ 405 |
| 5 | Injection SQL dans l'identifiant de connexion | Pas d'erreur, pas de connexion | ✅ 200, formulaire réaffiché |
| 6 | 7 tentatives de connexion avec un mauvais mot de passe | Blocage après 5 échecs | ✅ 200 aux tentatives 1 à 5, **429** aux tentatives 6 et 7 |
| 7 | Ports ouverts sur le serveur de production | Seulement SSH, HTTP, HTTPS | ✅ 22, 80, 443 ouverts ; 3306 (MySQL), 8000, 2019 (administration Caddy), 5432 fermés |
| 8 | En-têtes de la réponse HTTPS | Protections présentes | ✅ HSTS, `nosniff`, `X-Frame-Options: DENY`, cookie `Secure`, `Referrer-Policy` |

Correspondance avec l'OWASP Top 10 : voir [securite_owasp.md](securite_owasp.md).

### 4.2 Tests aléatoires (fuzzing)

Deux tests injectent des entrées hostiles (chaînes vides, 10 000 caractères, `' OR '1'='1`, `<script>`, `../../etc/passwd`, octet nul, Unicode et émoji, chaînes aléatoires à graine fixe, corps JSON invalides, faux fichiers PDF et texte binaire) dans tous les formulaires et points d'API, et vérifient qu'**aucune requête ne provoque d'erreur serveur (5xx)**.

**Anomalies trouvées et corrigées :**

| Anomalie | Cause | Correction | Test de non-régression |
|---|---|---|---|
| Import d'un faux PDF : erreur 500 | Exception du lecteur PDF non gérée | Message « PDF illisible ou corrompu » (400) | `test_import_pdf_corrompu_refuse_proprement` |
| Prénom de plus de 150 caractères dans le profil : erreur 500 | Valeur trop longue pour la colonne MySQL | Validation des longueurs et du format d'e-mail avant écriture | `test_profil_prenom_trop_long_refuse_sans_erreur_serveur` |
| Nom de matière très long : erreur 500 | Identifiant (`slug`) généré dépassant 50 caractères | Troncature du nom et du `slug` | `test_ajout_matiere_nom_tres_long_ne_plante_pas` |
| Inscription sans certains champs : erreur 500 (repérée en relisant le code) | `None.strip()` sur un champ absent | Valeurs par défaut vides, puis validation | `test_inscription_sans_champs_ne_plante_pas` |

### 4.3 Limites de sécurité connues

- **Pas d'en-tête `Content-Security-Policy`.** Les pages utilisent des scripts intégrés (Vue), ce qui limiterait l'intérêt d'une politique stricte ; amélioration possible en les déplaçant dans des fichiers.
- **HSTS réglé à 1 heure** (valeur prudente du premier déploiement). Passage à 1 an prévu : variable `HSTS_SECONDS=31536000`.
- **SSH par mot de passe** sur le serveur. Durcissement possible : clés SSH uniquement et blocage des tentatives répétées (`fail2ban`).
- **Rendu du HTML dans le chat** (protection DOMPurify) : vérifié par lecture du code, mais **pas encore par un test automatisé dans un navigateur**.
- **Accessibilité (RGAA)** : pas d'audit réalisé à ce jour.

## 5. Test de charge

**Méthode.** Le script `scripts/test_charge.py` se connecte avec un compte du jeu d'essai, puis envoie des requêtes simultanées sur six pages (3 publiques, 3 protégées) et mesure erreurs, débit et temps de réponse (médiane, 95e centile, maximum). Test lancé le 19/12/2026 sur une instance **locale** (Docker, 3 processus gunicorn), pas sur la production.

| Page | 20 utilisateurs simultanés : req/s, médiane, p95 | 100 utilisateurs simultanés : req/s, médiane, p95 | Erreurs |
|---|---|---|---|
| Accueil `/` | 2 546 · 7 ms · 9 ms | 2 492 · 32 ms · 54 ms | 0 |
| Connexion `/login/` | 3 284 · 6 ms · 8 ms | 1 942 · 43 ms · 84 ms | 0 |
| Mentions légales | 3 343 · 6 ms · 7 ms | 2 120 · 31 ms · 55 ms | 0 |
| Tableau de bord (connecté) | 547 · 35 ms · 43 ms | 476 · 206 ms · 230 ms | 0 |
| Chat (connecté) | 627 · 31 ms · 35 ms | 535 · 174 ms · 252 ms | 0 |
| Profil (connecté) | 874 · 22 ms · 27 ms | 773 · 125 ms · 172 ms | 0 |

**Analyse.** Aucune erreur sur 3 600 puis 6 000 requêtes. Les pages protégées sont plus lentes (accès à la base) mais restent sous 260 ms à 100 utilisateurs simultanés. Le temps augmente avec la concurrence parce que seuls 3 processus répondent en parallèle : la montée en charge passerait par plus de processus ou de machines.

**Limites.** Machine de développement, données du jeu d'essai (petit volume). L'envoi de messages au chat n'est pas chargé : il dépend de l'API externe Groq et il est volontairement limité (10 messages par minute et 200 par jour et par utilisateur).

## 6. Tests d'acceptation (à réaliser)

À faire avec 2 ou 3 personnes qui n'ont pas développé l'application, sur https://studia.ovh. Compléter le tableau, sans corriger leurs remarques pendant le test.

| # | Scénario | Résultat attendu | Testeur | Résultat | Remarques |
|---|---|---|---|---|---|
| A1 | Créer un compte puis se connecter | Arrivée sur le tableau de bord | | | |
| A2 | Créer une matière personnalisée | Matière visible sur le tableau de bord | | | |
| A3 | Importer un cours (PDF) dans une matière | Nom du cours affiché dans le chat | | | |
| A4 | Poser une question sur le cours | L'assistant guide sans donner la réponse finale | | | |
| A5 | Modifier son profil et son mot de passe | Informations enregistrées, toujours connecté | | | |
| A6 | Lire les mentions légales | Éditeur, données et droits compris | | | |
| A7 | Supprimer son compte | Retour à l'accueil, connexion impossible ensuite | | | |

## 7. Compte rendu d'exécution

| Contrôle | Résultat | Date |
|---|---|---|
| Tests automatiques | **50 / 50 réussis** | 19/12/2026 |
| Qualité du code (`ruff`) | Aucune erreur | 19/12/2026 |
| Intégration continue (GitHub Actions) | Verte, y compris construction et contrôle de l'image Docker | 19/12/2026 |
| Audit des dépendances (`pip-audit`) | Aucune vulnérabilité connue | à chaque push |
| Vérifications de sécurité en conditions réelles | 8 / 8 conformes | 19/12/2026 |
| Fuzzing | 4 anomalies trouvées, corrigées, couvertes par des tests | 19/12/2026 |
| Test de charge | 0 erreur à 100 utilisateurs simultanés | 19/12/2026 |
| Sauvegarde et restauration | Restauration validée en production (14 tables, 1 utilisateur) et sur le jeu d'essai (4, 10, 5, 18) | 19/12/2026 |
| Acceptation par des utilisateurs | À réaliser | |

## 8. Reproduire les tests

```bash
# Tests automatiques (environnement de développement lancé avec docker compose up -d)
docker compose exec web python manage.py test studia_app

# Qualité du code
ruff check .

# Jeu d'essai : création, chargement, sauvegarde, restauration, contrôle
./scripts/jeu_essai.sh

# Charge (contre une instance de TEST uniquement)
python3 scripts/test_charge.py http://localhost:8001 lea.martin EssaiStudia2026 600 20
```

## 9. Veille liée aux tests et à la sécurité

Sources suivies : annonces de sécurité de Django, guide de test OWASP, rapports `pip-audit` de la CI, notes de version de Groq. Exemple concret : le modèle d'IA initial a été retiré par Groq en août 2026 ; le nom du modèle est désormais configurable (`GROQ_MODEL`) pour qu'un tel changement ne demande plus de modifier le code.
