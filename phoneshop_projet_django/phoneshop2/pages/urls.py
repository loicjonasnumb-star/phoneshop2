from django.urls import path
from django.views.generic import TemplateView

app_name = "pages"
urlpatterns = [
    path("mentions-legales/", TemplateView.as_view(template_name="pages/mentions.html"), name="mentions"),
    path("cgv/", TemplateView.as_view(template_name="pages/cgv.html"), name="cgv"),
    path("retours/", TemplateView.as_view(template_name="pages/retours.html"), name="retours"),
    path("confidentialite/", TemplateView.as_view(template_name="pages/confidentialite.html"), name="confidentialite"),
]
