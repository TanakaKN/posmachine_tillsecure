from decimal import Decimal
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.contrib.auth.models import User

from accounts.models import UserProfile
from shops.models import (
    Shop,
    Product,
    Transaction,
    TransactionItem,
    Verification,
    ShopMember,
    StockLog,  # ✅ REQUIRED FOR STOCK AUDIT
)


# --------------------
# HELPERS
# --------------------
def _ensure_profile(user):
    profile, _ = UserProfile.objects.get_or_create(
        user=user,
        defaults={'role': UserProfile.ROLE_TELLER}
    )
    return profile


def _require_role(request, allowed_roles):
    profile = _ensure_profile(request.user)
    if profile.role not in allowed_roles:
        return redirect('dashboard')
    return None


def _get_cart(request):
    return request.session.get('cart', {})


def _save_cart(request, cart):
    request.session['cart'] = cart
    request.session.modified = True


def _get_user_shops(user):
    """
    Returns all shops a user owns OR is a member of.
    This guarantees visibility for secondary shop owners.
    """
    owned = Shop.objects.filter(owner=user)
    member = Shop.objects.filter(members__user=user)
    return (owned | member).distinct()


# --------------------
# DASHBOARD ROUTER
# --------------------
@login_required
def dashboard_home(request):
    profile = _ensure_profile(request.user)

    if profile.role == UserProfile.ROLE_PLATFORM_OWNER:
        return redirect('platform_dashboard')
    if profile.role == UserProfile.ROLE_SHOP_OWNER:
        return redirect('shop_owner_dashboard')
    if profile.role == UserProfile.ROLE_TELLER:
        return redirect('teller_dashboard')
    if profile.role == UserProfile.ROLE_SECURITY:
        return redirect('security_dashboard')

    return redirect('login')


# --------------------
# PLATFORM OWNER
# --------------------
@login_required
def platform_dashboard(request):
    guard = _require_role(request, [UserProfile.ROLE_PLATFORM_OWNER])
    if guard:
        return guard

    total_shops = Shop.objects.count()
    total_users = User.objects.count()
    total_transactions = Transaction.objects.count()

    today = timezone.now().date()
    today_revenue = sum(
        t.total_amount
        for t in Transaction.objects.filter(created_at__date=today)
    )

    recent_transactions = (
        Transaction.objects
        .select_related('shop', 'teller')
        .order_by('-created_at')[:10]
    )

    return render(request, 'dashboard/platform_owner.html', {
        'total_shops': total_shops,
        'total_users': total_users,
        'total_transactions': total_transactions,
        'today_revenue': today_revenue,
        'recent_transactions': recent_transactions,
        'sidebar_template': 'dashboard/sidebars/platform_owner.html'
    })


# --------------------
# SHOP OWNER
# --------------------
@login_required
def shop_owner_dashboard(request):
    guard = _require_role(request, [UserProfile.ROLE_SHOP_OWNER])
    if guard:
        return guard

    shops = _get_user_shops(request.user)

    if not shops.exists():
        return render(request, 'dashboard/shop_owner_sales.html', {
            'transactions': [],
            'today_total': Decimal('0.00'),
            'sidebar_template': 'dashboard/sidebars/shop_owner.html',
        })

    transactions = (
        Transaction.objects
        .filter(shop__in=shops)
        .select_related('teller', 'shop')
        .order_by('-created_at')
    )

    today = timezone.now().date()
    today_total = sum(
        t.total_amount
        for t in transactions
        if t.created_at.date() == today
    )

    return render(request, 'dashboard/shop_owner_sales.html', {
        'transactions': transactions[:10],
        'today_total': today_total,
        'sidebar_template': 'dashboard/sidebars/shop_owner.html'
    })


# --------------------
# TELLER (POS)
# --------------------
@login_required
def teller_dashboard(request):
    guard = _require_role(request, [UserProfile.ROLE_TELLER])
    if guard:
        return guard

    products = Product.objects.filter(is_active=True)
    cart = _get_cart(request)

    if request.method == 'POST' and 'add_product' in request.POST:
        product = get_object_or_404(Product, id=request.POST['product_id'])
        pid = str(product.id)

        if pid not in cart:
            cart[pid] = {
                'name': product.name,
                'price': str(product.price),
                'qty': 1
            }
        else:
            cart[pid]['qty'] += 1

        _save_cart(request, cart)
        return redirect('teller_dashboard')

    if request.method == 'POST' and 'update_qty' in request.POST:
        pid = request.POST['product_id']
        action = request.POST['action']

        if pid in cart:
            cart[pid]['qty'] += 1 if action == 'inc' else -1
            if cart[pid]['qty'] <= 0:
                del cart[pid]

        _save_cart(request, cart)
        return redirect('teller_dashboard')

    # --------------------
    # ✅ COMPLETE SALE (WITH STOCK ADJUSTMENT)
    # --------------------
    if request.method == 'POST' and 'complete_sale' in request.POST:
        if cart:
            first_product = Product.objects.get(id=list(cart.keys())[0])
            shop = first_product.shop

            total = sum(
                Decimal(item['price']) * item['qty']
                for item in cart.values()
            )

            transaction = Transaction.objects.create(
                shop=shop,
                teller=request.user,
                total_amount=total
            )

            for pid, item in cart.items():
                product = Product.objects.get(id=pid)

                qty_sold = item['qty']
                before = product.stock_quantity
                after = max(0, before - qty_sold)

                # 🔽 Reduce stock
                product.stock_quantity = after
                product.save()

                # 🧾 Save transaction item
                TransactionItem.objects.create(
                    transaction=transaction,
                    product=product,
                    quantity=qty_sold,
                    price_at_sale=item['price']
                )

                # 📘 Stock audit log
                StockLog.objects.create(
                    shop=shop,
                    product=product,
                    performed_by=request.user,
                    action=StockLog.ACTION_SALE,
                    quantity_before=before,
                    quantity_after=after,
                    note=f"Sale via transaction #{transaction.id}",
                )

            request.session['cart'] = {}

        return redirect('teller_dashboard')

    total = sum(
        Decimal(item['price']) * item['qty']
        for item in cart.values()
    )

    return render(request, 'dashboard/teller_pos.html', {
        'products': products,
        'cart': cart,
        'total': total,
        'sidebar_template': 'dashboard/sidebars/teller.html'
    })


# --------------------
# SECURITY
# --------------------
@login_required
def security_dashboard(request):
    guard = _require_role(request, [UserProfile.ROLE_SECURITY])
    if guard:
        return guard

    if request.method == 'POST':
        txn = get_object_or_404(Transaction, id=request.POST['transaction_id'])

        Verification.objects.update_or_create(
            transaction=txn,
            defaults={
                'security_user': request.user,
                'status': request.POST['status'],
                'note': request.POST.get('note', '')
            }
        )

        return redirect('security_dashboard')

    transactions = (
        Transaction.objects
        .select_related('teller', 'shop')
        .prefetch_related('items__product', 'verification')
        .order_by('-created_at')[:10]
    )

    return render(request, 'dashboard/security.html', {
        'transactions': transactions,
        'sidebar_template': 'dashboard/sidebars/security.html'
    })
