from django.conf import settings
from django.db import models


class PanierAbandonne(models.Model):
    """Instantané du panier d'un client connecté, utilisé pour la relance."""
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="panier_sauvegarde")
    contenu = models.JSONField()  # {"id_produit": quantite}
    date_abandon = models.DateTimeField(auto_now=True)
    relance_envoyee = models.BooleanField(default=False)
