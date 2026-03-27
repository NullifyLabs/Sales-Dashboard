# core/models.py
from django.db import models
from mptt.models import MPTTModel, TreeForeignKey

class Category(MPTTModel):
    name = models.CharField(max_length=200) 
    parent = TreeForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='children')

    class MPTTMeta:
        order_insertion_by = ['name']
        unique_together = ('parent', 'name')

    def __str__(self):
        return self.name

class Supplier(models.Model):
    """Represents a supplier providing a data feed."""
    name = models.CharField(max_length=255, unique=True)
    # You could add more fields here, like contact info or feed type
    # e.g., feed_type = models.CharField(max_length=50, choices=[('api', 'API'), ('xml', 'XML')])

    def __str__(self):
        return self.name

class Product(models.Model):
    """Represents a single product from a supplier."""
    # The link back to the supplier
    supplier = models.ForeignKey(Supplier, on_delete=models.CASCADE, related_name='products')

    # Core product fields
    sku = models.CharField(max_length=100, unique=True, help_text="Stock Keeping Unit")
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    cost_price = models.DecimalField(max_digits=10, decimal_places=2, null=True)
    selling_price = models.DecimalField(max_digits=10, decimal_places=2, null=True)
    promotion = models.DecimalField(max_digits=10, decimal_places=2, null=True)
    promo_date = models.DateField(blank=True, null=True)
    cpt_stock_quantity = models.IntegerField(default=0)
    jhb_stock_quantity = models.IntegerField(default=0)
    image_url = models.URLField(max_length=500, blank=True, null=True)
    brand = models.CharField(max_length=100, blank=True, null=True)
    color = models.CharField(max_length=50, blank=True, null=True)
    size = models.CharField(max_length=50, blank=True, null=True)
    warranty = models.CharField(max_length=100, blank=True, null=True)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True, related_name='products')
    last_updated = models.DateTimeField(auto_now=True)

    class Meta:
        # Ensures no two products from the same supplier can have the same name
        unique_together = ('supplier', 'sku')

    def __str__(self):
        return f"{self.name} ({self.sku})"