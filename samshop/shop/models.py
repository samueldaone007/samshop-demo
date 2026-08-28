import uuid
from django.conf import settings
from django.db import models
from django.urls import reverse


class Category(models.Model):
    name = models.CharField(max_length=60)
    slug = models.SlugField(unique=True)

    class Meta:
        verbose_name_plural = "Categories"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Product(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name="products")
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    sku = models.CharField("SKU", max_length=30, unique=True)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    fabric = models.CharField(max_length=120, help_text="e.g. Waxed canvas, 12oz")
    construction_note = models.CharField(max_length=120, help_text="e.g. Cut in-house, raglan sleeve")
    fit_note = models.CharField(max_length=120, help_text="e.g. Runs true to size", blank=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.sku} — {self.name}"

    def get_absolute_url(self):
        return reverse("shop:product_detail", args=[self.slug])

    @property
    def total_stock(self):
        return sum(v.stock for v in self.variants.all())

    @property
    def is_low_stock(self):
        return 0 < self.total_stock <= 2

    @property
    def is_sold_out(self):
        return self.total_stock == 0


class Variant(models.Model):
    """A size (or size/colour) variant of a product, each with its own stock count."""
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="variants")
    size = models.CharField(max_length=10)
    stock = models.PositiveIntegerField(default=0)

    class Meta:
        unique_together = ("product", "size")
        ordering = ["id"]

    def __str__(self):
        return f"{self.product.name} — {self.size} ({self.stock} left)"


class Cart(models.Model):
    """A cart tied to a logged-in user, or a session for guests."""
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True,
        on_delete=models.CASCADE, related_name="carts"
    )
    session_key = models.CharField(max_length=40, null=True, blank=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def total(self):
        return sum(item.line_total for item in self.items.all())

    @property
    def item_count(self):
        return sum(item.quantity for item in self.items.all())

    def __str__(self):
        owner = self.user.username if self.user else f"guest:{self.session_key}"
        return f"Cart({owner})"


class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name="items")
    variant = models.ForeignKey(Variant, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("cart", "variant")

    @property
    def line_total(self):
        return self.variant.product.price * self.quantity

    def __str__(self):
        return f"{self.quantity} x {self.variant}"


class Order(models.Model):
    """A settled receipt. Minimal checkout stub — no payment gateway wired up."""
    STATUS_CHOICES = [
        ("placed", "Placed"),
        ("fulfilled", "Fulfilled"),
        ("cancelled", "Cancelled"),
    ]
    reference = models.CharField(max_length=12, unique=True, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True,
        on_delete=models.SET_NULL, related_name="orders"
    )
    email = models.EmailField()
    status = models.CharField(max_length=12, choices=STATUS_CHOICES, default="placed")
    total = models.DecimalField(max_digits=9, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.reference:
            self.reference = uuid.uuid4().hex[:8].upper()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Order {self.reference}"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    product_name = models.CharField(max_length=100)
    sku = models.CharField(max_length=30)
    size = models.CharField(max_length=10)
    quantity = models.PositiveIntegerField()
    price = models.DecimalField(max_digits=8, decimal_places=2)

    def __str__(self):
        return f"{self.quantity} x {self.product_name} ({self.size})"
