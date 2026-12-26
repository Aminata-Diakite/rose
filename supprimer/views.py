"""Supprimer en 3 petites étapes, une action par page :
1. l'âge sur l'image  2. le service officiel (Take It Down < 18 ans, StopNCII 18+)  3. le numéro de dossier.
Rose ne touche jamais à l'image : c'est Take It Down ou StopNCII qui font l'empreinte, sur leur site."""
import re

from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from coffre.models import Dossier
from coffre.services import noter

SERVICES = {
    "takeitdown": {
        "nom": "Take It Down", "url": "https://takeitdown.ncmec.org/", "etat": "https://takeitdown.ncmec.org/",
        "texte": "Gratuit. Les réseaux partenaires bloquent l'image.",
        "age": "Tu avais moins de 18 ans",
        "reseaux": "Facebook · Instagram · Threads · TikTok · Snapchat · YouTube · Yubo · Bumble · Patreon",
        "liste": "https://takeitdown.ncmec.org/participants/",
        "pin": False,
    },
    "stopncii": {
        "nom": "StopNCII", "url": "https://stopncii.org/", "etat": "https://stopncii.org/",
        "texte": "Gratuit. Les réseaux partenaires bloquent l'image.",
        "age": "Tu avais 18 ans ou plus",
        "reseaux": "Facebook · Instagram · TikTok · Snapchat · Reddit · X · Bluesky · Bing (Microsoft) · Patreon",
        "liste": "https://stopncii.org/partners/industry-partners/",
        "pin": True,
    },
}


def _cle(request):
    return "stopncii" if request.session.get("age_supprimer") == "plus18" else "takeitdown"


@login_required
def etape_age(request):
    age = request.GET.get("age")
    if age in ("moins18", "plus18"):
        request.session["age_supprimer"] = age
        return redirect("supprimer:service")
    return render(request, "supprimer/1_age.html", {"nav": "supprimer", "etape": 1})


@login_required
def etape_service(request):
    cle = _cle(request)
    return render(request, "supprimer/3_service.html", {
        "nav": "supprimer", "etape": 2, "service": SERVICES[cle],
    })


@login_required
def etape_dossier(request):
    cle = _cle(request)
    erreur = None
    if request.method == "POST":
        numero = request.POST.get("numero", "").strip().upper()
        pin = request.POST.get("pin", "").strip()
        if re.fullmatch(r"[A-Z0-9-]{4,40}", numero) and len(pin) <= 20:
            d = Dossier.objects.create(utilisatrice=request.user, service=cle, numero=numero, pin=pin)
            noter(request.user, SERVICES[cle]["nom"], f"Dossier {numero}", "en_cours", dossier=d)
            return redirect("supprimer:dossier")
        erreur = "Ce numéro ne ressemble pas à un numéro de dossier. Lettres, chiffres et tirets seulement."
    return render(request, "supprimer/4_dossier.html", {
        "nav": "supprimer", "etape": 3, "service": SERVICES[cle], "erreur": erreur,
        "dossiers": [(d, SERVICES[d.service]) for d in Dossier.objects.filter(utilisatrice=request.user)],
    })
