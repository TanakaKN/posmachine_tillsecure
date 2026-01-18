from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Q
from django.contrib import messages

from accounts.models import UserProfile
from shops.models import Product, Shop, StockLog


# =========================
# HELPERS
# =========================

def _user_shops(user):
    owned = Shop.objects.filter(owner=user)
    member = Shop.objects.filter(members__user=user)
    return (owned | member).distinct()


def _require_shop_owner(user):
    return user.profile.role == UserProfile.ROLE_SHOP_OWNER


# =========================
# INVENTORY LIST
# =========================

@login_required
def inventory_list_view(request):
    if not _require_shop_owner(request.user):
        return render(request, "403.html", status=403)

    shops = _user_shops(request.user)
    query = request.GET.get("q", "").strip()

    products = Product.objects.filter(shop__in=shops)

    if query:
        products = products.filter(Q(name__icontains=query))

    products = products.select_related("shop").order_by("name")

    return render(request, "dashboard/inventory/list.html", {
        "products": products,
        "query": query,
        "sidebar_template": "dashboard/sidebars/shop_owner.html",
    })


# =========================
# ADD PRODUCT
# =========================

@login_required
def inventory_add_product_view(request):
    if not _require_shop_owner(request.user):
        return render(request, "403.html", status=403)

    if request.method == "POST":
        name = request.POST.get("name")
        price = request.POST.get("price")
        quantity = request.POST.get("quantity")
        shop_id = request.POST.get("shop_id")

        shop = get_object_or_404(Shop, id=shop_id)

        product = Product.objects.create(
            shop=shop,
            name=name,
            price=price,
            stock_quantity=int(quantity),
            is_active=True,
        )

        StockLog.objects.create(
            shop=shop,
            product=product,
            performed_by=request.user,
            action=StockLog.ACTION_ADD,
            quantity_before=0,
            quantity_after=product.stock_quantity,
            note="Initial product creation",
        )

        messages.success(request, "Product added successfully.")

    return redirect("inventory_list")


# =========================
# UPDATE PRICE (AUDITED)
# =========================

@login_required
def inventory_update_price_view(request, product_id):
    if not _require_shop_owner(request.user):
        return render(request, "403.html", status=403)

    product = get_object_or_404(Product, id=product_id)

    if request.method == "POST":
        new_price = request.POST.get("price")

        old_price = product.price
        product.price = new_price
        product.save()

        StockLog.objects.create(
            shop=product.shop,
            product=product,
            performed_by=request.user,
            action=StockLog.ACTION_ADJUST,
            quantity_before=0,
            quantity_after=0,
            note=f"Price changed from {old_price} to {new_price}",
        )

        messages.success(request, "Price updated successfully.")

    return redirect("inventory_list")


# =========================
# ADJUST STOCK
# =========================

@login_required
def inventory_adjust_stock_view(request, product_id):
    if not _require_shop_owner(request.user):
        return render(request, "403.html", status=403)

    product = get_object_or_404(Product, id=product_id)

    if request.method == "POST":
        adjustment = int(request.POST.get("adjustment"))
        note = request.POST.get("note", "")

        before = product.stock_quantity
        after = max(0, before + adjustment)

        product.stock_quantity = after
        product.save()

        StockLog.objects.create(
            shop=product.shop,
            product=product,
            performed_by=request.user,
            action=StockLog.ACTION_ADJUST,
            quantity_before=before,
            quantity_after=after,
            note=note or "Manual stock adjustment",
        )

        messages.success(request, "Stock updated successfully.")

    return redirect("inventory_list")


# =========================
# DEACTIVATE PRODUCT (SAFE)
# =========================

@login_required
def inventory_deactivate_product_view(request, product_id):
    if not _require_shop_owner(request.user):
        return render(request, "403.html", status=403)

    product = get_object_or_404(Product, id=product_id)

    product.is_active = False
    product.save()

    StockLog.objects.create(
        shop=product.shop,
        product=product,
        performed_by=request.user,
        action=StockLog.ACTION_REMOVE,
        quantity_before=product.stock_quantity,
        quantity_after=product.stock_quantity,
        note="Product deactivated",
    )

    messages.success(request, "Product deactivated successfully.")

    return redirect("inventory_list")
