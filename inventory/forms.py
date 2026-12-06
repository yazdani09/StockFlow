from django import forms
from .models import StockMovement


class StockMovementForm(forms.ModelForm):

    class Meta:
        model = StockMovement
        fields = ["movement_type", "quantity", "reason"]

    def clean_quantity(self):
        quantity = self.cleaned_data["quantity"]

        if quantity <= 0:
            raise forms.ValidationError(
                "Quantity must be greater than zero."
            )

        return quantity











    #  mobile_number = forms.RegexField(
    #     regex=r'^[0-9]{10}$',
    #     error_messages={
    #         'invalid': 'Enter a valid 10-digit mobile number.'
    #     }
    # )
    # pincode = forms.RegexField(
    #     regex=r'^[1-9][0-9]{5}$',
    #     error_messages={

    #         "invalid": "Enter a valid 6-digit pincode."
    #     }
    # )