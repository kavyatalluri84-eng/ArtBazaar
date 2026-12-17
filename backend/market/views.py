from decimal import Decimal
from django.db.models import Sum, Count
from django.utils import timezone
from datetime import timedelta
from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.pagination import PageNumberPagination
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import TokenError
from .models import User, Craft, Cart, CartItem, Order, OrderItem
from .serializers import (UserSerializer, CraftSerializer, CartItemSerializer,
                          OrderSerializer, RegisterSerializer)
from .permissions import IsArtisan

def cart_for(user):
    return Cart.objects.get_or_create(user=user)[0]

class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({"message": "Account created!"}, status=201)

class MeView(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request): return Response(UserSerializer(request.user).data)

class LogoutView(APIView):
    permission_classes = [IsAuthenticated]
    def post(self, request):
        try:
            RefreshToken(request.data.get("refresh")).blacklist()
            return Response({"message": "Logged out"}, status=205)
        except (TokenError, AttributeError):
            return Response({"detail": "Invalid refresh token"}, status=400)

class CraftListView(generics.ListCreateAPIView):
    serializer_class = CraftSerializer
    filterset_fields = ["category", "artist", "availability"]
    search_fields = ["title", "artist"]
    ordering_fields = ["price", "rating", "created_at"]
    def get_queryset(self):
        qs = Craft.objects.select_related("artisan").all().order_by("id")
        limited = self.request.query_params.get("is_limited")
        if limited == "true":
            if not self.request.user.is_authenticated:
                return Craft.objects.none()
            qs = qs.filter(is_limited=True)
        elif limited == "false":
            qs = qs.filter(is_limited=False)
        rating = self.request.query_params.get("rating")
        if rating:
            try: qs = qs.filter(rating__gte=float(rating))
            except ValueError: pass
        return qs
    def get_permissions(self):
        if self.request.method == "POST": return [IsArtisan()]
        return [AllowAny()]
    def perform_create(self, serializer):
        serializer.save(artisan=self.request.user, artist=self.request.user.username)

class CraftDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = CraftSerializer
    def get_queryset(self):
        qs = Craft.objects.all()
        if self.request.method in ["PUT", "PATCH", "DELETE"]:
            return qs.filter(artisan=self.request.user)
        return qs
    def get_permissions(self):
        if self.request.method in ["PUT", "PATCH", "DELETE"]: return [IsArtisan()]
        return [AllowAny()]
    def perform_update(self, serializer): serializer.save(artisan=self.request.user)

class CartView(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request):
        cart = cart_for(request.user)
        items = CartItem.objects.filter(cart=cart).select_related("craft")
        data = CartItemSerializer(items, many=True).data
        total_items = sum(x.quantity for x in items)
        total_price = sum((x.craft.price * x.quantity for x in items), Decimal("0"))
        return Response({"id": cart.id, "items": data, "total_items": total_items, "total_price": str(total_price)})

class CartAddView(APIView):
    permission_classes = [IsAuthenticated]
    def post(self, request):
        craft_id = request.data.get("craft")
        try: craft = Craft.objects.get(pk=craft_id, availability="In Stock")
        except (Craft.DoesNotExist, ValueError, TypeError): return Response({"detail":"Craft not available"}, status=404)
        item, created = CartItem.objects.get_or_create(cart=cart_for(request.user), craft=craft)
        if not created: item.quantity += int(request.data.get("quantity", 1))
        else: item.quantity = max(1, int(request.data.get("quantity", 1)))
        item.save()
        return Response(CartItemSerializer(item).data, status=201)

class CartItemView(APIView):
    permission_classes = [IsAuthenticated]
    def patch(self, request, pk):
        try: item = CartItem.objects.get(pk=pk, cart__user=request.user)
        except CartItem.DoesNotExist: return Response({"detail":"Not found"}, status=404)
        try: qty = int(request.data.get("quantity", 1))
        except (ValueError, TypeError): qty = 1
        if qty < 1: return Response({"detail":"Quantity must be at least 1"}, status=400)
        item.quantity = qty; item.save()
        return Response(CartItemSerializer(item).data)
    def delete(self, request, pk):
        deleted, _ = CartItem.objects.filter(pk=pk, cart__user=request.user).delete()
        return Response(status=204 if deleted else 404)

