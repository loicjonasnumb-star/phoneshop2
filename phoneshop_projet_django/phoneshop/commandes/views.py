import logging

from django.conf import settings
from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Count, Sum
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render

from catalogue.models import Produit
from comptes.models import Adresse
from marketing.services import supprimer_sauvegarde
from paiements.models import Paiement
from paiements.services import initier_paiement, nouvelle_reference, synchroniser_paiement
from panier.panier import Panier

from .forms import CommandeForm
from .models import Commande, LigneCommande
from .services import StockInsuffisant, creer_commande

logger = logging.getLogger("paiements")


@login_required
def passer_commande(request):
    panier = Panier(request)
    lignes = panier.lignes()
    if not lignes:
        messages.info(request, "Votre panier est vide.")
        return redirect("panier:voir")
    form = CommandeForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        d = form.cleaned_data
        try:
            with transaction.atomic():
                adresse = Adresse.objects.create(
                    user=request.user, ville=d["ville"], quartier=d["quartier"], details=d["details"])
                commande = creer_commande(request.user, adresse, [(l["produit"], l["quantite"]) for l in lignes])
                paiement = Paiement.objects.create(
                    commande=commande, operateur=d["operateur"], numero_mobile=d["numero_mobile"],
                    reference_transaction=nouvelle_reference())
        except StockInsuffisant as erreur:
            messages.error(request, str(erreur))
            return redirect("panier:voir")
        try:
            initier_paiement(paiement)
        except Exception:
            logger.exception("Échec de l'initiation du paiement %s", paiement.reference_transaction)
            paiement.echouer()
            messages.error(request, "Le paiement n'a pas pu être lancé. Veuillez réessayer.")
        else:
            panier.vider()
            supprimer_sauvegarde(request.user)
        return redirect("commandes:statut", pk=commande.pk)
    return render(request, "commandes/checkout.html", {
        "form": form, "lignes": lignes, "total": sum(l["total"] for l in lignes)})


@login_required
def statut(request, pk):
    commande = get_object_or_404(Commande.objects.prefetch_related("lignes__produit"), pk=pk, user=request.user)
    paiement = commande.paiements.order_by("-date_creation").first()
    return render(request, "commandes/statut.html", {"commande": commande, "paiement": paiement})


@login_required
def statut_json(request, pk):
    commande = get_object_or_404(Commande, pk=pk, user=request.user)
    if commande.statut == "PENDING" and settings.PAYMENT_BACKEND == "campay":
        # Filet de sécurité : on interroge Campay si le webhook n'est pas (encore) arrivé
        paiement = commande.paiements.filter(statut="PENDING").exclude(reference_agregateur="").first()
        if paiement:
            try:
                synchroniser_paiement(paiement)
            except Exception:
                logger.warning("Synchronisation Campay impossible pour %s", paiement.reference_transaction)
            commande.refresh_from_db()
    return JsonResponse({"statut": commande.statut})


@staff_member_required
def tableau_bord(request):
    payees = Commande.objects.filter(statut__in=["PAID", "SHIPPED", "DELIVERED"])
    return render(request, "commandes/tableau_bord.html", {
        "chiffre": payees.aggregate(t=Sum("montant_total"))["t"] or 0,
        "nb_payees": payees.count(),
        "par_statut": Commande.objects.values("statut").annotate(n=Count("id")).order_by("statut"),
        "top": Produit.objects.annotate(v=Sum("lignecommande__quantite")).filter(v__gt=0).order_by("-v")[:5],
    })
