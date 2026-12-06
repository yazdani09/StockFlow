from django.contrib import admin
from .models import Product, Category


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ["id", "product_name", "price", "quantity", "is_available"]
    search_fields = ["id", "product_name"]
    list_filter = ["is_available", "price"]
    ordering = ["price"]
    list_editable = ["quantity", "is_available"]
    readonly_fields = ["created_at"]
    date_hierarchy = "created_at"
    list_per_page = 10


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ["id", "name"]
    search_fields = ["name"]
    ordering = ["name"]
