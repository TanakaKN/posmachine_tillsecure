from django.urls import path
from .views_inventory_logs import inventory_logs_view

urlpatterns = [
    path(
        "inventory/logs/",
        inventory_logs_view,
        name="inventory_logs"
    ),
]