class CheckoutView(APIView):
    permission_classes = [IsAuthenticated]
    def post(self, request):
        cart = cart_for(request.user)
        items = list(cart.items.select_related("craft"))
        if not items: return Response({"detail":"Your cart is empty"}, status=400)
        address = request.data.get("address") or {}
        required = ["full_name", "phone", "address", "city", "state", "pincode"]
        if any(not address.get(k) for k in required):
            return Response({"detail":"Please complete all address fields"}, status=400)
        total = sum((i.craft.price * i.quantity for i in items), Decimal("0"))
        order = Order.objects.create(user=request.user, payment_method=request.data.get("payment_method","COD"),
            gift_wrap=bool(request.data.get("gift_wrap", False)), address=address, total_price=total)
        for i in items:
            OrderItem.objects.create(order=order, craft=i.craft, craft_title=i.craft.title,
                artist=i.craft.artist, material=i.craft.material, image_url=i.craft.imageUrl,
                price=i.craft.price, quantity=i.quantity)
        cart.items.all().delete()
        return Response(OrderSerializer(order).data, status=201)

class MyOrdersView(generics.ListAPIView):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]
    def get_queryset(self): return Order.objects.filter(user=self.request.user).prefetch_related("items").order_by("-created_at")

class OrderDetailView(generics.RetrieveAPIView):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]
    def get_queryset(self): return Order.objects.filter(user=self.request.user).prefetch_related("items")

class CancelOrderView(APIView):
    permission_classes = [IsAuthenticated]
    def post(self, request, pk):
        try: order = Order.objects.get(pk=pk, user=request.user)
        except Order.DoesNotExist: return Response({"detail":"Not found"}, status=404)
        if order.status != "placed": return Response({"detail":"This order can no longer be cancelled"}, status=400)
        order.status = "cancelled"; order.save()
        order.items.update(status="cancelled")
        return Response(OrderSerializer(order).data)

class ArtisanCraftListView(generics.ListAPIView):
    serializer_class = CraftSerializer
    permission_classes = [IsArtisan]
    def get_queryset(self): return Craft.objects.filter(artisan=self.request.user).order_by("-created_at")

class ArtisanOrdersView(APIView):
    permission_classes = [IsArtisan]
    def get(self, request):
        rows = OrderItem.objects.filter(craft__artisan=request.user).select_related("order").order_by("-order__created_at")
        return Response([{"id":r.id,"order_id":r.order_id,"craft_title":r.craft_title,"quantity":r.quantity,
            "amount":str(r.price*r.quantity),"status":r.status,"created_at":r.order.created_at} for r in rows])
    def patch(self, request, pk):
        try: row = OrderItem.objects.get(pk=pk, craft__artisan=request.user)
        except OrderItem.DoesNotExist: return Response({"detail":"Not found"}, status=404)
        progression = {"placed":"shipped", "shipped":"delivered"}
        row.status = progression.get(row.status, row.status); row.save()
        order = row.order
        statuses = list(order.items.values_list("status", flat=True))
        if statuses and all(s == "delivered" for s in statuses):
            order.status = "delivered"; order.is_paid = order.payment_method != "COD" or True
        elif any(s == "shipped" for s in statuses): order.status = "shipped"
        order.save()
        return Response({"id":row.id,"status":row.status})

class DashboardView(APIView):
    permission_classes = [IsArtisan]
    def get(self, request):
        crafts = Craft.objects.filter(artisan=request.user)
        rows = OrderItem.objects.filter(craft__artisan=request.user)
        total_sales = sum((r.price*r.quantity for r in rows if r.status != "cancelled"), Decimal("0"))
        last_week = []
        today = timezone.localdate()
        for n in range(6,-1,-1):
            day = today - timedelta(days=n)
            amount = sum((r.price*r.quantity for r in rows.filter(order__created_at__date=day)), Decimal("0"))
            last_week.append({"day":day.strftime("%a"),"sales":float(amount)})
        top = rows.values("craft_title").annotate(sold=Sum("quantity")).order_by("-sold")[:5]
        return Response({"total_crafts":crafts.count(),"total_orders":rows.values("order_id").distinct().count(),
            "items_sold":rows.aggregate(v=Sum("quantity"))["v"] or 0,"total_sales":str(total_sales),
            "last_seven_days":last_week,"top_crafts":list(top),
            "items_by_status":list(rows.values("status").annotate(count=Count("id")))})
