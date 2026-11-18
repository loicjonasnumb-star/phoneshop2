"""Connecteurs de paiement : un simulateur local et Campay (MTN Mobile Money / Orange Money)."""
from django.conf import settings

from . import campay


class Connecteur:
    def initier(self, paiement):
        raise NotImplementedError


class Simulateur(Connecteur):
    def initier(self, paiement):
        # Aucun appel externe : le résultat est simulé avec la commande `simuler_webhook`
        return None


class Campay(Connecteur):
    def initier(self, paiement):
        """Envoie le Push USSD : le client reçoit une demande sur son téléphone et saisit son PIN."""
        data = campay.collect(
            montant=paiement.commande.montant_total,
            numero=paiement.numero_mobile,
            description=f"Commande #{paiement.commande_id} PhoneShop",
            reference_externe=paiement.reference_transaction,
        )
        paiement.reference_agregateur = data.get("reference", "")
        paiement.ussd_code = data.get("ussd_code", "") or ""
        paiement.save(update_fields=["reference_agregateur", "ussd_code"])
        return paiement.reference_agregateur


def get_connecteur():
    return Campay() if settings.PAYMENT_BACKEND == "campay" else Simulateur()
