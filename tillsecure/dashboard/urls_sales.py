from django.urls import path
from . import views_sales

urlpatterns = [
    # =========================
    # TODAY SALES (BY SHOP)
    # =========================
    path(
        "sales/",
        views_sales.sales_today_view,
        name="sales_today"
    ),

    # =========================
    # TODAY SALES FOR ONE SHOP (BY TELLER)
    # =========================
    path(
        "sales/shop/<int:shop_id>/",
        views_sales.sales_today_by_shop_view,
        name="sales_today_by_shop"
    ),

    # =========================
    # REVERSE A TRANSACTION
    # =========================
    path(
        "sales/transaction/<int:transaction_id>/reverse/",
        views_sales.reverse_transaction_view,
        name="reverse_transaction"
    ),

    # =========================
    # TRANSACTION DETAIL VIEW
    # =========================
    path(
    "sales/transaction/<int:transaction_id>/",
    views_sales.transaction_detail_view,
    name="transaction_detail"
),

]
