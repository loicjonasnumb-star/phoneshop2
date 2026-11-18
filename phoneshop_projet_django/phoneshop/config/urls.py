from django.conf import settings
from django.contrib import admin
from django.urls import include, path, re_path
from django.views.static import serve

urlpatterns = [
    path("gestion/", admin.site.urls),
    path("", include("catalogue.urls")),
    path("panier/", include("panier.urls")),
    path("commande/", include("commandes.urls")),
    path("paiement/", include("paiements.urls")),
    path("compte/", include("comptes.urls")),
    path("", include("pages.urls")),
    # Images téléversées (suffisant pour le TP ; en production réelle, utiliser un stockage objet)
    re_path(r"^media/(?P<path>.*)$", serve, {"document_root": settings.MEDIA_ROOT}),
]
