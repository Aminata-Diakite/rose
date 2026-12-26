from urllib.parse import urlparse

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import authenticate, get_user_model, login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from coffre.services import alertes_ouvertes, resume, tout_effacer, veille_de

from .forms import ConnexionForm, InscriptionForm

ERREUR_UNIQUE = "Pseudo ou mot de passe incorrect."


def _ouverture(request):
    """Vrai quand on ouvre Rose (adresse tapée, favori, onglet rouvert) au lieu de cliquer dans Rose.
    Dans Rose, chaque clic envoie l'adresse de la page d'avant (Referer, même site)."""
    referer = request.META.get("HTTP_REFERER", "")
    return not referer or urlparse(referer).netloc != request.get_host()


def _deconnecter_si_ouverture(request):
    """Ouvrir Rose = toujours la page de connexion, même si on était connectée avant."""
    if request.user.is_authenticated and request.method == "GET" and _ouverture(request):
        logout(request)
        request.session.flush()


def accueil(request):
    _deconnecter_si_ouverture(request)
    if not request.user.is_authenticated:
        return connexion(request)
    veille = veille_de(request.user)
    alerte = alertes_ouvertes(request.user).first() if veille.alerte_connexion else None
    return render(request, "accounts/accueil.html", {
        "nav": "accueil", "alerte": alerte, "suivi": resume(request.user),
        "aujourdhui": timezone.localdate(),
    })


def connexion(request):
    _deconnecter_si_ouverture(request)
    if request.user.is_authenticated:
        return redirect("accueil")
    form = ConnexionForm(request.POST or None)
    erreur = None
    if request.method == "POST":
        if form.is_valid():
            user = authenticate(request, username=form.cleaned_data["pseudo"], password=form.cleaned_data["code"])
            if user is not None:
                login(request, user)
                return redirect("accueil")
        erreur = ERREUR_UNIQUE  # même message quelle que soit l'erreur
    return render(request, "accounts/connexion.html", {"form": form, "erreur": erreur})


def inscription(request):
    if request.user.is_authenticated:
        return redirect("accueil")
    form = InscriptionForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = get_user_model().objects.create_user(username=form.cleaned_data["pseudo"],
                                                    password=form.cleaned_data["code"])
        login(request, user, backend="django.contrib.auth.backends.ModelBackend")
        return redirect("accueil")
    return render(request, "accounts/inscription.html", {"form": form, "creer": True})


def quitter(request):
    """Sortie rapide : on ferme la session et on part vers un site neutre."""
    logout(request)
    request.session.flush()
    reponse = redirect(settings.ROSE_SITE_NEUTRE)
    reponse["Clear-Site-Data"] = '"cache", "storage"'
    return reponse


@require_POST
def deconnexion(request):
    """Se déconnecter normalement : on revient sur la page de connexion de Rose."""
    logout(request)
    request.session.flush()
    return redirect("connexion")


@login_required
def effacer(request):
    """Fonction 4 : « Tout effacer » (avec confirmation du mot de passe)."""
    erreur = None
    if request.method == "POST":
        if request.user.check_password(request.POST.get("code", "")):
            tout_effacer(request.user)
            logout(request)
            request.session.flush()
            return render(request, "accounts/efface.html")
        erreur = "Mot de passe incorrect. Rien n'a été effacé."
    return render(request, "accounts/effacer.html", {"erreur": erreur,
                                                     "jours": settings.ROSE_JOURS_INACTIVITE})
