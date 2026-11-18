from django.core.management.base import BaseCommand

from catalogue.models import Categorie, Marque, Produit


class Command(BaseCommand):
    help = "Ajoute des produits de démonstration (catégories, marques, 5 téléphones)."

    def handle(self, *args, **options):
        phones, _ = Categorie.objects.get_or_create(nom="Smartphones")
        Categorie.objects.get_or_create(nom="Accessoires")
        marques = {n: Marque.objects.get_or_create(nom=n)[0] for n in ["Samsung", "Apple", "Tecno", "Infinix", "Xiaomi"]}
        donnees = [
            ("Galaxy A15", "Samsung", 95000, 20, "neuf", 128, "Écran 6,5 pouces, batterie longue durée."),
            ("iPhone 12", "Apple", 280000, 5, "reconditionne", 64, "Reconditionné, très bon état, garantie 12 mois."),
            ("Tecno Spark 20", "Tecno", 75000, 30, "neuf", 128, "Batterie 5000 mAh."),
            ("Infinix Hot 40", "Infinix", 105000, 15, "neuf", 256, "Écran 6,78 pouces, 256 Go."),
            ("Redmi Note 13", "Xiaomi", 130000, 12, "neuf", 128, "Appareil photo 108 MP."),
        ]
        for nom, marque, prix, stock, etat, go, desc in donnees:
            Produit.objects.get_or_create(nom=nom, defaults=dict(
                marque=marques[marque], categorie=phones, prix_actuel=prix, stock=stock,
                etat=etat, stockage_go=go, description=desc))
        self.stdout.write(self.style.SUCCESS("Données de démonstration ajoutées."))
