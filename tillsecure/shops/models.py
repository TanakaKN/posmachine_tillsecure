from django.db import models
from django.contrib.auth.models import User


# =========================
# SHOP & MEMBERS
# =========================

class Shop(models.Model):
    name = models.CharField(max_length=150)
    owner = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='owned_shops'
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class ShopMember(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='shop_memberships'
    )
    shop = models.ForeignKey(
        Shop,
        on_delete=models.CASCADE,
        related_name='members'
    )
    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'shop')

    def __str__(self):
        return f"{self.user.username} @ {self.shop.name}"


# =========================
# PRODUCTS / INVENTORY
# =========================

class Product(models.Model):
    shop = models.ForeignKey(
        Shop,
        on_delete=models.CASCADE,
        related_name='products'
    )
    name = models.CharField(max_length=150)
    price = models.DecimalField(max_digits=10, decimal_places=2)

    # 📦 INVENTORY
    stock_quantity = models.PositiveIntegerField(default=0)

    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({self.shop.name})"


# =========================
# STOCK LOGS (AUDIT TRAIL)
# =========================

class StockLog(models.Model):
    ACTION_ADD = 'ADD'
    ACTION_ADJUST = 'ADJUST'
    ACTION_SALE = 'SALE'
    ACTION_REMOVE = 'REMOVE'
    ACTION_REVERSAL = 'REVERSAL'

    ACTION_CHOICES = [
        (ACTION_ADD, 'Stock Added'),
        (ACTION_ADJUST, 'Manual Adjustment'),
        (ACTION_SALE, 'Sale Deduction'),
        (ACTION_REMOVE, 'Stock Removed'),
        (ACTION_REVERSAL, 'Sale Reversal'),
    ]

    shop = models.ForeignKey(
        Shop,
        on_delete=models.CASCADE,
        related_name='stock_logs'
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='stock_logs'
    )
    performed_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    action = models.CharField(
        max_length=10,
        choices=ACTION_CHOICES
    )

    quantity_before = models.IntegerField()
    quantity_after = models.IntegerField()

    note = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return (
            f"{self.product.name} | "
            f"{self.action} | "
            f"{self.quantity_before} → {self.quantity_after}"
        )


# =========================
# SALES
# =========================

class Transaction(models.Model):
    shop = models.ForeignKey(
        Shop,
        on_delete=models.CASCADE,
        related_name='transactions'
    )
    teller = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='transactions'
    )

    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)

    # 🔁 REVERSAL SUPPORT
    is_reversed = models.BooleanField(default=False)
    reversed_at = models.DateTimeField(null=True, blank=True)
    reversed_by = models.ForeignKey(
        User,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="reversed_transactions"
    )
    reversal_note = models.TextField(blank=True)

    def __str__(self):
        status = "REVERSED" if self.is_reversed else "ACTIVE"
        return f"Txn #{self.id} - {self.shop.name} ({status})"


class TransactionItem(models.Model):
    transaction = models.ForeignKey(
        Transaction,
        on_delete=models.CASCADE,
        related_name='items'
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT
    )
    quantity = models.PositiveIntegerField()
    price_at_sale = models.DecimalField(max_digits=10, decimal_places=2)

    def line_total(self):
        return self.quantity * self.price_at_sale


# =========================
# SECURITY VERIFICATION
# =========================

class Verification(models.Model):
    STATUS_VERIFIED = 'VERIFIED'
    STATUS_FLAGGED = 'FLAGGED'

    STATUS_CHOICES = [
        (STATUS_VERIFIED, 'Verified'),
        (STATUS_FLAGGED, 'Flagged'),
    ]

    transaction = models.OneToOneField(
        Transaction,
        on_delete=models.CASCADE,
        related_name='verification'
    )
    security_user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='verifications'
    )
    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES
    )
    note = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.transaction} - {self.status}"
