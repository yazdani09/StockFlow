import time
from django.test import TestCase
from catalog.models import Product
from inventory.services import deduct_stock_safely

from rest_framework.test import APITestCase
from django.contrib.auth.models import Permission
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework_simplejwt.tokens import RefreshToken
from accounts.serializers import CustomTokenObtainPairSerializer
from accounts.models import UserSession
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken

from unittest.mock import patch


class InventoryServiceTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.product = Product.objects.create(
            product_name="Test Mobile",
            price=15000,
            quantity=10,
            description="Mobile for testing",
            is_available=True
        )

    def test_product_created(self):
        self.assertEqual(self.product.quantity, 10)
        self.assertEqual(self.product.product_name, "Test Mobile")


    def test_stock_deduction(self):
        result = deduct_stock_safely(self.product.id, 3)

        self.assertEqual(result["remaining_stock"], 7)
        self.product.refresh_from_db()
        self.assertEqual(self.product.quantity, 7)

    def test_insufficient_stock(self):
        with self.assertRaises(ValueError):
            deduct_stock_safely(
                self.product.id,
                15
            )
        self.product.refresh_from_db()
        self.assertEqual(self.product.quantity, 10)

    def test_invalid_quantity(self):
        for quantity in [0, -5]:   
            with self.subTest(quantity=quantity):
                with self.assertRaises(ValueError):
                    deduct_stock_safely(
                        self.product.id,
                        quantity
                    )
        self.product.refresh_from_db()
        self.assertEqual(self.product.quantity, 10) 

    def test_product_not_found(self):
        with self.assertRaisesMessage(ValueError, "Product not found"):
            deduct_stock_safely(
                product_id=9999,
                requested_quantity=2
            )

