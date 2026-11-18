from catalogue.models import Produit


class Panier:
    """Panier conservé dans la session : {"id_produit": quantite}."""

    def __init__(self, request):
        self.session = request.session
        self.data = dict(self.session.get("panier", {}))

    def _enregistrer(self):
        self.session["panier"] = self.data
        self.session.modified = True

    def ajouter(self, produit, quantite=1):
        cle = str(produit.pk)
        self.modifier(produit, self.data.get(cle, 0) + quantite)

    def modifier(self, produit, quantite):
        cle = str(produit.pk)
        quantite = min(quantite, produit.stock)  # RG-P2 : jamais plus que le stock
        if quantite <= 0:
            self.data.pop(cle, None)
        else:
            self.data[cle] = quantite
        self._enregistrer()

    def retirer(self, produit):
        self.data.pop(str(produit.pk), None)
        self._enregistrer()

    def vider(self):
        self.data = {}
        self._enregistrer()

    def lignes(self):
        resultat = []
        for p in Produit.objects.filter(pk__in=list(self.data.keys()), actif=True).select_related("marque"):
            q = min(self.data[str(p.pk)], p.stock)
            if q > 0:
                resultat.append({"produit": p, "quantite": q, "total": q * p.prix_actuel})
        return resultat

    @property
    def total(self):
        return sum(l["total"] for l in self.lignes())
