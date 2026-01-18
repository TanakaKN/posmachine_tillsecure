from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
import secrets
import string

from accounts.models import UserProfile
from shops.models import Shop, ShopMember


# =========================
# HELPERS
# =========================

def generate_password(length=10):
    chars = string.ascii_letters + string.digits
    return "".join(secrets.choice(chars) for _ in range(length))


def generate_username_from_name(full_name):
    base = full_name.lower().replace(" ", "")
    counter = 1
    username = base

    while User.objects.filter(username=username).exists():
        username = f"{base}{counter}"
        counter += 1

    return username


def get_shop_for_shop_owner(user):
    """
    Returns the shop a shop owner belongs to,
    whether primary owner OR secondary shop owner.
    """
    shop = Shop.objects.filter(owner=user).first()
    if shop:
        return shop

    membership = (
        ShopMember.objects
        .select_related("shop")
        .filter(user=user)
        .first()
    )
    return membership.shop if membership else None


# =========================
# STAFF LIST
# =========================

@login_required
def staff_list_view(request):
    user = request.user

    if user.profile.role != UserProfile.ROLE_SHOP_OWNER:
        messages.error(request, "Unauthorized access.")
        return redirect("dashboard")

    shop = get_shop_for_shop_owner(user)
    if not shop:
        messages.error(request, "No shop associated with your account.")
        return redirect("dashboard")

    staff = (
        ShopMember.objects
        .filter(shop=shop)
        .select_related("user", "user__profile")
    )

    created_credentials = request.session.pop("created_credentials", None)

    return render(request, "dashboard/staff_list.html", {
        "shop": shop,
        "staff": staff,
        "created_credentials": created_credentials,
        "sidebar_template": "dashboard/sidebars/shop_owner.html",
    })


# =========================
# STAFF CREATE
# =========================

@login_required
def staff_create_view(request):
    user = request.user

    if user.profile.role != UserProfile.ROLE_SHOP_OWNER:
        messages.error(request, "Unauthorized action.")
        return redirect("dashboard")

    shop = get_shop_for_shop_owner(user)
    if not shop:
        messages.error(request, "No shop associated with your account.")
        return redirect("dashboard")

    if request.method == "POST":
        full_name = request.POST.get("full_name", "").strip()
        role = request.POST.get("role")

        if not full_name or not role:
            messages.error(request, "All fields are required.")
            return redirect("staff_create")

        username = generate_username_from_name(full_name)
        password = generate_password()

        # ✅ Create user
        new_user = User.objects.create_user(
            username=username,
            password=password
        )

        # ✅ SAFELY create or update profile
        profile, created = UserProfile.objects.get_or_create(
            user=new_user,
            defaults={
                "role": role,
                "must_change_password": True,
            }
        )

        if not created:
            profile.role = role
            profile.must_change_password = True
            profile.save()

        # ✅ Attach to shop
        ShopMember.objects.create(
            shop=shop,
            user=new_user
        )

        request.session["created_credentials"] = {
            "username": username,
            "password": password,
            "role": role,
        }

        messages.success(request, "Staff member created successfully.")
        return redirect("staff_list")

    return render(request, "dashboard/staff_create.html", {
        "shop": shop,
        "sidebar_template": "dashboard/sidebars/shop_owner.html",
    })


# =========================
# STAFF DELETE (FULL CASCADE)
# =========================

@login_required
def staff_delete_view(request, member_id):
    user = request.user

    if user.profile.role != UserProfile.ROLE_SHOP_OWNER:
        messages.error(request, "Unauthorized action.")
        return redirect("dashboard")

    shop = get_shop_for_shop_owner(user)
    if not shop:
        messages.error(request, "No shop associated with your account.")
        return redirect("dashboard")

    member = get_object_or_404(
        ShopMember,
        id=member_id,
        shop=shop
    )

    if member.user == user:
        messages.error(request, "You cannot delete yourself.")
        return redirect("staff_list")

    if member.user == shop.owner:
        messages.error(request, "You cannot delete the primary shop owner.")
        return redirect("staff_list")

    # 🔥 FULL CASCADE DELETE
    member.user.delete()

    messages.success(request, "Staff member deleted permanently.")
    return redirect("staff_list")
