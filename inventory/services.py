from catalog.models import Product
from django.db import transaction

def deduct_stock_safely(product_id, requested_quantity):
    if requested_quantity <= 0:
        raise ValueError("Requested quantity must be greater than zero.")
    
    with transaction.atomic():
        try:
            product = Product.objects.select_for_update().get(id=product_id)

        except Product.DoesNotExist:
            raise ValueError("Product not found")

        if product.quantity >= requested_quantity:
            product.quantity -= requested_quantity
            product.save(update_fields=["quantity"])
            return{
                "message": "Product deducted successfully",
                "remaining_stock": product.quantity
            }
        
        raise ValueError("insufficient stock available")

        
