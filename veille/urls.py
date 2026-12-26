from django.urls import path

from . import views

app_name = "veille"
urlpatterns = [
    path("", views.veille, name="accueil"),
    path("ajouter/<str:quoi>/", views.ajouter, name="ajouter"),
    path("retirer/<str:quoi>/", views.retirer, name="retirer"),
    path("reglages/", views.reglages, name="reglages"),
    path("alerte/<int:pk>/", views.signaler_alerte, name="alerte"),
    path("alerte/<int:pk>/ignorer/", views.ignorer_alerte, name="ignorer"),
]
