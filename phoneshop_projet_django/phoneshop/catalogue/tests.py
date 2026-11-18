from django.test import TestCase
from django.urls import reverse

from .models import Categorie, Marque, Produit


def creer_produit(nom="Galaxy A15", prix=95000, stock=10):
    cat, _ = Categorie.objects.get_or_create(nom="Smartphones")
    marque, _ = Marque.objects.get_or_create(nom="Samsung")
    return Produit.objects.create(nom=nom, prix_actuel=prix, stock=stock, categorie=cat, marque=marque)


class RechercheTests(TestCase):
    def test_recherche_normale(self):
        creer_produit()
        r = self.client.get(reverse("catalogue:liste"), {"q": "Galaxy"})
        self.assertEqual(len(r.context["page_obj"].object_list), 1)

    def test_injection_sql_traitee_comme_texte(self):
        """Test 3 de la soutenance : ' OR '1'='1 ne renvoie pas tous les produits."""
        creer_produit()
        r = self.client.get(reverse("catalogue:liste"), {"q": "' OR '1'='1"})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(len(r.context["page_obj"].object_list), 0)
