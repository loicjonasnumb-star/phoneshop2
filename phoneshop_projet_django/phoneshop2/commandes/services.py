from django.db import transaction

from catalogue.models import Produit

from .models import Commande, LigneCommande


class StockInsuffisant(Exception):
    pass


@transaction.atomic
def creer_commande(user, adresse, lignes):
    """lignes : liste de tuples (produit, quantite). Crée la commande PENDING et fige les prix."""
    commande = Commande.objects.create(user=user, adresse=adresse)
    total = 0
    for produit, quantite in lignes:
        produit = Produit.objects.select_for_update().get(pk=produit.pk)
        if quantite > produit.stock:
            raise StockInsuffisant(f"Stock insuffisant pour {produit.nom}.")
        LigneCommande.objects.create(
            commande=commande, produit=produit, quantite=quantite,
            prix_unitaire_achat=produit.prix_actuel)  # historique du prix
        total += quantite * produit.prix_actuel
    commande.montant_total = total
    commande.save(update_fields=["montant_total"])
    return commande
