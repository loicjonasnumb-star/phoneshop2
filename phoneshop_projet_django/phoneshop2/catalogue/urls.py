from django.urls import path
from . import views

app_name = "catalogue"
urlpatterns = [
    path("", views.accueil, name="accueil"),
    path("produits/", views.liste_produits, name="liste"),
    path("produits/<slug:slug>/", views.detail_produit, name="detail"),
]
