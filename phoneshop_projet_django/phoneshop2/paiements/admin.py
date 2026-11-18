from django.contrib import admin
from .models import Paiement


@admin.register(Paiement)
class PaiementAdmin(admin.ModelAdmin):
    list_display = ("reference_transaction", "commande", "operateur", "statut", "date_creation")
    list_filter = ("statut", "operateur")
