from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Craft, Cart, CartItem, Order, OrderItem
admin.site.register(User, UserAdmin)
admin.site.register([Craft, Cart, CartItem, Order, OrderItem])
