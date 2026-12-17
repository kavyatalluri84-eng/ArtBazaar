from rest_framework import serializers
from .models import User, Craft, Cart, CartItem, Order, OrderItem

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "username", "email", "user_type"]

class CraftSerializer(serializers.ModelSerializer):
    class Meta:
        model = Craft
        fields = ["id", "title", "artist", "material", "dimensions", "category", "price",
                  "imageUrl", "rating", "total_reviews", "availability", "is_limited", "description", "artisan"]
        read_only_fields = ["artisan", "rating", "total_reviews"]

class CartItemSerializer(serializers.ModelSerializer):
    craft_title = serializers.CharField(source="craft.title", read_only=True)
    craft_material = serializers.CharField(source="craft.material", read_only=True)
    craft_price = serializers.DecimalField(source="craft.price", max_digits=10, decimal_places=2, read_only=True)
    craft_image = serializers.CharField(source="craft.imageUrl", read_only=True)
    craft = serializers.PrimaryKeyRelatedField(queryset=Craft.objects.all())
    class Meta:
        model = CartItem
        fields = ["id", "craft", "craft_title", "craft_material", "craft_price", "craft_image", "quantity"]

class OrderItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields = ["id", "craft", "craft_title", "artist", "material", "image_url", "price", "quantity", "status"]

class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    item_count = serializers.SerializerMethodField()
    can_cancel = serializers.SerializerMethodField()
    class Meta:
        model = Order
        fields = ["id", "payment_method", "gift_wrap", "address", "total_price", "status",
                  "is_paid", "created_at", "items", "item_count", "can_cancel"]
    def get_item_count(self, obj): return sum(i.quantity for i in obj.items.all())
    def get_can_cancel(self, obj): return obj.status == "placed"

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6)
    class Meta:
        model = User
        fields = ["username", "email", "password", "user_type"]
    def create(self, validated_data):
        return User.objects.create_user(**validated_data)
