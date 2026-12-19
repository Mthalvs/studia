# Base de données de Studia : MCD, MLD, MPD

SGBD : MySQL 8.0 (moteur InnoDB, jeu de caractères `utf8mb4`). Les tables sont créées par les migrations Django (`studia_app/migrations/0001` à `0007`) ; les structures ci-dessous sont celles relevées sur la base réelle avec `SHOW CREATE TABLE`.

Règles de nommage : noms en minuscules avec `_`, tables de l'application préfixées par `studia_app_`, clés étrangères nommées `<table référencée>_id`.

## 1. Modèle conceptuel de données (MCD)

Quatre entités et quatre associations.

```
 UTILISATEUR ──(0,n)── POSSÉDER ──(0,1)── MATIÈRE
      │                                       │
    (0,n)                                   (0,n)
    OUVRIR                                PORTER SUR
    (1,1)                                   (1,1)
      └────────────── CONVERSATION ───────────┘
                           │ (0,n)
                        CONTENIR
                           │ (1,1)
                        MESSAGE
```

| Entité | Attributs (identifiant souligné par `#`) |
|---|---|
| UTILISATEUR | #id_utilisateur, identifiant, prénom, nom, e-mail, mot de passe (haché), date d'inscription, dernière connexion |
| MATIÈRE | #slug, nom, couleur, initiales, description |
| CONVERSATION | #id_conversation, nom du cours, texte du cours, date de création, date de mise à jour |
| MESSAGE | #id_message, rôle (élève ou Studia), contenu, date de création |

