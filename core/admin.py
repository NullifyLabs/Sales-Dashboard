from django.contrib import admin
from mptt.admin import MPTTModelAdmin
from .models import Supplier, Product, Category # Add Category

# Register your models here.
admin.site.register(Supplier)
admin.site.register(Product)
admin.site.register(Category, MPTTModelAdmin)