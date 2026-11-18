from django.urls import path
from . import views

app_name = "panier"
urlpatterns = [
    path("", views.voir, name="voir"),
    path("ajouter/<int:pk>/", views.ajouter, name="ajouter"),
    path("modifier/<int:pk>/", views.modifier, name="modifier"),
    path("retirer/<int:pk>/", views.retirer, name="retirer"),
]
