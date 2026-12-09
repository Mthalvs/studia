"""Limitation de débit simple, stockée dans le cache Django (table MySQL partagée entre workers)."""
from django.core.cache import cache


def _compter(cle, fenetre):
    """Incrémente le compteur de `cle` (fenêtre en secondes) et renvoie sa valeur."""
    if cache.add(cle, 1, fenetre):
        return 1
    try:
        return cache.incr(cle)
    except ValueError:  # clé expirée entre add et incr
        cache.add(cle, 1, fenetre)
        return 1


def depasse(cle, limite, fenetre):
    """Compte un appel. Renvoie True si la limite est dépassée."""
    return _compter(cle, fenetre) > limite


def est_bloque(cle, limite):
    """Indique si la limite est déjà atteinte, sans compter d'appel."""
    return (cache.get(cle) or 0) >= limite


def echec(cle, fenetre):
    _compter(cle, fenetre)


def reinitialiser(cle):
    cache.delete(cle)
