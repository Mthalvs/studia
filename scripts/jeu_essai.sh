#!/bin/sh
# Crée une base de TEST, y charge le jeu d'essai, la sauvegarde dans jeu_essai/jeu_essai.sql,
# puis prouve que la sauvegarde est restaurable (restauration dans une seconde base de test).
# À lancer depuis la racine du projet, avec `docker compose up -d` (environnement de développement).
set -e

SQL='mysql -uroot -p"$MYSQL_ROOT_PASSWORD"'
dc() { docker compose "$@"; }
mysql_exec() { dc exec -T db sh -c "$SQL $1" 2>&1 | grep -v 'Using a password' || true; }

echo "1/5 Création de la base de test"
mysql_exec '-e "DROP DATABASE IF EXISTS studia_jeu_essai; CREATE DATABASE studia_jeu_essai CHARACTER SET utf8mb4"'

echo "2/5 Création des tables (migrations) et chargement du jeu d'essai"
dc exec -T -e DB_NAME=studia_jeu_essai web python manage.py migrate --noinput | tail -1
dc exec -T -e DB_NAME=studia_jeu_essai web python manage.py charger_jeu_essai

echo "3/5 Sauvegarde dans jeu_essai/jeu_essai.sql"
dc exec -T db sh -c "mysqldump -uroot -p\"\$MYSQL_ROOT_PASSWORD\" --single-transaction --no-tablespaces studia_jeu_essai" 2>/dev/null > jeu_essai/jeu_essai.sql
ls -lh jeu_essai/jeu_essai.sql

echo "4/5 Restauration dans une seconde base de test"
mysql_exec '-e "DROP DATABASE IF EXISTS studia_jeu_essai_restaure; CREATE DATABASE studia_jeu_essai_restaure CHARACTER SET utf8mb4"'
dc exec -T db sh -c "$SQL studia_jeu_essai_restaure" < jeu_essai/jeu_essai.sql 2>&1 | grep -v 'Using a password' || true

echo "5/5 Contrôle : base d'origine et base restaurée doivent donner les mêmes comptes"
for base in studia_jeu_essai studia_jeu_essai_restaure; do
  echo "--- $base"
  mysql_exec "-N -e \"SELECT 'utilisateurs', COUNT(*) FROM $base.auth_user UNION ALL SELECT 'matieres', COUNT(*) FROM $base.studia_app_matiere UNION ALL SELECT 'conversations', COUNT(*) FROM $base.studia_app_conversation UNION ALL SELECT 'messages', COUNT(*) FROM $base.studia_app_message\""
done
mysql_exec '-e "DROP DATABASE studia_jeu_essai_restaure"'
echo "Terminé. La base studia_jeu_essai est conservée ; jeu_essai/jeu_essai.sql est la sauvegarde."
