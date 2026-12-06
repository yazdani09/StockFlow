from rest_framework.permissions import BasePermission

class CanAddProduct(BasePermission):

    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.has_perm("catalog.add_product")


class CanChangeProduct(BasePermission):

    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.has_perm("catalog.change_product")

class CanDeleteProduct(BasePermission):

    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.has_perm("catalog.delete_product")

class IsProductOwner(BasePermission):

    def has_object_permission(self, request, view, obj):
        return (request.user.is_superuser or obj.created_by == request.user)