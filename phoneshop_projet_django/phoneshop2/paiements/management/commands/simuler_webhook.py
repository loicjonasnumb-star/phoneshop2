import hashlib
import hmac
import json

import requests
from django.conf import settings
from django.core.management.base import BaseCommand

from paiements.models import Paiement


class Command(BaseCommand):
    help = "Simule l'appel de l'agrégateur au webhook (succès, échec ou signature falsifiée)."

    def add_arguments(self, parser):
        parser.add_argument("reference")
        parser.add_argument("--statut", default="SUCCESS", choices=["SUCCESS", "FAILED"])
        parser.add_argument("--falsifier", action="store_true", help="Envoie une signature invalide (Test 2)")
        parser.add_argument("--url", default=f"{settings.SITE_URL}/paiement/webhook/")

    def handle(self, *args, **o):
        paiement = Paiement.objects.select_related("commande").get(reference_transaction=o["reference"])
        corps = json.dumps({
            "reference": paiement.reference_transaction, "status": o["statut"],
            "amount": paiement.commande.montant_total}).encode()
        signature = hmac.new(settings.PAYMENT_SECRET_KEY.encode(), corps, hashlib.sha256).hexdigest()
        if o["falsifier"]:
            signature = "0" * 64
        reponse = requests.post(o["url"], data=corps, headers={
            "Content-Type": "application/json", settings.PAYMENT_SIGNATURE_HEADER: signature}, timeout=10)
        self.stdout.write(f"Réponse HTTP {reponse.status_code}")
