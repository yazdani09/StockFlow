
import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ("catalog", "0001_initial"),
        ("inventory", "0004_supplier_supplierproduct"),
    ]

    operations = [
        migrations.SeparateDatabaseAndState(
            database_operations=[],
            state_operations=[
                migrations.CreateModel(
                    name="Supplier",
                    fields=[
                        (
                            "id",
                            models.BigAutoField(
                                auto_created=True,
                                primary_key=True,
                                serialize=False,
                                verbose_name="ID",
                            ),
                        ),
                        ("company_name", models.CharField(max_length=100)),
                        ("contact_person", models.CharField(max_length=50)),
                        ("email", models.EmailField(max_length=254)),
                        ("phone", models.CharField(max_length=13)),
                        ("address", models.TextField(blank=True)),
                        ("created_date", models.DateTimeField(auto_now_add=True)),
                    ],
                    options={
                        "db_table": "inventory_supplier",
                    },
                ),
                migrations.CreateModel(
                    name="SupplierProduct",
                    fields=[
                        (
                            "id",
                            models.BigAutoField(
                                auto_created=True,
                                primary_key=True,
                                serialize=False,
                                verbose_name="ID",
                            ),
                        ),
                        (
                            "purchase_price",
                            models.DecimalField(decimal_places=2, max_digits=10),
                        ),
                        ("product_code", models.CharField(blank=True, max_length=20)),
                        ("created_at", models.DateTimeField(auto_now_add=True)),
                        (
                            "product",
                            models.ForeignKey(
                                on_delete=django.db.models.deletion.PROTECT,
                                related_name="supplier_products",
                                to="catalog.product",
                            ),
                        ),
                        (
                            "supplier",
                            models.ForeignKey(
                                on_delete=django.db.models.deletion.PROTECT,
                                related_name="supplier_products",
                                to="suppliers.supplier",
                            ),
                        ),
                    ],
                    options={
                        "db_table": "inventory_supplierproduct",
                        "constraints": [
                            models.UniqueConstraint(
                                fields=("product", "supplier"),
                                name="unique_supplier_product",
                            )
                        ],
                    },
                ),
            ],
        ),
    ]
