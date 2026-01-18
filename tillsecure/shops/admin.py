from django.contrib import admin
from .models import (
    Shop,
    ShopMember,
    Product,
    Transaction,
    TransactionItem,
    Verification
)


@admin.register(Shop)
class ShopAdmin(admin.ModelAdmin):
    list_display = ('name', 'owner', 'is_active', 'created_at')


@admin.register(ShopMember)
class ShopMemberAdmin(admin.ModelAdmin):
    list_display = ('user', 'shop', 'joined_at')


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'shop', 'price', 'is_active')


class TransactionItemInline(admin.TabularInline):
    model = TransactionItem
    extra = 0


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ('id', 'shop', 'teller', 'total_amount', 'created_at')
    inlines = [TransactionItemInline]


@admin.register(Verification)
class VerificationAdmin(admin.ModelAdmin):
    list_display = ('transaction', 'security_user', 'status', 'created_at')
    list_filter = ('status',)
