# PhoneShop Cameroun

Site e-commerce de vente de téléphones (TP fil rouge GI 343, IUT de Douala).
Django 5 + PostgreSQL (Supabase) + Render, paiement Mobile Money avec webhook HMAC-SHA256.

## Installation locale

```bash
python -m venv venv
source venv/bin/activate          # Windows : venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env              # Windows : copy .env.example .env
python manage.py makemigrations catalogue comptes marketing commandes paiements
python manage.py migrate
python manage.py seed_demo
python manage.py createsuperuser
python manage.py runserver
```

Site : http://127.0.0.1:8000/ - Administration : http://127.0.0.1:8000/gestion/

## Tests

```bash
python manage.py test
```

## Commandes utiles

| Commande | Rôle |
|---|---|
| `python manage.py simuler_webhook REFERENCE` | Simule la confirmation de l'agrégateur (succès) |
| `python manage.py simuler_webhook REFERENCE --statut FAILED` | Simule un échec |
| `python manage.py simuler_webhook REFERENCE --falsifier` | Signature falsifiée (Test 2) |
| `python manage.py relancer_paniers --heures 0` | Relance des paniers abandonnés (0 pour tester) |
| `python manage.py verifier_paiements` | Interroge Campay sur les paiements PENDING (si le webhook n'est pas arrivé) |
| `python manage.py expirer_paiements` | Passe en FAILED les paiements PENDING trop anciens |

## Structure

`catalogue` (produits, recherche, filtres, WebP) - `comptes` (inscription, adresses, consentement) -
`panier` (session) - `commandes` (commande, prix figé) - `paiements` (connecteur, webhook) -
`marketing` (relance des paniers) - `pages` (pages légales).

## Paiement Mobile Money avec Campay

1. Créer un compte sur campay.net et une application (mode démo pour les tests).
2. Récupérer le **nom d'utilisateur**, le **mot de passe** de l'application et la **clé de webhook**.
3. Dans `.env` : `PAYMENT_BACKEND=campay`, `CAMPAY_BASE_URL=https://demo.campay.net/api`,
   `CAMPAY_APP_USERNAME`, `CAMPAY_APP_PASSWORD`, `CAMPAY_WEBHOOK_KEY`.
4. Dans le tableau de bord Campay, renseigner l'URL de webhook : `https://TON-SITE/paiement/campay/webhook/`
   (en local, Campay ne peut pas joindre `127.0.0.1` : le site interroge alors lui-même Campay toutes les 5 secondes).
5. Appliquer les nouvelles migrations : `python manage.py makemigrations paiements` puis `python manage.py migrate`.
