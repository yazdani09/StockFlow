from django import forms
from .models import Supplier


class SupplierForm(forms.ModelForm):

    class Meta:
        model = Supplier
        fields = [
            "company_name",
            "contact_person",
            "email",
            "phone",
            "address"
        ]

    def clean_company_name(self):
        name = self.cleaned_data["company_name"].strip()

        if not name:
            raise forms.ValidationError(
                "Company name cannot be empty."
            )
        return name

    def clean_contact_person(self):
        name = self.cleaned_data["contact_person"].strip()

        if not name:
            raise forms.ValidationError(
                "Contact person cannot be empty."
            )
        return name

    def clean_email(self):
        email = self.cleaned_data["email"].lower()
        return email

    def clean_phone(self):
        phone = self.cleaned_data["phone"].strip()

        if phone.startswith("+"):
            if len(phone[1:]) < 10:
                raise forms.ValidationError(
                    "Phone number must contain at least 10 digits."
                )

            if not phone[1:].isdigit():
                raise forms.ValidationError(
                    "Phone number should contain digits only."
                )

        else:
            if len(phone) < 10:
                raise forms.ValidationError(
                    "Phone number must contain at least 10 digits."
                )

            if not phone.isdigit():
                raise forms.ValidationError(
                    "Phone number should contain digits only."
                )

        if len(phone) > 13:
            raise forms.ValidationError(
                "Phone number cannot exceed 13 characters."
            )

        return phone