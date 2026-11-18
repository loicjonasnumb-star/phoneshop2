from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import AdresseForm, InscriptionForm
from .models import Adresse


def inscription(request):
    form = InscriptionForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "Compte créé. Bienvenue sur PhoneShop !")
        return redirect("comptes:espace")
    return render(request, "comptes/inscription.html", {"form": form})


@login_required
def espace(request):
    return render(request, "comptes/espace.html", {
        "commandes": request.user.commandes.all().order_by("-date_commande"),
        "adresses": request.user.adresses.all(),
        "form": AdresseForm(),
    })


@login_required
@require_POST
def adresse_ajouter(request):
    form = AdresseForm(request.POST)
    if form.is_valid():
        adresse = form.save(commit=False)
        adresse.user = request.user
        adresse.save()
        messages.success(request, "Adresse ajoutée.")
    return redirect("comptes:espace")


@login_required
@require_POST
def adresse_supprimer(request, pk):
    get_object_or_404(Adresse, pk=pk, user=request.user).delete()
    return redirect("comptes:espace")
