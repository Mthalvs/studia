# Studia

Assistant pédagogique pour élèves et étudiants. Studia aide à comprendre un cours **sans faire le travail à la place de l'élève** : l'assistant IA guide pas à pas, pose des questions et s'appuie sur le cours que l'utilisateur importe.

Projet réalisé dans le cadre du titre professionnel *Concepteur développeur d'applications* (niveau 6).

## Fonctionnalités

- Inscription, connexion (nom d'utilisateur ou email), profil modifiable
- Tableau de bord avec des matières communes et des matières personnalisées
- Chat par matière avec un assistant IA (API Groq), historique conservé
- Import d'un cours (PDF ou texte) pour que l'assistant s'appuie dessus

## Technologies

Python 3.14, Django 6, MySQL 8, Bootstrap, gunicorn + WhiteNoise, Docker, Caddy (HTTPS en production), GitHub Actions.

## Lancer en local (Docker)

```bash
cp .env.example .env     # puis renseigner GROQ_API_KEY, SECRET_KEY, MYSQL_ROOT_PASSWORD, DB_NAME
docker compose up --build
```

L'application est disponible sur http://localhost:8000.

## Tests et qualité

```bash
docker compose exec web python manage.py test studia_app   # 31 tests
ruff check .                                               # qualité du code
```

La CI ([.github/workflows/ci.yml](.github/workflows/ci.yml)) lance ruff, les tests sur un MySQL éphémère et `pip-audit` à chaque push.

## Architecture

```
studia_config/     configuration Django (settings, urls, wsgi)
studia_app/
  models.py        Matiere, Conversation, Message
  views.py         authentification, matières, import de cours, chat IA
  ratelimit.py     limitation de débit (anti brute force, quota du chat)
  templates/       pages HTML
  static/          CSS et bibliothèques locales (vendor/)
  tests.py         tests automatisés
```

## Sécurité

Contrôle d'accès par utilisateur, protection CSRF, validation des mots de passe, anti brute force, limitation du chat, nettoyage du HTML de l'IA (DOMPurify), audit des dépendances. Détail et correspondance avec l'OWASP Top 10 : [securite_owasp.md](securite_owasp.md).

## Documentation

- [DEPLOIEMENT.md](DEPLOIEMENT.md) : mise en production (VPS, HTTPS, sauvegardes, retour arrière)
- [securite_owasp.md](securite_owasp.md) : sécurité et OWASP Top 10
- [tests_studia_app.md](tests_studia_app.md) : explication des tests
