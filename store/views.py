
from decimal import Decimal

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.db import transaction
from django.db.models import Avg, Q

from .models import Product, Order, OrderItem, Wishlist, Review


# HOME PAGE AND PRODUCT SEARCH
def home(request):
    categories = Product.objects.values_list(
        "category", flat=True
    ).distinct()

    search_query = request.GET.get("search", "").strip()

    products = Product.objects.none()

    if search_query:
        products = Product.objects.filter(
            Q(product_name__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(category__icontains=search_query)
        ).order_by("product_name")

    cart = request.session.get("cart", {})
    cart_count = sum(int(qty) for qty in cart.values())

    return render(request, "store/home.html", {
        "categories": categories,
        "cart_count": cart_count,
        "search_query": search_query,
        "products": products,
    })


# SEPARATE CATEGORY PRODUCTS PAGE
def category_products(request, category_name):
    products = Product.objects.filter(
        category__iexact=category_name
    ).order_by("product_name")

    cart = request.session.get("cart", {})
    cart_count = sum(int(qty) for qty in cart.values())

    return render(request, "store/category.html", {
        "products": products,
        "selected_category": category_name,
        "cart_count": cart_count,
    })


# ADD PRODUCT TO CART
@require_POST
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    if product.quantity <= 0:
        messages.error(request, "This product is out of stock.")
        return redirect("home")

    cart = request.session.get("cart", {})
    current_quantity = int(cart.get(str(product_id), 0))

    if current_quantity >= product.quantity:
        messages.warning(request, "Available stock limit reached.")
    else:
        cart[str(product_id)] = current_quantity + 1
        request.session["cart"] = cart
        request.session.modified = True
        messages.success(request, "Product added to cart.")

    return redirect(request.META.get("HTTP_REFERER", "home"))


# VIEW CART
def view_cart(request):
    cart = request.session.get("cart", {})
    cart_items = []
    total = Decimal("0.00")

    for product_id, quantity in cart.items():
        product = Product.objects.filter(id=product_id).first()

        if product:
            quantity = int(quantity)
            subtotal = product.price * quantity

            cart_items.append({
                "product": product,
                "quantity": quantity,
                "subtotal": subtotal,
            })

            total += subtotal

    return render(request, "store/cart.html", {
        "cart_items": cart_items,
        "total": total,
    })


# UPDATE CART
@require_POST
def update_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    try:
        quantity = int(request.POST.get("quantity", 1))
    except (TypeError, ValueError):
        quantity = 1

    cart = request.session.get("cart", {})

    if quantity <= 0:
        cart.pop(str(product_id), None)

    elif quantity > product.quantity:
        messages.error(
            request,
            f"Only {product.quantity} item(s) are available."
        )
    else:
        cart[str(product_id)] = quantity

    request.session["cart"] = cart
    request.session.modified = True

    return redirect("view_cart")


# REMOVE FROM CART
@require_POST
def remove_from_cart(request, product_id):
    cart = request.session.get("cart", {})

    cart.pop(str(product_id), None)

    request.session["cart"] = cart
    request.session.modified = True

    messages.success(request, "Product removed from cart.")

    return redirect("view_cart")


# CHECKOUT
@login_required
def checkout(request):
    cart = request.session.get("cart", {})

    if not cart:
        messages.warning(request, "Your cart is empty.")
        return redirect("view_cart")

    if request.method == "POST":
        customer_name = request.POST.get("name", "").strip()
        phone = request.POST.get("phone", "").strip()
        address = request.POST.get("address", "").strip()
        payment = request.POST.get("payment", "COD")

        if not all([customer_name, phone, address]):
            messages.error(request, "Please complete all fields.")
            return redirect("checkout")

        if payment not in ("COD", "UPI"):
            messages.error(request, "Invalid payment method.")
            return redirect("checkout")

        try:
            with transaction.atomic():
                locked_products = {}
                total = Decimal("0.00")

                for product_id, quantity in cart.items():
                    product = Product.objects.select_for_update().get(
                        id=product_id
                    )

                    quantity = int(quantity)

                    if quantity < 1 or product.quantity < quantity:
                        raise ValueError(
                            f"Not enough stock for {product.product_name}."
                        )

                    locked_products[product_id] = (
                        product,
                        quantity
                    )

                    total += product.price * quantity

                order = Order.objects.create(
                    customer=request.user,
                    customer_name=customer_name,
                    phone=phone,
                    address=address,
                    payment_method=payment,
                    total_amount=total,
                )

                for product, quantity in locked_products.values():
                    OrderItem.objects.create(
                        order=order,
                        product=product,
                        product_name=product.product_name,
                        quantity=quantity,
                        price=product.price,
                    )

                    product.quantity -= quantity
                    product.save(update_fields=["quantity"])

            request.session["cart"] = {}
            request.session.modified = True

            return render(
                request,
                "store/order_success.html",
                {"order": order}
            )

        except Product.DoesNotExist:
            messages.error(
                request,
                "A product in your cart is no longer available."
            )

        except ValueError as error:
            messages.error(request, str(error))

        return redirect("view_cart")

    return render(request, "store/checkout.html")


# PRODUCT DETAILS AND REVIEWS
def product_detail(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    reviews = product.reviews.select_related("customer").all()

    average_rating = reviews.aggregate(
        avg=Avg("rating")
    )["avg"]

    existing_review = None
    can_review = False

    if request.user.is_authenticated:
        existing_review = reviews.filter(
            customer=request.user
        ).first()

        can_review = OrderItem.objects.filter(
            order__customer=request.user,
            product=product
        ).exists()

    return render(
        request,
        "store/product_details.html",
        {
            "product": product,
            "reviews": reviews,
            "average_rating": average_rating,
            "review_count": reviews.count(),
            "existing_review": existing_review,
            "can_review": can_review,
        }
    )


# SUBMIT PRODUCT REVIEW
@login_required
@require_POST
def submit_review(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    purchased = OrderItem.objects.filter(
        order__customer=request.user,
        product=product
    ).exists()

    if not purchased:
        messages.error(
            request,
            "You can review a product after purchasing it."
        )
        return redirect("product_detail", product_id=product.id)

    try:
        rating = int(request.POST.get("rating", 0))
    except (TypeError, ValueError):
        rating = 0

    comment = request.POST.get("comment", "").strip()

    if rating not in range(1, 6) or not comment:
        messages.error(
            request,
            "Please choose a rating and enter a comment."
        )
    else:
        Review.objects.update_or_create(
            customer=request.user,
            product=product,
            defaults={
                "rating": rating,
                "comment": comment,
            }
        )

        messages.success(request, "Your review has been saved.")

    return redirect("product_detail", product_id=product.id)


# DELETE REVIEW
@login_required
@require_POST
def delete_review(request, review_id):
    review = get_object_or_404(
        Review,
        id=review_id,
        customer=request.user
    )

    product_id = review.product_id
    review.delete()

    messages.success(request, "Your review has been deleted.")

    return redirect("product_detail", product_id=product_id)


# CUSTOMER REGISTRATION
def register(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)

            messages.success(
                request,
                "Your account has been created successfully."
            )

            return redirect("home")
    else:
        form = UserCreationForm()

    return render(
        request,
        "store/register.html",
        {"form": form}
    )


# CUSTOMER LOGIN
def user_login(request):
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            login(request, user)
            return redirect("home")

        messages.error(
            request,
            "Incorrect username or password."
        )

    return render(request, "store/login.html")


# CUSTOMER LOGOUT
@login_required
def user_logout(request):
    logout(request)

    messages.success(request, "You have logged out.")

    return redirect("home")


# ORDER HISTORY
@login_required
def order_history(request):
    orders = Order.objects.filter(
        customer=request.user
    ).prefetch_related("items").order_by("-order_date")

    return render(
        request,
        "store/order_history.html",
        {"orders": orders}
    )


# CUSTOMER PROFILE
@login_required
def profile(request):
    if request.method == "POST":
        user = request.user

        user.first_name = request.POST.get(
            "first_name", ""
        ).strip()

        user.last_name = request.POST.get(
            "last_name", ""
        ).strip()

        user.email = request.POST.get(
            "email", ""
        ).strip()

        user.save()

        messages.success(
            request,
            "Profile updated successfully."
        )

        return redirect("profile")

    return render(request, "store/profile.html")


# ADD TO WISHLIST
@login_required
@require_POST
def add_to_wishlist(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    Wishlist.objects.get_or_create(
        customer=request.user,
        product=product
    )

    messages.success(
        request,
        "Product added to your wishlist."
    )

    return redirect(request.META.get("HTTP_REFERER", "home"))


# VIEW WISHLIST
@login_required
def wishlist(request):
    wishlist_items = Wishlist.objects.filter(
        customer=request.user
    ).select_related("product").order_by("-added_date")

    return render(
        request,
        "store/wishlist.html",
        {"wishlist_items": wishlist_items}
    )


# REMOVE FROM WISHLIST
@login_required
@require_POST
def remove_from_wishlist(request, product_id):
    Wishlist.objects.filter(
        customer=request.user,
        product_id=product_id
    ).delete()

    messages.success(
        request,
        "Product removed from wishlist."
    )

    return redirect("wishlist")
