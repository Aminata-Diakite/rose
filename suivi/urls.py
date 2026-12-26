from django.urls import path

from . import views

app_name = "suivi"
urlpatterns = [
    path("", views.suivi, name="accueil"),
    path("verifier/", views.verifier_maintenant, name="verifier"),
    path("dossier/", views.dossier, name="dossier"),
]
