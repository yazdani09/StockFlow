
import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("inventory", "0004_supplier_supplierproduct"),
        ("catalog", "0001_initial"),
        ("suppliers", "0001_initial"),
    ]

    operations = [
        migrations.SeparateDatabaseAndState(
            database_operations=[],
            state_operations=[
                # Update StockMovement's Product relationship
                migrations.AlterField(
                    model_name="stockmovement",
                    name="product",
                    field=models.ForeignKey(
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name="stock_movements",
                        to="catalog.product",
                    ),
                ),

                # Remove old SupplierProduct model state
                migrations.DeleteModel(
                    name="SupplierProduct",
                ),

                # Remove old Supplier model state
                migrations.DeleteModel(
                    name="Supplier",
                ),

                # Remove old Product model state
                migrations.DeleteModel(
                    name="Product",
                ),

                # Remove old Category model state
                migrations.DeleteModel(
                    name="Category",
                ),
            ],
        ),
    ]
