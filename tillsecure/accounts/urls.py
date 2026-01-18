from django.urls import path
from . import views

urlpatterns = [
    # Public / Auth
    path('', views.landing_view, name='landing'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # Feature A — Shop registration
    path('register-shop/', views.register_shop_view, name='register_shop'),

    # 🔐 Password enforcement
    path(
        'force-password-change/',
        views.force_password_change_view,
        name='force_password_change'
    ),
]
