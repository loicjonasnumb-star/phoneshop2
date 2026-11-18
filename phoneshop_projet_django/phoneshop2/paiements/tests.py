import hashlib
import hmac
import json

from django.conf import settings
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from catalogue.tests import creer_produit
from commandes.services import creer_commande

from .models import Paiement


def signer(corps):
    return hmac.new(settings.PAYMENT_SECRET_KEY.encode(), corps, hashlib.sha256).hexdigest()


class WebhookTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user("a@b.cm", email="a@b.cm", password="x")
        self.produit = creer_produit(stock=10, prix=50000)
        self.commande = creer_commande(user, None, [(self.produit, 2)])
        self.paiement = Paiement.objects.create(
            commande=self.commande, operateur="MTN", numero_mobile="670000000", reference_transaction="REF-1")
        self.url = reverse("paiements:webhook")
        self.corps = json.dumps({"reference": "REF-1", "status": "SUCCESS", "amount": 100000}).encode()

    def envoyer(self, signature):
        return self.client.post(self.url, data=self.corps, content_type="application/json",
                                headers={settings.PAYMENT_SIGNATURE_HEADER: signature})

    def test_signature_falsifiee_rejetee(self):
        """Test 2 de la soutenance : signature HMAC falsifiée -> 401, commande inchangée."""
        r = self.envoyer("0" * 64)
        self.assertIn(r.status_code, (401, 403))
        self.commande.refresh_from_db()
        self.assertEqual(self.commande.statut, "PENDING")

    def test_signature_valide_valide_la_commande(self):
        r = self.envoyer(signer(self.corps))
        self.assertEqual(r.status_code, 200)
        self.commande.refresh_from_db()
        self.produit.refresh_from_db()
        self.assertEqual(self.commande.statut, "PAID")
        self.assertEqual(self.produit.stock, 8)

    def test_webhook_en_double_ignore(self):
        self.envoyer(signer(self.corps))
        self.envoyer(signer(self.corps))
        self.produit.refresh_from_db()
        self.assertEqual(self.produit.stock, 8)  # décrémenté une seule fois

    def test_montant_different_rejete(self):
        corps = json.dumps({"reference": "REF-1", "status": "SUCCESS", "amount": 1}).encode()
        r = self.client.post(self.url, data=corps, content_type="application/json",
                             headers={settings.PAYMENT_SIGNATURE_HEADER: signer(corps)})
        self.assertEqual(r.status_code, 400)
        self.commande.refresh_from_db()
        self.assertEqual(self.commande.statut, "PENDING")


# ---------------------------------------------------------------------------
# Campay : signature du webhook (JWT HS256) et confirmation auprès de l'API
# ---------------------------------------------------------------------------
import base64
from unittest.mock import patch

from django.test import override_settings

from . import campay
from .services import synchroniser_paiement


def jwt_hs256(charge, cle):
    def b64(octets):
        return base64.urlsafe_b64encode(octets).rstrip(b"=").decode()
    entete = b64(json.dumps({"alg": "HS256", "typ": "JWT"}).encode())
    contenu = b64(json.dumps(charge).encode())
    signature = base64.urlsafe_b64encode(
        hmac.new(cle.encode(), f"{entete}.{contenu}".encode(), hashlib.sha256).digest()).rstrip(b"=").decode()
    return f"{entete}.{contenu}.{signature}"


@override_settings(CAMPAY_WEBHOOK_KEY="cle-test", PAYMENT_BACKEND="campay")
class CampayTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user("c@d.cm", email="c@d.cm", password="x")
        self.produit = creer_produit(stock=10, prix=50000)
        self.commande = creer_commande(user, None, [(self.produit, 2)])
        self.paiement = Paiement.objects.create(
            commande=self.commande, operateur="MTN", numero_mobile="670000000",
            reference_transaction="PS-TEST", reference_agregateur="CAMPAY-REF-1")
        self.url = reverse("paiements:webhook_campay")

    def appeler(self, signature, **extra):
        params = {"status": "SUCCESSFUL", "reference": "CAMPAY-REF-1", "external_reference": "PS-TEST",
                  "amount": "100000", "signature": signature}
        params.update(extra)
        return self.client.get(self.url, params)

    def test_verifier_signature(self):
        self.assertTrue(campay.verifier_signature(jwt_hs256({"x": 1}, "cle-test")))
        self.assertFalse(campay.verifier_signature(jwt_hs256({"x": 1}, "autre-cle")))
        self.assertFalse(campay.verifier_signature("n'importe quoi"))
        self.assertFalse(campay.verifier_signature(""))

    def test_webhook_signature_invalide_rejete(self):
        r = self.appeler("fausse.signature.ici")
        self.assertEqual(r.status_code, 401)
        self.commande.refresh_from_db()
        self.assertEqual(self.commande.statut, "PENDING")

    @patch("paiements.campay.statut_transaction", return_value={"status": "SUCCESSFUL", "amount": 100000})
    def test_webhook_valide_confirme_la_commande(self, _mock):
        r = self.appeler(jwt_hs256({"x": 1}, "cle-test"))
        self.assertEqual(r.status_code, 200)
        self.commande.refresh_from_db()
        self.produit.refresh_from_db()
        self.assertEqual(self.commande.statut, "PAID")
        self.assertEqual(self.produit.stock, 8)

    @patch("paiements.campay.statut_transaction", return_value={"status": "PENDING", "amount": 100000})
    def test_webhook_si_campay_dit_pending_rien_ne_change(self, _mock):
        """Même avec une signature valide, c'est le statut relu chez Campay qui fait foi."""
        r = self.appeler(jwt_hs256({"x": 1}, "cle-test"), status="SUCCESSFUL")
        self.assertEqual(r.status_code, 200)
        self.commande.refresh_from_db()
        self.assertEqual(self.commande.statut, "PENDING")

    @patch("paiements.campay.statut_transaction", return_value={"status": "FAILED", "amount": 100000})
    def test_paiement_refuse(self, _mock):
        self.appeler(jwt_hs256({"x": 1}, "cle-test"), status="FAILED")
        self.commande.refresh_from_db()
        self.assertEqual(self.commande.statut, "FAILED")

    @patch("paiements.campay.statut_transaction", return_value={"status": "SUCCESSFUL", "amount": 100000})
    def test_synchronisation_sans_webhook(self, _mock):
        synchroniser_paiement(self.paiement)
        self.commande.refresh_from_db()
        self.assertEqual(self.commande.statut, "PAID")

    @patch("paiements.campay.collect", return_value={"reference": "CAMPAY-REF-9", "ussd_code": "*126#", "operator": "MTN"})
    def test_initiation_enregistre_la_reference_campay(self, mock_collect):
        from .connecteurs import Campay
        nouveau = Paiement.objects.create(
            commande=self.commande, operateur="MTN", numero_mobile="670000000", reference_transaction="PS-NEW")
        Campay().initier(nouveau)
        nouveau.refresh_from_db()
        self.assertEqual(nouveau.reference_agregateur, "CAMPAY-REF-9")
        self.assertEqual(nouveau.ussd_code, "*126#")
        args = mock_collect.call_args.kwargs
        self.assertEqual(args["numero"], "670000000")
        self.assertEqual(args["reference_externe"], "PS-NEW")
