from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

app_name = "comptes"
urlpatterns = [
    path("", views.espace, name="espace"),
    path("inscription/", views.inscription, name="inscription"),
    path("connexion/", auth_views.LoginView.as_view(template_name="comptes/connexion.html"), name="connexion"),
    path("deconnexion/", auth_views.LogoutView.as_view(), name="deconnexion"),
    path("adresses/ajouter/", views.adresse_ajouter, name="adresse_ajouter"),
    path("adresses/<int:pk>/supprimer/", views.adresse_supprimer, name="adresse_supprimer"),
]
