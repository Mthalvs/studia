"""Test de charge simple (bibliothèque standard uniquement).

Usage : python3 scripts/test_charge.py URL_DE_BASE IDENTIFIANT MOT_DE_PASSE [requetes] [concurrence]
Exemple : python3 scripts/test_charge.py http://localhost:8001 lea.martin EssaiStudia2026 600 20

À lancer contre un environnement de TEST, jamais contre la production."""
import http.cookiejar
import re
import statistics
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor


def se_connecter(base, identifiant, mot_de_passe):
    jar = http.cookiejar.CookieJar()
    ouvreur = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
    page = ouvreur.open(f'{base}/login/').read().decode()
    jeton = re.search(r'name="csrfmiddlewaretoken" value="([^"]+)"', page).group(1)
    donnees = urllib.parse.urlencode({
        'csrfmiddlewaretoken': jeton, 'identifiant': identifiant, 'password': mot_de_passe,
    }).encode()
    requete = urllib.request.Request(f'{base}/login/', donnees, headers={'Referer': f'{base}/login/'})
    reponse = ouvreur.open(requete)
    if '/dashboard/' not in reponse.geturl():
        sys.exit('Connexion impossible : vérifier identifiant et mot de passe de test.')
    return '; '.join(f'{c.name}={c.value}' for c in jar)


def mesurer(base, chemin, cookie, requetes, concurrence):
    def une_requete(_):
        entetes = {'Cookie': cookie} if cookie else {}
        debut = time.perf_counter()
        try:
            statut = urllib.request.urlopen(urllib.request.Request(base + chemin, headers=entetes), timeout=30).status
        except urllib.error.HTTPError as erreur:
            statut = erreur.code
        except Exception:
            statut = 0
        return statut, (time.perf_counter() - debut) * 1000

    debut = time.perf_counter()
    with ThreadPoolExecutor(max_workers=concurrence) as pool:
        resultats = list(pool.map(une_requete, range(requetes)))
    duree = time.perf_counter() - debut
    durees = sorted(r[1] for r in resultats)
    erreurs = sum(1 for r in resultats if r[0] != 200)
    return {
        'chemin': chemin, 'requetes': requetes, 'erreurs': erreurs,
        'debit': requetes / duree, 'p50': statistics.median(durees),
        'p95': durees[int(len(durees) * 0.95) - 1], 'max': durees[-1],
    }


if __name__ == '__main__':
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    base, identifiant, mot_de_passe = sys.argv[1:4]
    requetes = int(sys.argv[4]) if len(sys.argv) > 4 else 600
    concurrence = int(sys.argv[5]) if len(sys.argv) > 5 else 20
    cookie = se_connecter(base, identifiant, mot_de_passe)
    print(f'{requetes} requêtes par page, {concurrence} en parallèle')
    print(f"{'page':<22}{'erreurs':>8}{'req/s':>9}{'médiane':>10}{'p95':>9}{'max':>9}")
    for chemin, avec_session in [('/', False), ('/login/', False), ('/mentions-legales/', False),
                                 ('/dashboard/', True), ('/chat/maths/', True), ('/profil/', True)]:
        r = mesurer(base, chemin, cookie if avec_session else None, requetes, concurrence)
        print(f"{r['chemin']:<22}{r['erreurs']:>8}{r['debit']:>9.0f}{r['p50']:>8.0f}ms{r['p95']:>7.0f}ms{r['max']:>7.0f}ms")
