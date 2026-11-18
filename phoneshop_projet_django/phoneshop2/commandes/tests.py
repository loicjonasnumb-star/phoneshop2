from django.contrib.auth import get_user_model
from django.test import TestCase

from catalogue.tests import creer_produit

from .services import StockInsuffisant, creer_commande


class PrixHistoriqueTests(TestCase):
    def test_modifier_le_prix_ne_change_pas_la_commande(self):
        """Test 1 de la soutenance : intégrité des prix historiques."""
        user = get_user_model().objects.create_user("a@b.cm", password="x")
        produit = creer_produit(prix=100000)
        commande = creer_commande(user, None, [(produit, 2)])
        produit.prix_actuel = 150000
        produit.save()
        commande.refresh_from_db()
        ligne = commande.lignes.get()
        self.assertEqual(ligne.prix_unitaire_achat, 100000)
        self.assertEqual(commande.montant_total, 200000)

    def test_stock_insuffisant(self):
        user = get_user_model().objects.create_user("a@b.cm", password="x")
        produit = creer_produit(stock=1)
        with self.assertRaises(StockInsuffisant):
            creer_commande(user, None, [(produit, 5)])
