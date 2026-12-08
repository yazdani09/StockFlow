from django.urls import path
from . import views

urlpatterns = [
    path("products/<int:product_id>/deduct-stock/", views.deduct_stock, name="deduct_stock"),
    path("products/<int:product_id>/adjust-stock/", views.adjust_stock, name="adjust_stock"),
    path("products/<int:product_id>/stock-history/", views.stock_history, name="stock_history"),

    path("api/products/<int:product_id>/deduct-stock/", views.DeductStockAPIView.as_view(), name="api_deduct_stock"),
]