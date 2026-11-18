def panier(request):
    donnees = request.session.get("panier", {}) if hasattr(request, "session") else {}
    return {"panier_count": sum(donnees.values())}
