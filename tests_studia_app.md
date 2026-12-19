# Explication des tests de `studia_app`

Ce fichier explique ce que vérifie `studia_app/tests.py` (classe `StudiaTests`, 50 tests au 19/12/2026 : la liste complète par fonctionnalité est dans [plan_de_tests.md](plan_de_tests.md)).

## Lancer les tests

```bash
python manage.py test studia_app
# ou, avec Docker :
docker compose exec web python manage.py test studia_app
```

Django crée une base de données temporaire pour les tests puis la supprime : les vraies données ne sont pas touchées.

## Préparation (`setUp`)

Avant chaque test, un utilisateur `matheo` (mot de passe `12345678`) est créé avec `create_user`. Chaque test repart d'une base propre.

## Pages publiques

| Test | Ce qu'il vérifie |
|---|---|
| `test_accueil_accessible` | La page d'accueil répond `200`. |

## Inscription

| Test | Ce qu'il vérifie |
|---|---|
| `test_inscription_cree_compte` | Un `POST` sur `register` redirige vers `login` et crée l'utilisateur en base. |

## Connexion

| Test | Ce qu'il vérifie |
|---|---|
| `test_connexion_redirige_dashboard` | Bons identifiants : redirection vers le dashboard. |
| `test_connexion_invalide_affiche_erreur` | Mauvais mot de passe : message d'erreur « incorrect ». |

## Accès protégés (`login_required`)

| Test | Ce qu'il vérifie |
|---|---|
| `test_dashboard_necessite_connexion` | Sans connexion, `/dashboard/` redirige vers `/login/?next=/dashboard/`. |
| `test_chat_necessite_connexion` | Sans connexion, le chat redirige vers le login. |

## Chat

| Test | Ce qu'il vérifie |
|---|---|
| `test_chat_cree_conversation_en_db` | Ouvrir le chat d'une matière crée une `Conversation` pour l'utilisateur. |
| `test_chat_matiere_invalide_redirige` | Une matière inconnue renvoie vers le dashboard. |

## Profil

| Test | Ce qu'il vérifie |
|---|---|
| `test_profil_necessite_connexion` | Sans connexion, `/profil/` redirige vers le login. |
| `test_profil_modifie_infos` | Prénom, nom et email sont bien enregistrés après un `POST`. |
| `test_profil_email_deja_utilise` | Un email déjà pris par un autre compte est refusé (« déjà utilisé »). |
| `test_profil_mots_de_passe_differents` | Si les deux mots de passe diffèrent, l'erreur s'affiche et l'ancien mot de passe reste valide. |
| `test_profil_changement_mdp_garde_session` | Après un changement de mot de passe, le nouveau est valide et l'utilisateur reste connecté (`update_session_auth_hash`). |

## Matières personnalisées

| Test | Ce qu'il vérifie |
|---|---|
| `test_ajout_matiere_perso` | Une matière créée appartient à l'utilisateur et reçoit un slug propre. |
| `test_ajout_matiere_couleur_hors_palette_remplacee` | Une couleur hors palette (valeur piégée) est remplacée par une couleur autorisée. |
| `test_suppression_matiere_d_un_autre_interdite` | On ne peut pas supprimer la matière d'un autre utilisateur. |
| `test_chat_d_une_matiere_d_un_autre_redirige` | On ne peut pas ouvrir le chat de la matière d'un autre. |

## Import de cours

| Test | Ce qu'il vérifie |
|---|---|
| `test_import_cours_txt` | Un fichier texte est importé et son contenu stocké. |
| `test_import_cours_pdf` | Un PDF est lu (PyMuPDF) et son texte stocké. |
| `test_import_cours_format_refuse` | Un format non autorisé (`.exe`) est refusé (400). |
| `test_import_cours_trop_gros_refuse` | Un fichier de plus de 10 Mo est refusé (400). |
| `test_import_cours_vide_refuse` | Un fichier sans texte est refusé (400). |
| `test_retirer_cours` | Le cours importé peut être retiré de la conversation. |

## Sécurité : validation des mots de passe

| Test | Ce qu'il vérifie |
|---|---|
| `test_inscription_refuse_mot_de_passe_faible` | Un mot de passe trop court ou trop simple est refusé à l'inscription (validateurs Django). |
| `test_profil_refuse_mot_de_passe_faible` | Même règle au changement de mot de passe, l'ancien reste valide. |

## Sécurité : déconnexion

| Test | Ce qu'il vérifie |
|---|---|
| `test_logout_refuse_get` | `GET /logout/` renvoie `405` et la session reste ouverte. |
| `test_logout_post_deconnecte` | Un `POST` déconnecte et redirige vers l'accueil. |

## Sécurité : limitation de débit

Le cache est vidé dans `setUp` pour que les compteurs d'un test n'influencent pas les autres.

| Test | Ce qu'il vérifie |
|---|---|
| `test_login_bloque_apres_echecs_repetes` | Après 5 échecs, la connexion renvoie `429`, même avec le bon mot de passe. |
| `test_login_reussi_reinitialise_compteur` | Une connexion réussie remet le compteur d'échecs à zéro. |
| `test_chat_limite_de_debit` | L'API Groq est simulée (`patch`) : 10 messages passent, les suivants reçoivent `429`. |

## Déploiement

| Test | Ce qu'il vérifie |
|---|---|
| `test_ip_client_lue_derriere_proxy` | Derrière le proxy, l'IP vient de `X-Forwarded-For` ; sinon de `REMOTE_ADDR`. |

## Résumé

Les tests couvrent : accueil, inscription, connexion, protection des pages par authentification, création des conversations du chat et gestion du profil (modification des infos, unicité de l'email, changement de mot de passe) et validation de la robustesse des mots de passe.
