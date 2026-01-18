from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages

from accounts.models import UserProfile
from shops.models import Shop


# =========================
# PUBLIC PAGES
# =========================

def landing_view(request):
    return render(request, "landing.html")


def login_view(request):
    """
    Authenticates user and enforces password change safely.
    """
    error = None

    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)

        if user:
            login(request, user)

            # 🔐 Enforce password change
            if hasattr(user, "profile") and user.profile.must_change_password:
                request.session.flush()   # ⬅️ CRITICAL
                login(request, user)
                return redirect("force_password_change")

            return redirect("dashboard")

        else:
            error = "Invalid username or password"

    return render(request, "login.html", {"error": error})


def logout_view(request):
    logout(request)
    return redirect("login")


# =========================
# HELPERS (SAFE GENERATORS)
# =========================

def generate_unique_username(base_username):
    username = base_username
    counter = 1

    while User.objects.filter(username=username).exists():
        username = f"{base_username}{counter}"
        counter += 1

    return username


def generate_unique_shop_name(base_name):
    name = base_name
    counter = 1

    while Shop.objects.filter(name=name).exists():
        name = f"{base_name}-{counter}"
        counter += 1

    return name


# =========================
# FEATURE A — SHOP CREATION
# =========================

def register_shop_view(request):
    error = None

    if request.method == "POST":
        base_shop_name = request.POST.get("shop_name", "").strip()
        base_username = request.POST.get("username", "").strip()
        email = request.POST.get("email", "").strip()
        password = request.POST.get("password")

        if not base_shop_name or not base_username or not password:
            error = "All required fields must be filled."
        else:
            shop_name = generate_unique_shop_name(base_shop_name)
            username = generate_unique_username(base_username)

            user = User.objects.create_user(
                username=username,
                email=email,
                password=password
            )

            profile, _ = UserProfile.objects.get_or_create(user=user)
            profile.role = UserProfile.ROLE_SHOP_OWNER
            profile.must_change_password = False  # shop owner NOT forced
            profile.save()

            Shop.objects.create(
                name=shop_name,
                owner=user
            )

            login(request, user)
            return redirect("shop_owner_dashboard")

    return render(request, "register_shop.html", {"error": error})


# =========================
# PASSWORD ENFORCEMENT
# =========================

@login_required
def force_password_change_view(request):
    """
    Forces user to change password on first login.
    """
    user = request.user

    # ✅ Safety: if already changed, don't trap user
    if not user.profile.must_change_password:
        return redirect("dashboard")

    if request.method == "POST":
        new_password = request.POST.get("password")
        confirm_password = request.POST.get("confirm_password")

        if not new_password or not confirm_password:
            messages.error(request, "All fields are required.")
        elif new_password != confirm_password:
            messages.error(request, "Passwords do not match.")
        elif len(new_password) < 8:
            messages.error(request, "Password must be at least 8 characters.")
        else:
            user.set_password(new_password)
            user.save()

            user.profile.must_change_password = False
            user.profile.save()

            # 🔑 IMPORTANT: re-login after password change
            login(request, user)

            messages.success(request, "Password changed successfully.")
            return redirect("dashboard")

    return render(request, "accounts/force_password_change.html")
