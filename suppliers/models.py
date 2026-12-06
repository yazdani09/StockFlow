
from django.db import models


class Supplier(models.Model):
    company_name = models.CharField(max_length=100)
    contact_person = models.CharField(max_length=50)
    email = models.EmailField()
    phone = models.CharField(max_length=13)
    address = models.TextField(blank=True)
    created_date = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "inventory_supplier"

    def __str__(self):
        return self.company_name


class SupplierProduct(models.Model):
    product = models.ForeignKey(
        "catalog.Product",
        on_delete=models.PROTECT,
        related_name="supplier_products"
    )

    supplier = models.ForeignKey(
        "Supplier",
        on_delete=models.PROTECT,
        related_name="supplier_products"
    )

    purchase_price = models.DecimalField(max_digits=10, decimal_places=2)
    product_code = models.CharField(max_length=20, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "inventory_supplierproduct"
        constraints = [
            models.UniqueConstraint(
                fields=["product", "supplier"],
                name="unique_supplier_product"
            )
        ]
