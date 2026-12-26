from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from coffre.models import Alerte, Lien
from coffre.services import noter

from .plateformes import SANS_LIEN, court, detecter, fiche, normaliser
from .texte import rediger


def _mineure(request):
    """Rose s'adresse d'abord aux ados : « moins de 18 ans » par défaut."""
    age = request.GET.get("age")
    if age in ("moins18", "plus18"):
        request.session["age_supprimer"] = age
    return request.session.get("age_supprimer", "moins18") != "plus18"


@login_required
def signaler(request):
    """Écran 3 : coller un lien → plateforme trouvée → texte prêt."""
    erreur = None
    if request.method == "POST":
        url = normaliser(request.POST.get("url", ""))
        if len(url) < 10 or len(url) > 1000 or " " in url:
            erreur = "Ce lien ne semble pas complet. Copie-le en entier depuis l'application."
        else:
            lien = Lien.objects.create(utilisatrice=request.user, url=url, plateforme=detecter(url))
            alerte_id = request.POST.get("alerte")
            if alerte_id:  # fonction 16 : signaler depuis une alerte
                Alerte.objects.filter(pk=alerte_id, utilisatrice=request.user).update(traitee=True)
            return redirect("signaler:fiche", pk=lien.pk)
    return render(request, "signaler/signaler.html", {
        "nav": "signaler", "erreur": erreur,
        "url_initiale": request.GET.get("url", ""), "alerte": request.GET.get("alerte", ""),
        "a_faire": Lien.objects.filter(utilisatrice=request.user, statut=Lien.A_FAIRE)[:5],
    })


@login_required
def fiche_lien(request, pk):
    lien = get_object_or_404(Lien, pk=pk, utilisatrice=request.user)
    info = fiche(lien.plateforme)
    mineure = _mineure(request)
    texte, ia = rediger(info["nom"], lien.url, mineure)
    return render(request, "signaler/fiche.html", {
        "nav": "signaler", "lien": lien, "info": info, "texte": texte, "ia": ia, "court": court(lien.url, 30),
        "mineure": mineure,
    })


@login_required
def applis(request):
    return render(request, "signaler/applis.html", {"nav": "signaler", "sans_lien": [fiche(c) for c in SANS_LIEN]})


@login_required
def dans_appli(request, cle):
    """Fonction 7 : étapes dans l'application (Snapchat, messages privés Instagram, Messenger, TikTok)."""
    if cle not in SANS_LIEN:
        return redirect("signaler:accueil")
    info = fiche(cle)
    texte, ia = rediger(info["nom"], "", _mineure(request))
    return render(request, "signaler/dans_appli.html", {"nav": "signaler", "info": info, "texte": texte, "ia": ia})


@login_required
@require_POST
def fait(request, pk):
    """« C'est fait, je l'ai signalé » : Rose commence à suivre le lien."""
    lien = get_object_or_404(Lien, pk=pk, utilisatrice=request.user)
    if lien.statut == Lien.A_FAIRE:
        lien.statut, lien.signale_le = Lien.SIGNALE, timezone.now()
        lien.save()
        noter(request.user, court(lien.url), f"Signalé à {fiche(lien.plateforme)['nom']}", "signale", lien=lien)
    return redirect("suivi:accueil")


@login_required
@require_POST
def oublier(request, pk):
    Lien.objects.filter(pk=pk, utilisatrice=request.user).delete()
    return redirect("signaler:accueil")
