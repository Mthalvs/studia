# Commandes Git de base

## Verifier l'etat du projet

```bash
git status
```

Affiche les fichiers modifies, ajoutes ou supprimes.

## Voir les changements

```bash
git diff
```

Affiche les modifications qui ne sont pas encore ajoutees au commit.

```bash
git diff --staged
```

Affiche les modifications deja ajoutees avec `git add`.

## Ajouter des fichiers

```bash
git add nom_du_fichier
```

Ajoute un fichier precis au prochain commit.

```bash
git add .
```

Ajoute tous les fichiers modifies au prochain commit.

## Faire un commit

```bash
git commit -m "Message du commit"
```

Enregistre les modifications dans l'historique Git.

Exemple :

```bash
git commit -m "Ajout des tests de base"
```

## Voir l'historique

```bash
git log
```

Affiche l'historique complet des commits.

```bash
git log --oneline
```

Affiche l'historique en version courte.

## Travailler avec les branches

```bash
git branch
```

Affiche les branches existantes.

```bash
git branch nom_de_la_branche
```

Cree une nouvelle branche.

```bash
git checkout nom_de_la_branche
```

Change de branche.

```bash
git checkout -b nom_de_la_branche
```

Cree une nouvelle branche et se place dessus directement.

## Envoyer les changements sur GitHub

```bash
git push
```

Envoie les commits locaux vers le depot distant.

```bash
git push origin nom_de_la_branche
```

Envoie une branche precise vers le depot distant.

## Recuperer les changements depuis GitHub

```bash
git pull
```

Recupere les derniers changements du depot distant et les applique au projet.

```bash
git fetch
```

Recupere les informations du depot distant sans modifier directement les fichiers.

## Annuler des changements

```bash
git restore nom_du_fichier
```

Annule les modifications d'un fichier qui n'a pas encore ete ajoute avec `git add`.

```bash
git restore --staged nom_du_fichier
```

Retire un fichier de la zone de commit, sans supprimer ses modifications.

## Commandes utiles au quotidien

```bash
git status
git add .
git commit -m "Message clair"
git push
```

C'est le cycle classique pour enregistrer et envoyer ton travail.

