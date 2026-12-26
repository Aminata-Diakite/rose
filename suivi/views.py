from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from coffre.models import Evenement, Lien
from coffre.services import resume

from .verification import verifier


@login_required
def suivi(request):
    """Écran 5 : compteur + historique daté (fonction 12)."""
    return render(request, "suivi/suivi.html", {
        "nav": "suivi", "suivi": resume(request.user),
        "aujourdhui": timezone.localdate().strftime("%Y%m%d"),
        "evenements": Evenement.objects.filter(utilisatrice=request.user)[:40],
    })


@login_required
@require_POST
def verifier_maintenant(request):
    for lien in Lien.objects.filter(utilisatrice=request.user).exclude(statut=Lien.A_FAIRE)[:20]:
        verifier(lien)
    return redirect("suivi:accueil")


@login_required
def dossier(request):
    """« Préparer mon dossier » : une page à enregistrer en PDF pour la PLCC. Rose n'envoie rien."""
    from .dossier import preparer
    reponse = render(request, "suivi/dossier.html", preparer(request.user))
    reponse["Cache-Control"] = "no-store"
    return reponse
