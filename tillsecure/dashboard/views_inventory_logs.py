from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.contrib import messages

from accounts.models import UserProfile
from shops.models import Shop, StockLog


@login_required
def inventory_logs_view(request):
    """
    Inventory audit logs.
    ONLY accessible by MAIN shop owner.
    """

    user = request.user

    # 🔒 Must be shop owner
    if user.profile.role != UserProfile.ROLE_SHOP_OWNER:
        messages.error(request, "Unauthorized access.")
        return redirect("dashboard")

    # 🔒 Must be MAIN shop owner (not secondary)
    shop = Shop.objects.filter(owner=user).first()
    if not shop:
        messages.error(request, "Only the primary shop owner can view logs.")
        return redirect("shop_owner_dashboard")

    logs = (
        StockLog.objects
        .filter(shop=shop)
        .select_related("product", "performed_by")
        .order_by("-created_at")[:100]
    )

    return render(request, "dashboard/inventory/logs.html", {
        "shop": shop,
        "logs": logs,
        "sidebar_template": "dashboard/sidebars/shop_owner.html",
    })
