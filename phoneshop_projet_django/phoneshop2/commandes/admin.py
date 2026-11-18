from django.contrib import admin
from .models import Commande, LigneCommande


class LigneInline(admin.TabularInline):
    model = LigneCommande
    extra = 0
    can_delete = False
    readonly_fields = ("produit", "quantite", "prix_unitaire_achat")

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(Commande)
class CommandeAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "statut", "montant_total", "date_commande")
    list_filter = ("statut",)
    readonly_fields = ("montant_total",)
    inlines = [LigneInline]
