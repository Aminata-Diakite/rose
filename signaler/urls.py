from django.urls import path

from . import views

app_name = "signaler"
urlpatterns = [
    path("", views.signaler, name="accueil"),
    path("lien/<int:pk>/", views.fiche_lien, name="fiche"),
    path("lien/<int:pk>/fait/", views.fait, name="fait"),
    path("lien/<int:pk>/oublier/", views.oublier, name="oublier"),
    path("applis/", views.applis, name="applis"),
    path("appli/<str:cle>/", views.dans_appli, name="appli"),
]
