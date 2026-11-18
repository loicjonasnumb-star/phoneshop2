from django.conf import settings
from django.db import models


class Commande(models.Model):
    STATUTS = [
        ("PENDING", "En attente de paiement"), ("PAID", "Payée"), ("FAILED", "Échec du paiement"),
        ("SHIPPED", "Expédiée"), ("DELIVERED", "Livrée"), ("CANCELLED", "Annulée"),
    ]
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="commandes")
    adresse = models.ForeignKey("comptes.Adresse", on_delete=models.SET_NULL, null=True, blank=True)
    date_commande = models.DateTimeField(auto_now_add=True)
    statut = models.CharField(max_length=15, choices=STATUTS, default="PENDING")
    montant_total = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f"Commande #{self.pk}"


class LigneCommande(models.Model):
    commande = models.ForeignKey(Commande, on_delete=models.CASCADE, related_name="lignes")
    produit = models.ForeignKey("catalogue.Produit", on_delete=models.PROTECT)
    quantite = models.PositiveIntegerField()
    # Prix figé à la date d'achat (historique, Test 1 de la soutenance)
    prix_unitaire_achat = models.PositiveIntegerField()

    class Meta:
        unique_together = ("commande", "produit")

    @property
    def total(self):
        return self.quantite * self.prix_unitaire_achat
