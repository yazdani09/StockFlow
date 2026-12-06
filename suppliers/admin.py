from django.contrib import admin
from .models import Supplier, SupplierProduct


@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):
    list_display = [
        "id", "company_name", "contact_person",
        "email", "phone", "created_date"
    ]
    readonly_fields = ["created_date"]


@admin.register(SupplierProduct)
class SupplierProductAdmin(admin.ModelAdmin):
    list_display = [
        "id", "product", "supplier",
        "purchase_price", "product_code", "created_at"
    ]
    list_filter = ["supplier"]
    search_fields = ["product__product_name", "supplier__company_name"]
    readonly_fields = ["created_at"]
