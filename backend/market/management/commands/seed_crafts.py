from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from market.models import Craft, Cart, Order, OrderItem
from decimal import Decimal
from datetime import timedelta
from django.utils import timezone

class Command(BaseCommand):
    help = "Create demo users and 54 sample crafts"
    def add_arguments(self, parser): parser.add_argument("--with-orders", action="store_true")
    def handle(self, *args, **opts):
        User = get_user_model()
        artisan, _ = User.objects.get_or_create(username="Priya", defaults={"user_type":"artisan","email":"priya@example.com"})
        artisan.user_type = "artisan"; artisan.set_password("secret123"); artisan.save()
        buyer, _ = User.objects.get_or_create(username="Arjun", defaults={"user_type":"collector","email":"arjun@example.com"})
        buyer.user_type = "collector"; buyer.set_password("secret123"); buyer.save()
        Cart.objects.get_or_create(user=buyer); Cart.objects.get_or_create(user=artisan)
        if not Craft.objects.exists():
            categories = [("Pottery",15),("Paintings",14),("Textiles",13),("Jewellery",12)]
            names = ["Handmade Vase","Blue Pottery Bowl","Traditional Wall Art","Cotton Table Runner","Silver Bead Necklace",
                     "Terracotta Diya Set","Handwoven Basket","Decorative Clay Lamp","Floral Canvas","Wooden Keepsake Box"]
            idx = 0
            limited_ids = {9,11,18,20,42,50}
            for cat,count in categories:
                for j in range(count):
                    idx += 1
                    Craft.objects.create(title=f"{names[(idx-1)%len(names)]} {idx}", artist="Priya",
                        material=["Terracotta","Cotton","Natural clay","Wood","Silver"][idx%5],
                        dimensions=f"{20+(idx%20)} x {12+(idx%10)} cm", category=cat,
                        price=Decimal(299+idx*75), imageUrl=f"https://picsum.photos/seed/artbazaar{idx}/600/450",
                        rating=round(3.8+(idx%13)/10,1), total_reviews=10+idx,
                        availability="In Stock", is_limited=idx in limited_ids,
                        description=f"A carefully handmade {cat.lower()} craft created by artisan Priya.", artisan=artisan)
        if opts["with_orders"] and not Order.objects.exists():
            crafts = list(Craft.objects.all()[:6])
            for n, craft in enumerate(crafts):
                order = Order.objects.create(user=buyer, payment_method="COD", gift_wrap=n%2==0,
                    address={"full_name":"Arjun","phone":"9876543210","address":"12 Park Street",
                             "city":"Hyderabad","state":"Telangana","pincode":"500001"},
                    total_price=craft.price, status="delivered" if n%2 else "shipped",
                    created_at=timezone.now()-timedelta(days=n))
                OrderItem.objects.create(order=order, craft=craft, craft_title=craft.title,
                    artist=craft.artist, material=craft.material, image_url=craft.imageUrl,
                    price=craft.price, quantity=1, status=order.status)
        self.stdout.write(self.style.SUCCESS("Demo data ready. Priya / Arjun password: secret123"))
