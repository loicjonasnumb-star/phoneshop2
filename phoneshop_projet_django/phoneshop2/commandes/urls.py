from django.urls import path
from . import views

app_name = "commandes"
urlpatterns = [
    path("", views.passer_commande, name="passer"),
    path("tableau-de-bord/", views.tableau_bord, name="tableau_bord"),
    path("<int:pk>/", views.statut, name="statut"),
    path("<int:pk>/statut.json", views.statut_json, name="statut_json"),
]
