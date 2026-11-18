from datetime import timedelta

from django.conf import settings
from django.core.mail import send_mail
from django.core.management.base import BaseCommand
from django.utils import timezone

from catalogue.models import Produit
from marketing.models import PanierAbandonne


class Command(BaseCommand):
    help = "Envoie un email de relance pour les paniers abandonnés (clients ayant donné leur consentement)."

    def add_arguments(self, parser):
        parser.add_argument("--heures", type=float, default=24, help="Délai avant relance (24 h par défaut ; 0 pour tester)")

    def handle(self, *args, **options):
        seuil = timezone.now() - timedelta(hours=options["heures"])
        paniers = PanierAbandonne.objects.filter(
            date_abandon__lte=seuil, relance_envoyee=False, user__profil__consentement=True,
        ).select_related("user")
        envoyes = 0
        for p in paniers:
            produits = Produit.objects.filter(pk__in=list(p.contenu.keys()))
            lignes = "\n".join(f"- {x.nom} ({x.prix_actuel} FCFA)" for x in produits)
            send_mail(
                "Vous avez oublié quelque chose dans votre panier",
                f"Bonjour {p.user.first_name},\n\nVotre panier vous attend :\n{lignes}\n\n"
                f"Finalisez votre commande : {settings.SITE_URL}/panier/\n\nL'équipe PhoneShop",
                settings.DEFAULT_FROM_EMAIL, [p.user.email], fail_silently=True)
            p.relance_envoyee = True
            p.save(update_fields=["relance_envoyee"])
            envoyes += 1
        self.stdout.write(self.style.SUCCESS(f"{envoyes} relance(s) envoyée(s)."))
