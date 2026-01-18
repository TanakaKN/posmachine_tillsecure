from django.urls import path, include
from . import views

urlpatterns = [
    path('', views.dashboard_home, name='dashboard'),

    path('platform/', views.platform_dashboard, name='platform_dashboard'),
    path('shop-owner/', views.shop_owner_dashboard, name='shop_owner_dashboard'),
    path('teller/', views.teller_dashboard, name='teller_dashboard'),
    path('security/', views.security_dashboard, name='security_dashboard'),

    # Staff management
    path('', include('dashboard.urls_staff')),

    # Inventory (list + future actions)
    path('', include('dashboard.urls_inventory')),

    # Inventory logs (main shop owner only)
    path('', include('dashboard.urls_inventory_logs')),

    path("", include("dashboard.urls_sales")),

]