Règles de gestion :
- Une matière est **commune** (sans propriétaire) ou **personnelle** (un seul propriétaire).
- Un utilisateur a **au plus une conversation par matière**. Le cours importé est stocké dans la conversation.
- Supprimer un utilisateur supprime ses matières personnelles, ses conversations et leurs messages (droit à l'effacement, RGPD).

## 2. Modèle logique de données (MLD)

Notation : clé primaire soulignée par `#`, clé étrangère précédée de `→`.

```
UTILISATEUR (#id, identifiant, prénom, nom, e-mail, mot_de_passe, dernière_connexion, date_inscription, actif, staff, superutilisateur)

MATIERE (#slug, nom, couleur, initiales, description, →utilisateur_id [NULL autorisé])

CONVERSATION (#id, nom_du_cours [NULL], texte_du_cours [NULL], date_création, date_mise_à_jour,
              →utilisateur_id, →matiere_slug)
              unicité : (utilisateur_id, matiere_slug)

MESSAGE (#id, rôle, contenu, date_création, →conversation_id)
```

## 3. Modèle physique de données (MPD) : script de création

Extraits réels de la base (réduits à l'essentiel). La table `auth_user` vient de Django.

```sql
CREATE TABLE `auth_user` (
  `id` int NOT NULL AUTO_INCREMENT,
  `password` varchar(128) NOT NULL,
  `last_login` datetime(6) DEFAULT NULL,
  `is_superuser` tinyint(1) NOT NULL,
  `username` varchar(150) NOT NULL,
  `first_name` varchar(150) NOT NULL,
  `last_name` varchar(150) NOT NULL,
  `email` varchar(254) NOT NULL,
  `is_staff` tinyint(1) NOT NULL,
  `is_active` tinyint(1) NOT NULL,
  `date_joined` datetime(6) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `username` (`username`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE `studia_app_matiere` (
  `slug` varchar(50) NOT NULL,
  `nom` varchar(100) NOT NULL,
  `couleur` varchar(20) NOT NULL,
  `initiales` varchar(10) NOT NULL,
  `description` varchar(255) NOT NULL,
  `utilisateur_id` int DEFAULT NULL,
  PRIMARY KEY (`slug`),
  KEY `studia_app_matiere_utilisateur_id` (`utilisateur_id`),
  CONSTRAINT `studia_app_matiere_utilisateur_fk` FOREIGN KEY (`utilisateur_id`) REFERENCES `auth_user` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE `studia_app_conversation` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `utilisateur_id` int NOT NULL,
  `matiere_id` varchar(50) NOT NULL,
  `cours_nom` varchar(255) DEFAULT NULL,
  `cours_texte` longtext,
  PRIMARY KEY (`id`),
  UNIQUE KEY `conversation_unique_par_utilisateur_matiere` (`utilisateur_id`,`matiere_id`),
  KEY `studia_app_conversation_matiere_id` (`matiere_id`),
  CONSTRAINT `studia_app_conversation_matiere_fk` FOREIGN KEY (`matiere_id`) REFERENCES `studia_app_matiere` (`slug`),
  CONSTRAINT `studia_app_conversation_utilisateur_fk` FOREIGN KEY (`utilisateur_id`) REFERENCES `auth_user` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE `studia_app_message` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `role` varchar(10) NOT NULL,
  `contenu` longtext NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `conversation_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  KEY `studia_app_message_conversation_id` (`conversation_id`),
  CONSTRAINT `studia_app_message_conversation_fk` FOREIGN KEY (`conversation_id`) REFERENCES `studia_app_conversation` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
```

Pour obtenir le script complet et exact d'une migration : `python manage.py sqlmigrate studia_app 0007`.

Les autres tables de la base (sessions, permissions, journal d'administration, cache, historique des migrations) sont créées par Django et ne contiennent pas de données métier.

## 4. Intégrité, sécurité et confidentialité des données

**Intégrité**
- Clés primaires sur toutes les tables, clés étrangères entre elles.
- `UNIQUE (utilisateur_id, matiere_id)` sur les conversations (migration 0007) : repéré lors de la modélisation, il empêche les doublons en cas de requêtes simultanées.
- `UNIQUE (username)` sur les utilisateurs.
- L'écriture d'un échange du chat (question, réponse, mise à jour de la conversation) se fait dans une transaction : tout ou rien.

**Points d'attention connus**
- L'unicité de l'**e-mail** n'est pas garantie par la base (comportement par défaut du modèle utilisateur de Django) : elle est vérifiée par l'application, à l'inscription et dans le profil.
- La **suppression en cascade** est réalisée par l'ORM Django, pas par la base (les clés étrangères n'ont pas de `ON DELETE CASCADE`). Une suppression directe en SQL d'un utilisateur est donc refusée tant que ses conversations existent, ce qui protège contre une suppression accidentelle.

**Sécurité**
- Les mots de passe ne sont jamais stockés en clair (hachage Django).
- L'application se connecte avec un compte MySQL dédié (`DB_USER`), qui n'a de droits que sur la base `studia_db` (comportement de l'image officielle MySQL pour la variable `MYSQL_USER`) ; le compte `root` n'est utilisé que pour les sauvegardes.
- Le port MySQL n'est pas exposé à l'extérieur du réseau Docker.
- Toutes les requêtes passent par l'ORM (requêtes paramétrées), ce qui protège contre l'injection SQL.

## 5. Jeu d'essai

Un jeu d'essai complet se charge dans une **base de test** avec `python manage.py charger_jeu_essai`. La commande refuse de s'exécuter si le nom de la base ne contient pas « essai » ou « test » : elle ne peut pas toucher à la base de production. Elle est rejouable (aucun doublon).

| Contenu | Quantité | Détail |
|---|---|---|
| Utilisateurs | 4 | `lea.martin`, `hugo.bernard`, `sara.benali`, `nouveau.venu` (mot de passe de test commun) |
| Matières | 10 | 8 communes (créées par la migration 0003) et 2 personnelles (Espagnol, Guitare) |
| Conversations | 5 | 2 avec un cours importé, 3 sans |
| Messages | 18 | échanges élève / assistant |

Cas limites couverts : un utilisateur sans aucune conversation, un message très long (environ 2 000 caractères), des accents et un émoji (jeu de caractères `utf8mb4`), un message contenant du HTML (`<script>`) pour vérifier qu'il est affiché comme du texte, et deux utilisateurs qui discutent de la même matière.

Le script `scripts/jeu_essai.sh` automatise tout le cycle : création de la base de test, migrations, chargement, **sauvegarde** dans `jeu_essai/jeu_essai.sql`, **restauration** dans une seconde base, puis contrôle que les deux bases donnent les mêmes comptes (4 utilisateurs, 10 matières, 5 conversations, 18 messages). La sauvegarde ne contient que des données fictives.

## 6. Sauvegarde et restauration

Procédure : [DEPLOIEMENT.md](DEPLOIEMENT.md), section « Sauvegarde et restauration de la base ».

Test réalisé en production le 19/12/2026 : sauvegarde avec `mysqldump` (22 Ko), restauration dans une base temporaire `test_restauration`, contrôle (14 tables et 1 utilisateur retrouvés), puis suppression de la base de test. Une copie de la sauvegarde est conservée hors du serveur.
