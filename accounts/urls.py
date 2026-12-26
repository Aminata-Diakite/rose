from django.urls import path

from . import views

urlpatterns = [
    path("connexion/", views.connexion, name="connexion"),
    path("creer/", views.inscription, name="inscription"),
    path("tout-effacer/", views.effacer, name="effacer"),
    path("deconnexion/", views.deconnexion, name="deconnexion"),
]
