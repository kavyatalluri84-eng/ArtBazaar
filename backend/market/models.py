from django.db import models
from django.contrib.auth.models import AbstractUser
from django.conf import settings

class User(AbstractUser):
    USER_TYPES = (("collector", "Collector"), ("artisan", "Artisan"))
    user_type = models.CharField(max_length=20, choices=USER_TYPES, default="collector")

class Craft(models.Model):
    CATEGORIES = [(x, x) for x in ["Pottery", "Paintings", "Textiles", "Jewellery", "Woodwork"]]
    title = models.CharField(max_length=160)
    artist = models.CharField(max_length=120)
    material = models.CharField(max_length=120)
    dimensions = models.CharField(max_length=100)
    category = models.CharField(max_length=40, choices=CATEGORIES)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    imageUrl = models.URLField(blank=True)
    rating = models.FloatField(default=4.5)
    total_reviews = models.PositiveIntegerField(default=0)
    availability = models.CharField(max_length=20, default="In Stock")
    is_limited = models.BooleanField(default=False)
    description = models.TextField(blank=True)
    artisan = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="crafts")
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self): return self.title

class Cart(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="cart")
    created_at = models.DateTimeField(auto_now_add=True)

class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name="items")
    craft = models.ForeignKey(Craft, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    class Meta:
        unique_together = ("cart", "craft")

class Order(models.Model):
    STATUSES = [(x, x.title()) for x in ["placed", "shipped", "delivered", "cancelled"]]
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="orders")
    payment_method = models.CharField(max_length=20, default="COD")
    gift_wrap = models.BooleanField(default=False)
    address = models.JSONField(default=dict)
    total_price = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    status = models.CharField(max_length=20, choices=STATUSES, default="placed")
    is_paid = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    craft = models.ForeignKey(Craft, on_delete=models.SET_NULL, null=True, blank=True)
    craft_title = models.CharField(max_length=160)
    artist = models.CharField(max_length=120)
    material = models.CharField(max_length=120)
    image_url = models.URLField(blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField(default=1)
    status = models.CharField(max_length=20, default="placed")
