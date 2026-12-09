# Déploiement de Studia

Procédure de mise en production sur un VPS Linux avec Docker.

## Environnements

| Environnement | Commande | Base de données | HTTPS | Usage |
|---|---|---|---|---|
| Développement | `docker compose up --build` | MySQL local (conteneur, non exposé) | non | coder et tester |
| Tests (CI) | GitHub Actions (`.github/workflows/ci.yml`) | MySQL éphémère | non | ruff, tests, pip-audit à chaque push |
| Production | `docker compose -f docker-compose.prod.yml --env-file .env.prod up -d --build` | MySQL, utilisateur dédié | oui (Caddy) | utilisateurs |

## Architecture de production

```
Internet ──443──> Caddy (HTTPS auto) ──> web (gunicorn, Django) ──> db (MySQL 8)
                  seul port ouvert        non exposé                 non exposé
```

- Seul Caddy publie des ports (80 et 443). L'application et la base ne sont joignables que sur le réseau interne de Docker.
- L'application se connecte à MySQL avec un utilisateur dédié (`DB_USER`), pas avec `root`.
- Caddy transmet l'IP réelle du client dans `X-Forwarded-For` (écrasée par lui, donc non falsifiable). L'application la lit pour la limitation des tentatives de connexion.

## Prérequis

- Un VPS Linux avec Docker et le plugin Compose installés.
- Un nom de domaine dont l'enregistrement DNS (A, et AAAA si IPv6) pointe vers l'IP du serveur.
- Les ports 80 et 443 ouverts sur le pare-feu (le 80 sert à Let's Encrypt et à la redirection vers HTTPS).
- Une clé d'API Groq.

## Premier déploiement

1. Récupérer le code :
   ```bash
   git clone <url-du-depot> studia && cd studia
   ```
2. Créer la configuration (jamais commitée) :
   ```bash
   cp .env.prod.example .env.prod
   python3 -c "import secrets; print(secrets.token_urlsafe(64))"   # valeur de SECRET_KEY
   nano .env.prod   # DOMAIN, SECRET_KEY, GROQ_API_KEY, DB_PASSWORD, MYSQL_ROOT_PASSWORD
   chmod 600 .env.prod
   ```
   Utiliser des mots de passe longs et différents pour `DB_PASSWORD` et `MYSQL_ROOT_PASSWORD`.
3. Lancer :
   ```bash
   docker compose -f docker-compose.prod.yml --env-file .env.prod up -d --build
   ```
   Au démarrage, le conteneur `web` exécute automatiquement `migrate`, `createcachetable` et `collectstatic`, puis lance gunicorn.
4. Vérifier :
   ```bash
   docker compose -f docker-compose.prod.yml --env-file .env.prod ps
   docker compose -f docker-compose.prod.yml --env-file .env.prod logs web --tail 30
   curl -I https://<DOMAIN>/login/    # 200
   ```
   Le premier certificat peut demander quelques dizaines de secondes (`logs caddy`).

## Mise à jour

```bash
git pull
docker compose -f docker-compose.prod.yml --env-file .env.prod up -d --build
```

Les migrations sont appliquées au démarrage. Les données (volume `studia_db_data`) sont conservées.

## Retour arrière

```bash
git log --oneline            # repérer le dernier commit stable
git checkout <commit-stable>
docker compose -f docker-compose.prod.yml --env-file .env.prod up -d --build
```

Si une migration a modifié le schéma, restaurer d'abord la sauvegarde faite avant la mise à jour (voir ci-dessous).

## Sauvegarde et restauration de la base

Sauvegarde (à faire avant chaque mise à jour, et à planifier avec `cron`) :
```bash
docker compose -f docker-compose.prod.yml --env-file .env.prod exec -T db \
  sh -c 'mysqldump -uroot -p"$MYSQL_ROOT_PASSWORD" --single-transaction "$MYSQL_DATABASE"' \
  > sauvegarde_$(date +%F).sql
```

Restauration :
```bash
docker compose -f docker-compose.prod.yml --env-file .env.prod exec -T db \
  sh -c 'mysql -uroot -p"$MYSQL_ROOT_PASSWORD" "$MYSQL_DATABASE"' < sauvegarde_AAAA-MM-JJ.sql
```

Conserver les sauvegardes hors du serveur.

## Checklist avant ouverture au public

- [ ] `DEBUG` vaut `False` en production (forcé par `docker-compose.prod.yml`).
- [ ] `SECRET_KEY` est unique et aléatoire (l'application refuse de démarrer sans elle).
- [ ] `https://<DOMAIN>` répond, et `http://` redirige vers `https://`.
- [ ] `python manage.py check --deploy` ne signale plus que HSTS long et `SECURE_SSL_REDIRECT` (la redirection est faite par Caddy).
- [ ] Inscription, connexion, import d'un cours, message au chat : parcours testé en production.
- [ ] Le blocage après 5 échecs de connexion fonctionne.
- [ ] Port 3306 de MySQL non joignable depuis l'extérieur (`nmap -p 3306 <ip>`).
- [ ] Une sauvegarde a été faite et la restauration a été testée sur un autre environnement.
- [ ] `.env.prod` absent du dépôt (`git status`).

## Après le déploiement

- HSTS démarre à 1 heure (`HSTS_SECONDS`, 3600 par défaut). Une fois HTTPS validé, passer à `31536000` (1 an) dans `.env.prod`.
- Relancer `pip-audit` régulièrement (la CI le fait à chaque push).
- Surveiller les journaux : `docker compose ... logs -f web` (échecs de connexion, erreurs de l'API IA).

## Dépannage

| Symptôme | Cause probable | Action |
|---|---|---|
| `CSRF verification failed` à la connexion | `CSRF_TRUSTED_ORIGINS` ne correspond pas au domaine | vérifier `DOMAIN` dans `.env.prod` |
| `Bad Request (400)` | domaine absent de `ALLOWED_HOSTS` | idem |
| Caddy n'obtient pas de certificat | DNS non propagé ou ports 80/443 fermés | `logs caddy`, vérifier le pare-feu |
| `web` redémarre en boucle | MySQL pas prêt ou mauvais mot de passe | `logs web`, vérifier `DB_*` |
| Tout le monde bloqué après quelques erreurs | IP du proxy vue à la place du client | vérifier `BEHIND_PROXY=True` et le `Caddyfile` |
