from django.contrib import admin
from django.urls import include, path

from accounts import views as comptes
from veille import views as veille_vues

admin.site.site_header = "Rose (administration)"
admin.site.index_title = "Les données des utilisatrices sont chiffrées : rien n'est lisible ici"

urlpatterns = [
    path("", comptes.accueil, name="accueil"),
    path("quitter/", comptes.quitter, name="quitter"),
    path("compte/", include("accounts.urls")),
    path("signaler/", include("signaler.urls")),
    path("supprimer/", include("supprimer.urls")),
    path("suivi/", include("suivi.urls")),
    path("veille/", include("veille.urls")),
    path("demo/", veille_vues.demo_page, name="demo"),
    path("demo/<str:action>/", veille_vues.demo_action, name="demo_action"),
    path("gestion-rose/", admin.site.urls),
]
