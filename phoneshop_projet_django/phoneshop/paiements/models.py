from django.db import models, transaction
from django.db.models import F
from django.db.models.functions import Greatest
from django.utils import timezone


class Paiement(models.Model):
    OPERATEURS = [("MTN", "MTN MoMo"), ("ORANGE", "Orange Money")]
    STATUTS = [("PENDING", "En attente"), ("SUCCESS", "Réussi"), ("FAILED", "Échoué")]

    commande = models.ForeignKey("commandes.Commande", on_delete=models.PROTECT, related_name="paiements")
    operateur = models.CharField(max_length=10, choices=OPERATEURS)
    numero_mobile = models.CharField(max_length=20)
    reference_transaction = models.CharField(max_length=100, unique=True)  # notre référence (external_reference)
    reference_agregateur = models.CharField(max_length=100, blank=True, default="")  # référence Campay
    ussd_code = models.CharField(max_length=40, blank=True, default="")  # code USSD de secours
    statut = models.CharField(max_length=10, choices=STATUTS, default="PENDING")
    date_creation = models.DateTimeField(auto_now_add=True)
    date_confirmation = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.reference_transaction} ({self.statut})"

    @transaction.atomic
    def valider(self):
        """Paiement confirmé : commande PAID et stock décrémenté (même transaction)."""
        from catalogue.models import Produit
        self.statut = "SUCCESS"
        self.date_confirmation = timezone.now()
        self.save(update_fields=["statut", "date_confirmation"])
        commande = self.commande
        commande.statut = "PAID"
        commande.save(update_fields=["statut"])
        for ligne in commande.lignes.all():
            Produit.objects.filter(pk=ligne.produit_id).update(stock=Greatest(F("stock") - ligne.quantite, 0))

    @transaction.atomic
    def echouer(self):
        self.statut = "FAILED"
        self.date_confirmation = timezone.now()
        self.save(update_fields=["statut", "date_confirmation"])
        commande = self.commande
        commande.statut = "FAILED"
        commande.save(update_fields=["statut"])
