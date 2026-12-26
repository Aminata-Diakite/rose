from django.urls import path

from . import views

app_name = "supprimer"
urlpatterns = [
    path("", views.etape_age, name="accueil"),
    path("service/", views.etape_service, name="service"),
    path("dossier/", views.etape_dossier, name="dossier"),
]
