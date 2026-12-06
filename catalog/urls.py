from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("search/", views.search_prodcut, name="search_product"),
    path("add-product/", views.add_product, name="add_product"),
    path("products/", views.product_list, name="product_list"),
    path("products/<int:id>/", views.product_detail, name="product_detail"),
    path("products/<int:id>/edit/", views.edit_product, name="edit_product"),
    path("products/<int:id>/delete/", views.delete_product, name="delete_product"),
    
    path("api/products/", views.ProductListCreateAPIView.as_view(), name="product_list_create_cbv"),
    path("api/products/<int:id>/", views.ProductDetailAPIView.as_view(), name="product_detail_cbv"),
    
]