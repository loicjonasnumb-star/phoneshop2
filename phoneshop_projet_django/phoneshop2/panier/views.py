from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from catalogue.models import Produit
from marketing.services import sauvegarder_panier

from .panier import Panier


def _suite(request, panier):
    if request.user.is_authenticated:
        sauvegarder_panier(request.user, panier)


def voir(request):
    panier = Panier(request)
    lignes = panier.lignes()
    return render(request, "panier/panier.html", {"lignes": lignes, "total": sum(l["total"] for l in lignes)})


@require_POST
def ajouter(request, pk):
    produit = get_object_or_404(Produit, pk=pk, actif=True)
    if produit.stock <= 0:
        messages.error(request, "Produit indisponible.")
        return redirect(produit)
    panier = Panier(request)
    panier.ajouter(produit, 1)
    _suite(request, panier)
    messages.success(request, f"{produit.nom} ajouté au panier.")
    return redirect("panier:voir")


@require_POST
def modifier(request, pk):
    produit = get_object_or_404(Produit, pk=pk)
    try:
        quantite = int(request.POST.get("quantite", 1))
    except ValueError:
        quantite = 1
    panier = Panier(request)
    panier.modifier(produit, quantite)
    _suite(request, panier)
    return redirect("panier:voir")


@require_POST
def retirer(request, pk):
    produit = get_object_or_404(Produit, pk=pk)
    panier = Panier(request)
    panier.retirer(produit)
    _suite(request, panier)
    return redirect("panier:voir")
