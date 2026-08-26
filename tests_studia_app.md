# Explication des tests de `studia_app`

Ce fichier explique ce que vérifie le fichier `studia_app/tests.py`.

## Objectif général

Les tests vérifient que les fonctionnalités principales liées à l'authentification fonctionnent correctement :

- afficher la page d'accueil ;
- créer un nouvel utilisateur ;
- connecter un utilisateur existant.

## Classe `AuthTests`

La classe `AuthTests` regroupe les tests liés à l'accueil, l'inscription et la connexion.

Elle hérite de `TestCase`, une classe fournie par Django qui permet de tester l'application avec une base de données temporaire.

## Test `test_home_page`

Ce test vérifie que la page d'accueil fonctionne.

Il envoie une requête vers l'URL nommée `home`, puis vérifie que le serveur répond avec le code `200`.

Un code `200` signifie que la page s'affiche correctement.

## Test `test_register_user`

Ce test vérifie qu'un utilisateur peut s'inscrire.

Il envoie un formulaire en `POST` vers l'URL `register` avec :

- un nom d'utilisateur ;
- un email ;
- un mot de passe ;
- une confirmation du mot de passe.

Ensuite, le test vérifie qu'un utilisateur a bien été créé dans la base de données avec :

```python
User.objects.count()
```

Si le résultat est `1`, cela veut dire que l'inscription a fonctionné.

## Test `test_login_user`

Ce test vérifie qu'un utilisateur existant peut se connecter.

Il commence par créer un utilisateur de test avec `create_user`.

Ensuite, il envoie une requête `POST` vers l'URL `login` avec :

- l'identifiant `matheo` ;
- le mot de passe `12345678`.

Le test vérifie ensuite que la réponse a le code `302`.

Un code `302` signifie que Django redirige l'utilisateur après la connexion. Dans ton cas, cela veut dire que la connexion a réussi et que l'utilisateur est redirigé vers une autre page.

## Résumé

Ces tests permettent de vérifier rapidement que :

- la page d'accueil est accessible ;
- l'inscription crée bien un utilisateur ;
- la connexion fonctionne pour un utilisateur déjà inscrit.
