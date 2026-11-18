from django.contrib import admin
from .models import Categorie, Marque, Produit

admin.site.register(Categorie)
admin.site.register(Marque)


@admin.register(Produit)
class ProduitAdmin(admin.ModelAdmin):
    list_display = ("nom", "marque", "etat", "stockage_go", "prix_actuel", "stock", "actif")
    list_filter = ("marque", "categorie", "etat", "actif")
    search_fields = ("nom",)
