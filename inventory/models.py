from django.db import models


class StockMovement(models.Model):
    MOVEMENT_CHOICES = [
        ("IN", "StockIn"),
        ("OUT", "Stock Out"),
    ]

    product = models.ForeignKey(
        "catalog.Product",
        on_delete=models.PROTECT,
        related_name="stock_movements"
    )

    movement_type = models.CharField(
        max_length=3,
        choices=MOVEMENT_CHOICES
    )

    quantity = models.PositiveIntegerField()
    reason = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.product.product_name} - {self.movement_type} - {self.quantity}"
