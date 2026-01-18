from django.urls import path
from . import views_inventory

urlpatterns = [
    # =========================
    # INVENTORY LIST + SEARCH
    # =========================
    path(
        "inventory/",
        views_inventory.inventory_list_view,
        name="inventory_list"
    ),

    # =========================
    # ADD NEW PRODUCT
    # =========================
    path(
        "inventory/add/",
        views_inventory.inventory_add_product_view,
        name="inventory_add_product"
    ),

    # =========================
    # ADJUST STOCK QUANTITY
    # =========================
    path(
        "inventory/<int:product_id>/adjust/",
        views_inventory.inventory_adjust_stock_view,
        name="inventory_adjust_stock"
    ),

    # =========================
    # UPDATE PRODUCT PRICE
    # =========================
    path(
        "inventory/<int:product_id>/price/",
        views_inventory.inventory_update_price_view,
        name="inventory_update_price"
    ),

    # =========================
    # DEACTIVATE PRODUCT (SOFT DELETE)
    # =========================
    path(
        "inventory/<int:product_id>/deactivate/",
        views_inventory.inventory_deactivate_product_view,
        name="inventory_deactivate_product"
    ),
]
