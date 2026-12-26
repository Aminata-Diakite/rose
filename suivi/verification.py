"""Fonction 11 : vérifier si un lien signalé est toujours en ligne.
On demande seulement l'EN-TÊTE de la page (requête HEAD) : Rose ne télécharge
jamais le contenu. 404 ou 410 = la page n'existe plus = retiré."""
import requests
from django.utils import timezone

from coffre.models import Alerte, Lien
from coffre.services import noter
from signaler.plateformes import court

ENTETES = {"User-Agent": "Mozilla/5.0 (Rose-verification)"}


def etat_en_ligne(url: str):
    """True = en ligne, False = introuvable, None = on ne sait pas."""
    try:
        r = requests.head(url, headers=ENTETES, timeout=8, allow_redirects=True)
    except requests.RequestException:
        return None
    if r.status_code in (404, 410):
        return False
    if r.status_code < 400:
        return True
    return None


def verifier(lien: Lien, simulation=None):
    """simulation : 'retire' ou 'reapparu' pour la démo sans internet."""
    maintenant = timezone.now()
    if simulation == "retire":
        en_ligne = False
    elif simulation == "reapparu":
        en_ligne = True
    else:
        en_ligne = etat_en_ligne(lien.url)
    lien.verifie_le = maintenant
    if en_ligne is False and lien.statut != Lien.RETIRE:
        lien.statut, lien.retire_le = Lien.RETIRE, maintenant
        noter(lien.utilisatrice, court(lien.url), "La page n'existe plus", "retire", lien=lien)
    elif en_ligne is True and lien.statut == Lien.RETIRE:
        lien.statut = Lien.EN_LIGNE
        noter(lien.utilisatrice, court(lien.url), "Réapparu", "en_ligne", lien=lien)
        Alerte.objects.create(utilisatrice=lien.utilisatrice, url=lien.url, origine="Un lien retiré est revenu en ligne")
    elif en_ligne is True and lien.statut == Lien.SIGNALE:
        lien.statut = Lien.EN_LIGNE
    lien.save()
    return en_ligne
