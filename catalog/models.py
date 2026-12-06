from django.db import models
from django.contrib.auth.models import User
from django.conf import settings

class Product(models.Model):

    product_name = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.IntegerField()
    description = models.TextField(blank=True, max_length=500)
    is_available = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    category = models.ForeignKey(
        "Category",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="products"
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_products"
    )

    class Meta:
        db_table = "inventory_product"

    def __str__(self):
        return self.product_name

# category table or model

class Category(models.Model):
    name = models.CharField(max_length=100) 

    class Meta:
        db_table = "inventory_category"

    def __str__(self):
        return self.name
