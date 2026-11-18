from django.db.models import Q

from .models import Produit


def recommandes(produit, nombre=4):
    """Même marque ou même catégorie dans une fourchette de prix de plus ou moins 25 %."""
    bas, haut = int(produit.prix_actuel * 0.75), int(produit.prix_actuel * 1.25)
    return (
        Produit.objects.filter(actif=True, stock__gt=0)
        .filter(Q(marque=produit.marque) | Q(categorie=produit.categorie, prix_actuel__range=(bas, haut)))
        .exclude(pk=produit.pk)
        .select_related("marque", "categorie")
        .distinct()[:nombre]
    )
