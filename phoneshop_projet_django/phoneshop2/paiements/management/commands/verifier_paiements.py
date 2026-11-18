from django.core.management.base import BaseCommand

from paiements.models import Paiement
from paiements.services import synchroniser_paiement


class Command(BaseCommand):
    help = "Interroge Campay sur les paiements PENDING et applique le résultat (si le webhook n'est pas arrivé)."

    def handle(self, *args, **options):
        n = 0
        for p in Paiement.objects.filter(statut="PENDING").exclude(reference_agregateur=""):
            try:
                synchroniser_paiement(p)
                n += 1
            except Exception as erreur:
                self.stderr.write(f"{p.reference_transaction} : {erreur}")
        self.stdout.write(self.style.SUCCESS(f"{n} paiement(s) vérifié(s)."))
