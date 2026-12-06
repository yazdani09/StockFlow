from django.contrib import admin
from .models import StockMovement


@admin.register(StockMovement)
class StockMovementAdmin(admin.ModelAdmin):
    list_display = [
        "id", "product", "movement_type",
        "quantity", "reason", "created_at"
    ]
    list_filter = ["movement_type", "created_at"]
    search_fields = ["product__product_name", "reason"]
    readonly_fields = ["created_at"]
    ordering = ["-created_at"]
    list_per_page = 10
