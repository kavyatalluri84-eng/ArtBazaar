from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from . import views
urlpatterns = [
 path("users/register/", views.RegisterView.as_view()),
 path("users/login/", TokenObtainPairView.as_view()),
 path("users/token/refresh/", TokenRefreshView.as_view()),
 path("users/me/", views.MeView.as_view()),
 path("users/logout/", views.LogoutView.as_view()),
 path("crafts/", views.CraftListView.as_view()),
 path("crafts/<int:pk>/", views.CraftDetailView.as_view()),
 path("cart/", views.CartView.as_view()),
 path("cart/add/", views.CartAddView.as_view()),
 path("cart/items/<int:pk>/", views.CartItemView.as_view()),
 path("checkout/", views.CheckoutView.as_view()),
 path("orders/", views.MyOrdersView.as_view()),
 path("orders/<int:pk>/", views.OrderDetailView.as_view()),
 path("orders/<int:pk>/cancel/", views.CancelOrderView.as_view()),
 path("artisan/crafts/", views.ArtisanCraftListView.as_view()),
 path("artisan/orders/", views.ArtisanOrdersView.as_view()),
 path("artisan/orders/<int:pk>/", views.ArtisanOrdersView.as_view()),
 path("artisan/dashboard/", views.DashboardView.as_view()),
]
