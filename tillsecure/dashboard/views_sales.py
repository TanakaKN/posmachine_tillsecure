from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.db.models import Sum
from django.contrib import messages

from accounts.models import UserProfile
from shops.models import (
    Transaction,
    TransactionItem,
    Shop,
    Product,
    StockLog,
)


# =========================
# HELPERS
# =========================

def _require_shop_owner(user):
    return user.profile.role == UserProfile.ROLE_SHOP_OWNER


# =========================
# SALES — TODAY (BY SHOP)
# =========================

@login_required
def sales_today_view(request):
    if not _require_shop_owner(request.user):
        return render(request, "403.html", status=403)

    today = timezone.now().date()

    shops = (
        Shop.objects
        .filter(transactions__created_at__date=today)
        .distinct()
    )

    sales_by_shop = []

    for shop in shops:
        total = (
            Transaction.objects
            .filter(
                shop=shop,
                created_at__date=today
            )
            .aggregate(total=Sum("total_amount"))["total"]
            or 0
        )

        sales_by_shop.append({
            "shop": shop,
            "total": total,
        })

    return render(request, "dashboard/sales/today.html", {
        "sales_by_shop": sales_by_shop,
        "sidebar_template": "dashboard/sidebars/shop_owner.html",
    })


# =========================
# SALES — TODAY (BY SHOP → TELLER)
# =========================

@login_required
def sales_today_by_shop_view(request, shop_id):
    if not _require_shop_owner(request.user):
        return render(request, "403.html", status=403)

    today = timezone.now().date()
    shop = get_object_or_404(Shop, id=shop_id)

    transactions = (
        Transaction.objects
        .filter(
            shop=shop,
            created_at__date=today
        )
        .select_related("teller")
        .prefetch_related("items__product")
        .order_by("teller__username", "-created_at")
    )

    teller_groups = {}

    for txn in transactions:
        teller = txn.teller

        if teller not in teller_groups:
            teller_groups[teller] = {
                "teller": teller,
                "total": 0,
                "transactions": []
            }

        teller_groups[teller]["total"] += txn.total_amount
        teller_groups[teller]["transactions"].append(txn)

    return render(request, "dashboard/sales/by_shop.html", {
        "shop": shop,
        "teller_groups": teller_groups.values(),
        "sidebar_template": "dashboard/sidebars/shop_owner.html",
    })


# =========================
# 👁️ VIEW TRANSACTION DETAILS (READ-ONLY)
# =========================

@login_required
def transaction_detail_view(request, transaction_id):
    if not _require_shop_owner(request.user):
        return render(request, "403.html", status=403)

    transaction = get_object_or_404(
        Transaction.objects.select_related("shop", "teller")
        .prefetch_related("items__product"),
        id=transaction_id
    )

    return render(request, "dashboard/sales/transaction_detail.html", {
        "transaction": transaction,
        "sidebar_template": "dashboard/sidebars/shop_owner.html",
    })


# =========================
# 🔁 REVERSE TRANSACTION (POST ONLY)
# =========================

@login_required
def reverse_transaction_view(request, transaction_id):
    if not _require_shop_owner(request.user):
        return render(request, "403.html", status=403)

    if request.method != "POST":
        return redirect("dashboard")

    transaction = get_object_or_404(Transaction, id=transaction_id)

    # 🔁 Restore stock
    for item in transaction.items.select_related("product"):
        product = item.product

        before = product.stock_quantity
        after = before + item.quantity

        product.stock_quantity = after
        product.save()

        StockLog.objects.create(
            shop=transaction.shop,
            product=product,
            performed_by=request.user,
            action=StockLog.ACTION_ADJUST,
            quantity_before=before,
            quantity_after=after,
            note=f"Reversal of transaction #{transaction.id}",
        )

    shop_id = transaction.shop.id

    # ❌ Delete transaction (sales auto-adjust)
    transaction.delete()

    messages.success(
        request,
        "Transaction reversed successfully. Stock and sales updated."
    )

    return redirect("sales_today_by_shop", shop_id=shop_id)
