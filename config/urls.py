"""Корневые маршруты. Бизнес-API в этот спринт не входит."""

from django.contrib import admin
from django.urls import include, path

admin.site.site_header = "Нейрокадастр.Договоры"
admin.site.site_title = "Нейрокадастр.Договоры"
admin.site.index_title = "Служебный раздел"

urlpatterns = [
    path("", include("apps.health.urls")),
    path("admin/", admin.site.urls),
]
