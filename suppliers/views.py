from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models import Count

from .models import Supplier
from .forms import SupplierForm
from django.contrib.auth.decorators import login_required, permission_required


@login_required
@permission_required("suppliers.view_supplier", raise_exception=True)
def supplier_list(request):
    suppliers = Supplier.objects.annotate(
        total_products = Count("supplier_products")
    )
    return render(request, "suppliers/supplier_list.html",{"suppliers": suppliers})


@login_required
@permission_required("suppliers.view_supplier", raise_exception=True)
def supplier_detail(request, supplier_id):
    supplier = get_object_or_404(Supplier, id=supplier_id)
    
    supplier_products = supplier.supplier_products.all()
    return render(request, "suppliers/supplier_detail.html", {"supplier": supplier, "supplier_products": supplier_products})

@login_required
@permission_required("suppliers.add_supplier", raise_exception=True)
def create_supplier(request):

    if request.method == "POST":
        form = SupplierForm(request.POST) 

        if form.is_valid():
            form.save()
            messages.success(request, "Supplier added successfully")
            return redirect("supplier_list")
    else:
        form = SupplierForm()

    return render(request, "suppliers/add_supplier.html", {"form":form})

