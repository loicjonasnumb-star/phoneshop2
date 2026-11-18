from .models import PanierAbandonne


def sauvegarder_panier(user, panier):
    """Enregistre l'état du panier ; supprime l'instantané si le panier est vide."""
    if not panier.data:
        PanierAbandonne.objects.filter(user=user).delete()
        return
    PanierAbandonne.objects.update_or_create(
        user=user, defaults={"contenu": panier.data, "relance_envoyee": False})


def supprimer_sauvegarde(user):
    PanierAbandonne.objects.filter(user=user).delete()
