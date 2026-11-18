from django.urls import path
from . import views

app_name = "paiements"
urlpatterns = [
    path("webhook/", views.webhook, name="webhook"),
    path("campay/webhook/", views.webhook_campay, name="webhook_campay"),
]
