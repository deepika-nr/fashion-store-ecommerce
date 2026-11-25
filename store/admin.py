from django.contrib import admin
from .models import Product, Order, OrderItem, Wishlist, Review


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'product_name',
        'category',
        'price',
        'quantity'
    )
    search_fields = ('product_name', 'category')
    list_filter = ('category',)


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'customer_name',
        'phone',
        'payment_method',
        'total_amount',
        'order_date'
    )
    search_fields = ('customer_name', 'phone')
    list_filter = ('payment_method', 'order_date')
    inlines = [OrderItemInline]


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = (
        'product_name',
        'order',
        'quantity',
        'price'
    )
    search_fields = ('product_name',)


@admin.register(Wishlist)
class WishlistAdmin(admin.ModelAdmin):
    list_display = (
        'customer',
        'product',
        'added_date'
    )
    search_fields = ('customer__username', 'product__product_name')


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = (
        'customer',
        'product',
        'rating',
        'created_date'
    )
    search_fields = (
        'customer__username',
        'product__product_name',
        'comment'
    )
    list_filter = ('rating', 'created_date')
    readonly_fields = ('created_date',)