import logging
import uuid

from django.conf import settings
from django.core.mail import send_mail
from django.db import transaction
from django.db.models import Q

from . import campay
from .connecteurs import get_connecteur
from .models import Paiement

logger = logging.getLogger("paiements")


def nouvelle_reference():
    return f"PS-{uuid.uuid4().hex[:16].upper()}"


def initier_paiement(paiement):
    """Demande le Push USSD à l'agrégateur ; le paiement reste PENDING jusqu'à la confirmation."""
    return get_connecteur().initier(paiement)


def envoyer_recu(commande):
    send_mail(
        f"Reçu de votre commande #{commande.pk}",
        f"Merci pour votre achat. Montant payé : {commande.montant_total} FCFA.",
        settings.DEFAULT_FROM_EMAIL, [commande.user.email], fail_silently=True)


def appliquer_resultat(filtre, reussi, montant=None):
    """Applique le résultat d'un paiement de façon atomique et idempotente.

    filtre : objet Q qui retrouve le paiement. Renvoie (code HTTP, paiement ou None).
    """
    with transaction.atomic():
        try:
            paiement = Paiement.objects.select_for_update().select_related("commande__user").get(filtre)
        except Paiement.DoesNotExist:
            return 404, None
        if paiement.statut != "PENDING":
            return 200, paiement  # idempotence : déjà traité
        if montant is not None:
            try:
                if int(float(montant)) != paiement.commande.montant_total:
                    logger.warning("Montant différent pour %s", paiement.reference_transaction)
                    return 400, paiement
            except (TypeError, ValueError):
                return 400, paiement
        if reussi:
            paiement.valider()
        else:
            paiement.echouer()
    if reussi:
        envoyer_recu(paiement.commande)
    logger.info("Paiement %s -> %s", paiement.reference_transaction, "SUCCESS" if reussi else "FAILED")
    return 200, paiement


def synchroniser_paiement(paiement):
    """Interroge Campay sur le statut réel de la transaction et applique le résultat.

    Sert de filet de sécurité si le webhook n'arrive pas (par exemple en local, où Campay
    ne peut pas joindre ton ordinateur).
    """
    if not paiement.reference_agregateur:
        return
    tx = campay.statut_transaction(paiement.reference_agregateur)
    statut = str(tx.get("status", "")).upper()
    if statut == "SUCCESSFUL":
        appliquer_resultat(Q(pk=paiement.pk), True, tx.get("amount"))
    elif statut == "FAILED":
        appliquer_resultat(Q(pk=paiement.pk), False)
