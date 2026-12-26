import re

from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from coffre.models import Alerte, Lien
from coffre.services import alertes_ouvertes, noter, veille_de
from signaler.plateformes import court
from suivi.verification import verifier

from coffre import demo

from .recherche import veiller

MAX = 10


@login_required
def veille(request):
    v = veille_de(request.user)
    depuis = v.dernier_nouveau or v.utilisatrice.date_joined
    return render(request, "veille/veille.html", {
        "nav": "veille", "v": v, "jours": (timezone.now() - depuis).days,
        "heure": settings.ROSE_HEURE_VEILLE, "alertes": alertes_ouvertes(request.user),
        "erreur": request.session.pop("erreur_veille", None), "cle_api": bool(settings.SEARCH_API_KEY),
    })


@login_required
@require_POST
def ajouter(request, quoi):
    v = veille_de(request.user)
    valeur = re.sub(r"\s+", " ", request.POST.get("valeur", "")).strip()
    if not 2 <= len(valeur) <= 60:
        request.session["erreur_veille"] = "Écris entre 2 et 60 caractères."
    elif quoi == "pseudo" and valeur not in v.pseudos and len(v.pseudos) < MAX:
        v.pseudos = v.pseudos + [valeur]
    elif quoi == "mot" and valeur not in v.mots_cles and len(v.mots_cles) < MAX:
        v.mots_cles = v.mots_cles + [valeur]
    v.save()
    return redirect("veille:accueil")


@login_required
@require_POST
def retirer(request, quoi):
    v = veille_de(request.user)
    valeur = request.POST.get("valeur", "")
    if quoi == "pseudo":
        v.pseudos = [p for p in v.pseudos if p != valeur]
    elif quoi == "mot":
        v.mots_cles = [m for m in v.mots_cles if m != valeur]
    v.save()
    return redirect("veille:accueil")


@login_required
@require_POST
def reglages(request):
    v = veille_de(request.user)
    v.alerte_connexion = "alerte_connexion" in request.POST
    if "nom" not in request.POST:  # l'écran simplifié ne montre plus ces options
        v.save()
        return redirect("veille:accueil")
    v.active = "active" in request.POST
    v.nom = request.POST.get("nom", "").strip()[:80]
    email = request.POST.get("email", "").strip()
    v.email_actif = "email_actif" in request.POST
    if email:
        try:
            validate_email(email)
            v.email = email
        except ValidationError:
            request.session["erreur_veille"] = "Cette adresse e-mail n'est pas valide."
            v.email_actif = False
    else:
        v.email, v.email_actif = "", False
    v.save()
    return redirect("veille:accueil")


@login_required
@require_POST
def ignorer_alerte(request, pk):
    Alerte.objects.filter(pk=pk, utilisatrice=request.user).update(traitee=True)
    return redirect(request.POST.get("retour") == "veille" and "veille:accueil" or "accueil")


@login_required
def signaler_alerte(request, pk):
    """Fonction 16 : depuis l'alerte, on part directement vers Signaler."""
    alerte = get_object_or_404(Alerte, pk=pk, utilisatrice=request.user)
    return render(request, "veille/alerte.html", {"nav": "veille", "alerte": alerte, "court": court(alerte.url, 40)})


# --- Démo : réponses simulées (seulement quand DEBUG=True) -----------------
ACTIONS_DEMO = {
    # action: (fonction, page où l'on arrive pour voir le résultat)
    "retire": (lambda u: (lambda l: l and verifier(l, simulation="retire"))(demo.lien_suivi(u)), "suivi:accueil"),
    "en_ligne": (demo.encore_en_ligne, "suivi:accueil"),
    "reapparition": (lambda u: veiller(veille_de(u), simulation=True), "accueil"),
    "rien": (demo.rien_de_nouveau, "veille:accueil"),
    "dossier_en_cours": (lambda u: demo.etat_dossier(u, "en_cours"), "supprimer:dossier"),
    "dossier_bloque": (lambda u: demo.etat_dossier(u, "bloque"), "supprimer:dossier"),
    "dossier_a_completer": (lambda u: demo.etat_dossier(u, "a_completer"), "supprimer:dossier"),
    "zero": (demo.remplir, "accueil"),
}


@login_required
def demo_page(request):
    if not settings.DEBUG:
        raise Http404
    return render(request, "demo.html", {"nav": None})


@login_required
@require_POST
def demo_action(request, action):
    if not settings.DEBUG or action not in ACTIONS_DEMO:
        raise Http404
    fonction, page = ACTIONS_DEMO[action]
    fonction(request.user)
    return redirect(page)