class DeductStockAPITests(APITestCase):

    def setUp(self):

        User = get_user_model()

        self.user = User.objects.create_user(
            username="testmanager",
            password="testpass123"
        )

        permission = Permission.objects.get(
            codename="add_stockmovement",
            content_type__app_label="inventory"
        )
        self.user.user_permissions.add(permission)

        self.product = Product.objects.create(
            product_name="API Test Mobile",
            price=15000,
            quantity=10,
            description="Product for API testing",
            is_available=True
        )

        self.client.force_authenticate(user=self.user)

    def test_successful_stock_deduction(self):
        url = reverse(
            "api_deduct_stock",
            args=[self.product.id]
            )
        response = self.client.post(
            url,
            {"quantity": 3},
            format="json"
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["remaining_stock"], 7)

        self.product.refresh_from_db()
        self.assertEqual(self.product.quantity, 7)

    def test_insufficient_stock(self):
        url = reverse(
            "api_deduct_stock",
            args=[self.product.id]
        )

        response = self.client.post(
            url,
            {"quantity": 15},
            format="json"
        )

        self.assertEqual(response.status_code, 400)

        self.product.refresh_from_db()
        self.assertEqual(self.product.quantity, 10)


    def test_invalid_quantity(self):
        url = reverse(
            "api_deduct_stock",
            args=[self.product.id]
        )

        response = self.client.post(
            url,
            {"quantity": -5},
            format="json"
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(
            response.data["detail"],
            "Quantity must be greater than zero."
        )

        self.product.refresh_from_db()
        self.assertEqual(self.product.quantity, 10)


    def test_product_not_found(self):
        url = reverse(
            "api_deduct_stock",
            args=[99999]
        )

        response = self.client.post(
            url,
            {"quantity": 3},
            format="json"
        )

        self.assertEqual(response.status_code, 404)
        self.assertEqual(
            response.data["detail"],
            "Product not found"
        )


    def test_unauthenticated_user(self):
        self.client.force_authenticate(user=None)

        url = reverse(
            "api_deduct_stock",
            args=[self.product.id]
        )

        response = self.client.post(
            url,
            {"quantity": 3},
            format="json"
        )

        self.assertEqual(response.status_code, 401)

        self.product.refresh_from_db()
        self.assertEqual(self.product.quantity, 10)


    def test_user_without_permission(self):
        self.user.user_permissions.clear()

        url = reverse(
            "api_deduct_stock",
            args=[self.product.id]
        )

        response = self.client.post(
            url,
            {"quantity": 3},
            format="json"
        )

        self.assertEqual(response.status_code, 403)

        self.product.refresh_from_db()
        self.assertEqual(self.product.quantity, 10)


    def test_non_integer_quantity(self):
        url = reverse(
            "api_deduct_stock",
            args=[self.product.id]
        )

        response = self.client.post(
            url,
            {"quantity": "abc"},
            format="json"
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(
            response.data["detail"],
            "Quantity must be a valid integer."
        )

        self.product.refresh_from_db()
        self.assertEqual(self.product.quantity, 10)


    def test_missing_quantity(self):
        url = reverse(
            "api_deduct_stock",
            args=[self.product.id]
        )

        response = self.client.post(
            url,
            {},
            format="json"
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(
            response.data["detail"],
            "Quantity must be a valid integer."
        )

        self.product.refresh_from_db()
        self.assertEqual(self.product.quantity, 10)


    @patch("inventory.views.deduct_stock_safely")
    def test_api_calls_deduction_service_correctly(self, mock_service):

        mock_service.return_value = {
            "message": "Product deducted successfully",
            "remaining_stock": 7
        }

        url = reverse(
            "api_deduct_stock",
            args=[self.product.id]
        )

        response = self.client.post(
            url,
            {"quantity": 3},
            format="json"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["remaining_stock"], 7)

        mock_service.assert_called_once_with(self.product.id, 3)

        self.product.refresh_from_db()
        self.assertEqual(self.product.quantity, 10)


    @patch("inventory.views.deduct_stock_safely")
    def test_service_not_called_without_permission(self, mock_service):
        self.user.user_permissions.clear()

        url = reverse(
            "api_deduct_stock",
            args=[self.product.id]
        )

        response = self.client.post(
            url,
            {"quantity": 3},
            format="json"
        )

        self.assertEqual(response.status_code, 403)

        mock_service.assert_not_called()

        self.product.refresh_from_db()
        self.assertEqual(self.product.quantity, 10)

    @patch("inventory.views.deduct_stock_safely")
    def test_service_product_not_found(self, mock_service):
        mock_service.side_effect = ValueError("Product not found")

        url = reverse(
            "api_deduct_stock",
            args=[self.product.id]
        )

        response = self.client.post(
            url,
            {"quantity": 3},
            format="json"
        )

        self.assertEqual(response.status_code, 404)
        self.assertEqual(
            response.data["detail"],
            "Product not found"
        )

        mock_service.assert_called_once_with(self.product.id, 3)

        self.product.refresh_from_db()
        self.assertEqual(self.product.quantity, 10)

    @patch("inventory.views.deduct_stock_safely")
    def test_service_insufficient_stock(self, mock_service):
        mock_service.side_effect = ValueError(
            "insufficient stock available"
        )

        url = reverse(
            "api_deduct_stock",
            args=[self.product.id]
        )

        response = self.client.post(
            url,
            {"quantity": 15},
            format="json"
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(
            response.data["detail"],
            "insufficient stock available"
        )

        mock_service.assert_called_once_with(self.product.id, 15)

        self.product.refresh_from_db()
        self.assertEqual(self.product.quantity, 10)


    def test_real_jwt_authentication(self):
        refresh = CustomTokenObtainPairSerializer.get_token(self.user)
        access_token = str(refresh.access_token)

        self.client.force_authenticate(user=None)

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {access_token}"
        )

        url = reverse(
            "api_deduct_stock",
            args=[self.product.id]
        )

        response = self.client.post(
            url,
            {"quantity": 3},
            format="json"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["remaining_stock"], 7)

        self.product.refresh_from_db()
        self.assertEqual(self.product.quantity, 7)


    def test_invalid_jwt_authentication(self):
        refresh = CustomTokenObtainPairSerializer.get_token(self.user)
        access_token = str(refresh.access_token)

        access_token = access_token + "invalid"

        self.client.force_authenticate(user=None)

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {access_token}"
        )

        url = reverse(
            "api_deduct_stock",
            args=[self.product.id]
        )

        response = self.client.post(
            url,
            {"quantity": 3},
            format="json"
        )

        self.assertEqual(response.status_code, 401)

        self.product.refresh_from_db()
        self.assertEqual(self.product.quantity, 10)


    def test_expired_jwt_authentication(self):
        refresh = CustomTokenObtainPairSerializer.get_token(self.user)

        access_token = refresh.access_token

        # Set access token expiration to 10 seconds ago
        access_token["exp"] = int(time.time()) - 10

        access_token = str(access_token)

        self.client.force_authenticate(user=None)

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {access_token}"
        )

        url = reverse(
            "api_deduct_stock",
            args=[self.product.id]
        )

        response = self.client.post(
            url,
            {"quantity": 3},
            format="json"
        )

        self.assertEqual(response.status_code, 401)

        self.product.refresh_from_db()
        self.assertEqual(self.product.quantity, 10)


    def test_revoked_session_authentication(self):
        refresh = CustomTokenObtainPairSerializer.get_token(self.user)
        access_token = refresh.access_token

        # Revoke the session associated with this token
        session_id = access_token["session_id"]

        UserSession.objects.filter(
            user=self.user,
            session_id=session_id
        ).update(is_active=False)

        access_token = str(access_token)

        self.client.force_authenticate(user=None)

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {access_token}"
        )

        url = reverse(
            "api_deduct_stock",
            args=[self.product.id]
        )

        response = self.client.post(
            url,
            {"quantity": 3},
            format="json"
        )

        self.assertEqual(response.status_code, 401)

        self.product.refresh_from_db()
        self.assertEqual(self.product.quantity, 10)


    def test_successful_refresh_token_rotation(self):
        refresh = CustomTokenObtainPairSerializer.get_token(self.user)

        old_refresh_token = str(refresh)

        url = reverse("token_refresh")

        response = self.client.post(
            url,
            {"refresh": old_refresh_token},
            format="json"
        )

        self.assertEqual(response.status_code, 200)

        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)

        new_refresh_token = response.data["refresh"]

        self.assertNotEqual(old_refresh_token, new_refresh_token)
        with self.assertRaises(TokenError):
            RefreshToken(old_refresh_token)

    def test_blacklisted_refresh_token_rejected(self):
        refresh = CustomTokenObtainPairSerializer.get_token(self.user)
        old_refresh_token = str(refresh)

        url = reverse("token_refresh")

        # First refresh request
        first_response = self.client.post(
            url,
            {"refresh": old_refresh_token},
            format="json"
        )

        self.assertEqual(first_response.status_code, 200)

        # Try using the same old refresh token again
        second_response = self.client.post(
            url,
            {"refresh": old_refresh_token},
            format="json"
        )

        self.assertEqual(second_response.status_code, 401)


    def test_invalid_refresh_token(self):
        url = reverse("token_refresh")

        response = self.client.post(
            url,
            {"refresh": "this-is-not-a-valid-jwt"},
            format="json"
        )

        self.assertEqual(response.status_code, 401)

    def test_expired_refresh_token(self):
        refresh = CustomTokenObtainPairSerializer.get_token(self.user)

        # Set refresh token expiration to 10 seconds ago
        refresh["exp"] = int(time.time()) - 10

        expired_refresh_token = str(refresh)

        url = reverse("token_refresh")

        response = self.client.post(
            url,
            {"refresh": expired_refresh_token},
            format="json"
        )

        self.assertEqual(response.status_code, 401)

        self.assertNotIn("access", response.data)
        self.assertNotIn("refresh", response.data)

    def test_revoked_session_refresh_token(self):
        refresh = CustomTokenObtainPairSerializer.get_token(self.user)
        refresh_token = str(refresh)

        session_id = refresh["session_id"]

        UserSession.objects.filter(
            user=self.user,
            session_id=session_id
        ).update(is_active=False)

        url = reverse("token_refresh")

        response = self.client.post(
            url,
            {"refresh": refresh_token},
            format="json"
        )

        self.assertEqual(response.status_code, 401)

        self.assertNotIn("access", response.data)
        self.assertNotIn("refresh", response.data)