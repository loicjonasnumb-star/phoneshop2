from datetime import timedelta

from django.conf import settings
from django.core.management.base import BaseCommand
from django.utils import timezone

from paiements.models import Paiement


class Command(BaseCommand):
    help = "Passe en FAILED les paiements PENDING trop anciens (le client n'a pas validé le Push USSD)."

    def handle(self, *args, **options):
        seuil = timezone.now() - timedelta(minutes=settings.PAYMENT_PENDING_TIMEOUT_MIN)
        n = 0
        for p in Paiement.objects.filter(statut="PENDING", date_creation__lte=seuil).select_related("commande"):
            p.echouer()
            n += 1
        self.stdout.write(self.style.SUCCESS(f"{n} paiement(s) expiré(s)."))
