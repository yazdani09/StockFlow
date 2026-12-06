from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from django.core.paginator import Paginator
from django.contrib import messages
from django.db.models import Sum, F, Q
from decimal import Decimal, InvalidOperation

from .models import Product, Category
from .forms import ProductForm
from django.template.response import TemplateResponse
from django.contrib.auth.decorators import login_required, permission_required

from rest_framework.decorators import api_view
from rest_framework.response import Response
from .serializers import ProductSerializer
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.views import APIView
from rest_framework.authentication import SessionAuthentication, TokenAuthentication
from .permissions import CanAddProduct, CanChangeProduct, CanDeleteProduct, IsProductOwner
from django.db.models.deletion import ProtectedError
from rest_framework_simplejwt.authentication import JWTAuthentication
from accounts.authentication import CustomJWTAuthentication




def home(request):
    return HttpResponse("Welcome to StockFlow!")

@login_required
def search_prodcut(request):
    search = request.GET.get("search")
    if not search:
        return HttpResponse("Please enter a product name")

    return HttpResponse(f"you searched for {search}")

@login_required
@permission_required("catalog.add_product", raise_exception=True)
def add_product(request):

    if request.method == "POST":

        form = ProductForm(request.POST)

        if form.is_valid():
            product = form.save()
            product.is_available = True
            product.save()
            messages.success(request, "product added successfully!")
            return redirect("product_list")

    else:
        form = ProductForm()

    return render(request,"catalog/add_product.html",{"form": form})


@login_required
@permission_required("catalog.view_product", raise_exception=True)
def product_list(request):

    products = Product.objects.annotate(
        stock_value=F("price") * F("quantity")
    )

    total_products = Product.objects.count()

    total_quantity = Product.objects.aggregate(
        Sum("quantity")
    )["quantity__sum"]

    low_stock_count = Product.objects.filter(
        quantity__gt=0,
        quantity__lte=5
    ).count()

    total_inventory = Product.objects.aggregate(
        total_value=Sum(F("price") * F("quantity"))
    )["total_value"]

    if total_inventory is None:
        total_inventory = 0

    if total_inventory >= 10000000:
        total_inventory = f"₹{total_inventory / 10000000:.2f} Cr"

    elif total_inventory >= 100000:
        total_inventory = f"₹{total_inventory / 100000:.2f} L"

    else:
        total_inventory = f"₹{total_inventory:,.2f}"

    search = request.GET.get("search")
    sort = request.GET.get("sort")
    min_price_input = request.GET.get("min_price")
    max_price_input = request.GET.get("max_price")

    price_error = None
    min_price = None
    max_price = None

    try:
        min_price = Decimal(min_price_input) if min_price_input else None
        max_price = Decimal(max_price_input) if max_price_input else None

        if min_price is not None and min_price < 0:
            price_error = "Minimum price cannot be negative."

        elif max_price is not None and max_price < 0:
            price_error = "Maximum price cannot be negative."

        elif (
            min_price is not None
            and max_price is not None
            and min_price > max_price
        ):
            price_error = "Minimum price cannot be greater than maximum price."

    except InvalidOperation:
        price_error = "Please enter valid numeric prices."

    if price_error:
        products = products.none()

    else:
        if sort == "low":
            products = products.order_by("price")

        elif sort == "high":
            products = products.order_by("-price")

        if search:
            products = products.filter(
                Q(product_name__icontains=search) |
                Q(description__icontains=search)
            )

        if min_price is not None and max_price is not None:
            products = products.filter(
                price__gte=min_price,
                price__lte=max_price
            )

        elif min_price is not None:
            products = products.filter(price__gte=min_price)

        elif max_price is not None:
            products = products.filter(price__lte=max_price)

        stock = request.GET.get("stock")

        if stock == "low":
            products = products.filter(
                quantity__gt=0,
                quantity__lte=5
            )

        selected_category = request.GET.get("category")

        if selected_category:
            products = products.filter(category_id=selected_category)

    categories = Category.objects.all()


    products = products.order_by("id")

    paginator = Paginator(products, 10)

    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    query_params = request.GET.copy()
    query_params.pop("page", None)

    return TemplateResponse(
        request,
        "catalog/product_list.html",
        {
            "products": page_obj,
            "query_params": query_params,
            "total_products": total_products,
            "total_quantity": total_quantity,
            "total_inventory": total_inventory,
            "low_stock_count": low_stock_count,
            "price_error": price_error,
            "categories": categories,
            "selected_category": request.GET.get("category"),
        }
    )


@login_required
@permission_required("catalog.view_product", raise_exception=True)
def product_detail(request, id):
    product = get_object_or_404(Product, id=id)

    return render(
        request,
        "catalog/product_detail.html",
        {"product": product}
    )

@login_required
@permission_required("catalog.change_product", raise_exception=True)
def edit_product(request, id):
    product = get_object_or_404(Product, id=id)

    if request.method == "POST":
        form = ProductForm(request.POST, instance=product)

        if form.is_valid():
            form.save()
            messages.success(request, "product updated successfully")
            return redirect("product_list")
    else:
        form = ProductForm(instance=product)
    return render(request,"catalog/edit_product.html", {"form": form})    



@login_required
@permission_required("catalog.delete_product", raise_exception=True)
def delete_product(request, id):
    product = get_object_or_404(Product, id=id)

    if request.method == "POST":
        product.delete()
        messages.success(request, "Product deleted successfully")
        return redirect("product_list")

    return render(
        request,
        "catalog/delete_product.html",
        {"product": product}
    )

# api endpoint for retrieving all products and create new product

class ProductListCreateAPIView(APIView):

    authentication_classes = [CustomJWTAuthentication, SessionAuthentication]

    def get(self, request):
        products = Product.objects.all()
        serializer = ProductSerializer(products, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = ProductSerializer(data=request.data)

        if serializer.is_valid():
            serializer.save(created_by=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def get_permissions(self):

        if self.request.method in ["GET", "HEAD", "OPTIONS"]:
            return [AllowAny()]

        return [CanAddProduct()]


class ProductDetailAPIView(APIView):

    authentication_classes = [CustomJWTAuthentication, SessionAuthentication]

    def get(self, request, id):
        product = get_object_or_404(Product, id=id)
        self.check_object_permissions(request, product)
        serializer = ProductSerializer(product)

        return Response(serializer.data)
    
    def put(self, request, id):
        product = get_object_or_404(Product, id=id)
        self.check_object_permissions(request, product)
        serializer = ProductSerializer(product, data=request.data)

        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

    def patch(self, request, id):
        product = get_object_or_404(Product, id=id)
        self.check_object_permissions(request, product)
        serializer = ProductSerializer(
            product,
            data=request.data,
            partial=True
        )

        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

    def delete(self, request, id):
        product = get_object_or_404(Product, id=id)
        self.check_object_permissions(request, product)

        try:
            product.delete()

        except ProtectedError:
            return Response({"error": "This product is linked to supplier records and cannot be deleted"}, status=status.HTTP_409_CONFLICT)
        
        return Response(status=status.HTTP_204_NO_CONTENT)

    def get_permissions(self):

        if self.request.method in ["GET", "HEAD", "OPTIONS"]:
            return [AllowAny()]

        elif self.request.method in ["PUT", "PATCH"]:
            return [(CanChangeProduct & IsProductOwner)()]

        return [(CanDeleteProduct & IsProductOwner)()]
