from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse, HttpResponseBadRequest, HttpResponseNotAllowed
from django.contrib import messages
from django.db import transaction, models
from django.db.models import F, Case, When, Value

from catalog.models import Product
from .models import StockMovement
from .forms import StockMovementForm
from django.contrib.auth.decorators import login_required, permission_required


@login_required
@permission_required("inventory.add_stockmovement", raise_exception=True)
def deduct_stock(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])
    
    requested_quantity = request.POST.get("quantity")

    try:
        requested_quantity = int(requested_quantity)

        if requested_quantity <= 0:
            return HttpResponseBadRequest("Quantity must be greater than zero.")
        
        if requested_quantity > product.quantity:
            return HttpResponseBadRequest("Insufficient stock available.")
        
        with transaction.atomic():
            updated = Product.objects.filter(
                id=product_id,
                quantity__gte=requested_quantity
            ).update(
                quantity=F("quantity") - requested_quantity
            )

            if updated == 0:
                return HttpResponseBadRequest("Insufficient stock available")
        return HttpResponse("Stock deducted successfully!")
            
    except (TypeError, ValueError):
        return HttpResponseBadRequest("Please enter a valid quantity.")

@login_required
@permission_required("inventory.add_stockmovement", raise_exception=True)
def adjust_stock(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    if request.method == "POST":
        form = StockMovementForm(request.POST)

        if form.is_valid():
            quantity = form.cleaned_data["quantity"]
            movement_type = form.cleaned_data["movement_type"]

            with transaction.atomic():

                if movement_type == "IN":
                    Product.objects.filter(id=product_id).update(
                        quantity=F("quantity") + quantity,
                        is_available=True
                    )

                else:
                    updated = Product.objects.filter(
                        id=product_id,
                        quantity__gte=quantity
                    ).update(
                        quantity=F("quantity") - quantity,
                        is_available=Case(
                            When(quantity=quantity, then=Value(False)),
                            default=Value(True),
                            output_field=models.BooleanField()
                        )
                    )

                    if updated == 0:
                        form.add_error(
                            "quantity",
                            "Insufficient stock available."
                        )

                        return render(
                            request,
                            "inventory/adjust_stock.html",
                            {"form": form, "product": product}
                        )

                movement = form.save(commit=False)
                movement.product = product
                movement.save()

            return redirect("product_detail", id=product.id)

    else:
        form = StockMovementForm()

    return render(
        request,
        "inventory/adjust_stock.html",
        {"form": form, "product": product}
    )

@login_required
@permission_required("inventory.view_stockmovement", raise_exception=True)
def stock_history(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    movements = product.stock_movements.all().order_by("-created_at")

    return render(
        request, "inventory/stock_history.html",
        {
            "product": product,
            "movements": movements
        }
    )




            