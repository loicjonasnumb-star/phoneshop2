from django.core.paginator import Paginator
from django.db.models import F, Q, Sum
from django.shortcuts import get_object_or_404, render

from .models import Categorie, Marque, Produit
from .services import recommandes


def _entier(valeur):
    try:
        return int(valeur)
    except (TypeError, ValueError):
        return None


def accueil(request):
    populaires = (
        Produit.objects.filter(actif=True)
        .annotate(vendus=Sum("lignecommande__quantite", filter=Q(lignecommande__commande__statut="PAID")))
        .order_by(F("vendus").desc(nulls_last=True), "-date_ajout")
        .select_related("marque")[:4]
    )
    return render(request, "catalogue/accueil.html", {
        "marques": Marque.objects.all(), "populaires": populaires,
    })


def liste_produits(request):
    produits = Produit.objects.filter(actif=True).select_related("marque", "categorie")

    q = request.GET.get("q", "").strip()
    if q:
        # Filtre paramétré par l'ORM : la saisie ' OR '1'='1 est traitée comme une simple chaîne
        produits = produits.filter(Q(nom__icontains=q) | Q(marque__nom__icontains=q) | Q(description__icontains=q))
    if _entier(request.GET.get("marque")):
        produits = produits.filter(marque_id=_entier(request.GET["marque"]))
    if _entier(request.GET.get("categorie")):
        produits = produits.filter(categorie_id=_entier(request.GET["categorie"]))
    if request.GET.get("etat") in ("neuf", "reconditionne"):
        produits = produits.filter(etat=request.GET["etat"])
    if _entier(request.GET.get("prix_max")) is not None:
        produits = produits.filter(prix_actuel__lte=_entier(request.GET["prix_max"]))
    if _entier(request.GET.get("stockage")):
        produits = produits.filter(stockage_go=_entier(request.GET["stockage"]))

    tri = request.GET.get("tri", "recent")
    produits = produits.order_by({"prix_asc": "prix_actuel", "prix_desc": "-prix_actuel"}.get(tri, "-date_ajout"))

    page = Paginator(produits, 12).get_page(request.GET.get("page"))
    params = request.GET.copy()
    params.pop("page", None)
    return render(request, "catalogue/liste.html", {
        "page_obj": page, "q": q, "marques": Marque.objects.all(), "categories": Categorie.objects.all(),
        "params": params.urlencode(), "valeurs": request.GET,
    })


def detail_produit(request, slug):
    produit = get_object_or_404(Produit.objects.select_related("marque", "categorie"), slug=slug, actif=True)
    return render(request, "catalogue/detail.html", {"produit": produit, "similaires": recommandes(produit)})
