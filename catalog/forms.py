from django import forms
from .models import Product


class ProductForm(forms.ModelForm):

    discount = forms.IntegerField(min_value=0, max_value=100)

    class Meta:
        model = Product
        fields = ["product_name", "price", "quantity"]

    def clean_product_name(self):
        name = self.cleaned_data["product_name"]

        if name.lower() == "test":
            raise forms.ValidationError(
                "Please enter a valid product name"
            )
        return name

    def clean(self):
        cleaned_data = super().clean()

        price = cleaned_data.get("price")
        quantity = cleaned_data.get("quantity")
        discount = cleaned_data.get("discount")

        if price is not None and quantity is not None and discount is not None:

            if quantity > 100 and price < 100:
                self.add_error(
                    None,
                    "For quantity above 100, price must be at least 100."
                )

            if discount > 50 and quantity < 10:
                self.add_error(
                    None,
                    "For discount above 50, quantity must be at least 10."
                )

            if discount > 20 and price < 500:
                self.add_error(
                    None,
                    "A product's discount cannot be greater than 20 if its price is below ₹500."
                )

        return cleaned_data