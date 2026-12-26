"""Fonctions 14 et 15 : recherche quotidienne des pseudos / mots-clés.
API de recherche avec une offre gratuite limitée (Brave Search ou Serper),
clé dans .env (SEARCH_API_KEY). Alerte SEULEMENT si un nouveau résultat apparaît."""
import logging

import requests
from django.conf import settings
from django.core.mail import send_mail
from django.utils import timezone

from coffre.models import Alerte, Veille

log = logging.getLogger("rose")


def chercher(terme: str) -> list[str]:
    """Renvoie une liste d'adresses trouvées pour ce terme."""
    cle = settings.SEARCH_API_KEY
    if not cle:
        return []
    requete = f'"{terme}"'
    if settings.SEARCH_PROVIDER == "serper":
        r = requests.post("https://google.serper.dev/search", timeout=10,
                          headers={"X-API-KEY": cle, "Content-Type": "application/json"},
                          json={"q": requete, "num": 20})
        r.raise_for_status()
        return [x["link"] for x in r.json().get("organic", []) if x.get("link")]
    r = requests.get("https://api.search.brave.com/res/v1/web/search", timeout=10,
                     headers={"X-Subscription-Token": cle, "Accept": "application/json"},
                     params={"q": requete, "count": 20})
    r.raise_for_status()
    return [x["url"] for x in r.json().get("web", {}).get("results", []) if x.get("url")]


def prevenir_par_email(veille: Veille):
    """E-mail neutre : aucun mot sur le sujet, juste une invitation à se connecter."""
    if veille.email_actif and veille.email:
        send_mail("Petit point de Rose", "Bonjour,\n\nRose a du nouveau pour toi.\n\nÀ bientôt.",
                  None, [veille.email], fail_silently=True)


def veiller(veille: Veille, simulation=False) -> int:
    """Lance la recherche pour une personne. Renvoie le nombre de nouvelles alertes."""
    termes = list(veille.pseudos) + list(veille.mots_cles) + ([veille.nom] if veille.nom else [])
    connus = set(veille.resultats_connus)
    nouveaux = []
    if simulation:
        terme = termes[0] if termes else "ton pseudo"
        nouveaux = [(f"https://www.tiktok.com/@compte_x/video/{7402 + len(connus)}", terme)]
    else:
        for terme in termes:
            try:
                for url in chercher(terme):
                    if url not in connus:
                        nouveaux.append((url, terme))
                        connus.add(url)
            except requests.RequestException:
                log.info("Recherche impossible pour un terme (réseau ou quota).")
    # La toute première recherche sert de point de départ : pas d'alerte.
    premiere = not veille.premiere_recherche_faite and not simulation
    veille.resultats_connus = sorted(connus | {u for u, _ in nouveaux})[-500:]
    veille.premiere_recherche_faite = True
    veille.derniere_recherche = timezone.now()
    nb = 0
    if not premiere:
        for url, terme in nouveaux:
            Alerte.objects.create(utilisatrice=veille.utilisatrice, url=url, origine=f"Trouvé avec « {terme} »")
            nb += 1
        if nb:
            veille.dernier_nouveau = timezone.now()
            prevenir_par_email(veille)
    veille.save()
    return nb
