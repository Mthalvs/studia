# Sécurité de Studia et OWASP Top 10 (édition 2021)

Ce document relie chaque catégorie de l'OWASP Top 10 à ce qui est fait dans Studia, et liste honnêtement ce qui reste à faire.

Légende : ✅ traité · 🟡 partiel · ❌ non traité

## A01 – Broken Access Control

| État | Mesure |
|---|---|
| ✅ | Toutes les pages sensibles sont en `@login_required` (dashboard, profil, chat, upload). |
| ✅ | Les actions qui modifient des données sont en `@require_POST` et protégées par CSRF. |
| ✅ | Isolation entre utilisateurs : les conversations sont filtrées par `utilisateur=request.user`. `_matiere_visible` ne renvoie que les matières communes ou celles de l'utilisateur. Un utilisateur ne peut supprimer que ses propres matières. |
| ✅ | `logout` n'accepte que le POST (avec jeton CSRF) : un site tiers ne peut plus déconnecter l'utilisateur. |

## A02 – Cryptographic Failures

| État | Mesure |
|---|---|
| ✅ | Mots de passe hachés par Django (PBKDF2 + sel), jamais stockés en clair. |
| ✅ | Secrets (`SECRET_KEY`, clé Groq, mot de passe MySQL) dans `.env`, exclu de git et de l'image Docker. |
| ✅ | Hors `DEBUG`, cookies de session et CSRF en `Secure`. |
| 🟡 | Pas encore de HTTPS forcé (`SECURE_SSL_REDIRECT`) ni de HSTS : à activer derrière un reverse proxy TLS. |

## A03 – Injection

| État | Mesure |
|---|---|
| ✅ | **SQL** : uniquement l'ORM Django (requêtes paramétrées), aucune requête brute. |
| ✅ | **XSS** : l'auto-échappement des templates Django est actif. Les données du chat passent par `json_script`. Le Markdown rendu côté navigateur est nettoyé avec **DOMPurify** avant `innerHTML`. Les bibliothèques sont servies en local, pas de CDN. |
| 🟡 | **Injection de prompt (LLM)** : le texte du cours importé est injecté dans le prompt système, donc un PDF piégé peut tenter de détourner l'assistant. Le prompt cadre le comportement et la sortie est nettoyée côté navigateur, mais le risque ne peut pas être supprimé complètement. |

## A04 – Insecure Design

| État | Mesure |
|---|---|
| ✅ | Limites de taille : fichier ≤ 10 Mo, formats PDF/txt uniquement, texte du cours tronqué à 30 000 caractères, historique envoyé à l'IA limité à 20 messages. |
| ✅ | Limitation de débit sur le chat : 10 messages par minute et 200 par jour et par utilisateur (HTTP 429), pour protéger le quota de l'API Groq. Compteurs stockés dans le cache en base, donc partagés entre les workers. |

## A05 – Security Misconfiguration

| État | Mesure |
|---|---|
| ✅ | `DEBUG=False` par défaut. Sans `SECRET_KEY`, l'application refuse de démarrer hors mode debug. |
| ✅ | `ALLOWED_HOSTS` configuré par variable d'environnement. |
| ✅ | Middlewares de sécurité actifs : `SecurityMiddleware`, clickjacking (`X-Frame-Options`), `nosniff`. |
| ✅ | Conteneur exécuté avec un utilisateur non root, build multi-stage, `.dockerignore` (pas de `.env` ni de `.git` dans l'image). |
| ✅ | MySQL n'est plus exposé sur l'hôte : il n'est joignable que par le conteneur de l'application, via le réseau interne de Docker. |
| 🟡 | L'application se connecte encore à MySQL en `root`. À corriger avant la prod avec un utilisateur dédié aux droits limités. |

## A06 – Vulnerable and Outdated Components

| État | Mesure |
|---|---|
| ✅ | Dépendances épinglées dans `requirements.txt`. |
| ✅ | Audit avec `pip-audit --local` : il a détecté des failles connues dans Django 6.0.4 (25), sqlparse, urllib3, certifi, cryptography et anyio. Les versions ont été mises à jour (Django 6.0.11, etc.) et l'audit ne remonte plus rien. |
| 🟡 | L'audit est manuel : à relancer régulièrement, ou à brancher en CI. |

## A07 – Identification and Authentication Failures

| État | Mesure |
|---|---|
| ✅ | Politique de mot de passe Django appliquée à l'inscription et au changement de mot de passe (longueur, mots de passe courants, tout numérique, similarité avec le profil). |
| ✅ | Message de connexion unique « Identifiant ou mot de passe incorrect ». |
| ✅ | Après un changement de mot de passe, la session reste valide (`update_session_auth_hash`). |
| ✅ | Anti brute force : après 5 échecs en 15 minutes sur un identifiant (ou 20 depuis une même IP), la connexion est bloquée (HTTP 429), même avec le bon mot de passe. Un succès remet le compteur à zéro. |
| 🟡 | L'inscription indique si un nom d'utilisateur ou un email existe déjà, ce qui permet d'énumérer des comptes. |
| ❌ | Pas d'authentification multifacteur. |

## A08 – Software and Data Integrity Failures

| État | Mesure |
|---|---|
| ✅ | Bootstrap, marked et DOMPurify sont hébergés en local (pas de script tiers chargé à l'exécution). |
| ✅ | Fichiers statiques versionnés par `CompressedManifestStaticFilesStorage` hors debug. |
| ✅ | Aucune désérialisation de données non fiables (pas de `pickle`). |

## A09 – Security Logging and Monitoring Failures

| État | Mesure |
|---|---|
| ✅ | Les erreurs de l'API IA sont journalisées (`logger.exception`) et le client reçoit un message générique, sans détail technique. |
| ✅ | Les échecs de connexion et les blocages sont journalisés (`logger.warning`, avec identifiant et IP). |
| 🟡 | Pas d'alerte automatique ni de centralisation des logs. |

## A10 – Server-Side Request Forgery

| État | Mesure |
|---|---|
| ✅ | L'application ne récupère aucune URL fournie par l'utilisateur. Le seul appel sortant est vers l'API Groq, avec une destination fixe. |

## Synthèse et priorités

Traité : contrôle d'accès (dont logout en POST), injections (SQL et XSS), mots de passe, configuration de production, exposition de MySQL, dépendances vulnérables, anti brute force, limitation de débit du chat, journalisation des échecs, erreurs.

À faire, par priorité :
1. Utiliser un utilisateur MySQL dédié plutôt que `root` (A05).
2. Activer HTTPS et HSTS lors du déploiement (A02). Derrière un reverse proxy, il faudra aussi lire l'IP réelle du client (`X-Forwarded-For`), sinon la limite par IP s'applique au proxy.
3. Automatiser `pip-audit` (A06) et mettre en place des alertes sur les logs (A09).
4. Authentification multifacteur et anti-énumération à l'inscription (A07).

Vérification technique : `python manage.py check --deploy` liste les réglages de sécurité Django manquants.
