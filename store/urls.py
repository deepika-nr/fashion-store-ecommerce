
from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),

    # Separate category pages
    path(
        "category/<str:category_name>/",
        views.category_products,
        name="category_products"
    ),

    # Cart
    path("cart/", views.view_cart, name="view_cart"),
    path("cart/add/<int:product_id>/", views.add_to_cart, name="add_to_cart"),
    path("cart/update/<int:product_id>/", views.update_cart, name="update_cart"),
    path("cart/remove/<int:product_id>/", views.remove_from_cart, name="remove_from_cart"),

    # Checkout
    path("checkout/", views.checkout, name="checkout"),

    # Product details
    path("product/<int:product_id>/", views.product_detail, name="product_detail"),

    # Account
    path("register/", views.register, name="register"),
    path("login/", views.user_login, name="login"),
    path("logout/", views.user_logout, name="logout"),
    path("profile/", views.profile, name="profile"),

    # Orders
    path("orders/", views.order_history, name="order_history"),

    # Wishlist
    path("wishlist/", views.wishlist, name="wishlist"),
    path("wishlist/add/<int:product_id>/", views.add_to_wishlist, name="add_to_wishlist"),
    path("wishlist/remove/<int:product_id>/", views.remove_from_wishlist, name="remove_from_wishlist"),

    # Reviews
    path("product/<int:product_id>/review/", views.submit_review, name="submit_review"),
    path("review/delete/<int:review_id>/", views.delete_review, name="delete_review"),
]
