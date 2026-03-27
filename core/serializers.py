# core/serializers.py
from rest_framework import serializers
from .models import Supplier, Product, Category
from rest_framework_recursive.fields import RecursiveField

class SupplierSerializer(serializers.ModelSerializer):
    class Meta:
        model = Supplier
        fields = ['name']

class CategorySerializer(serializers.ModelSerializer):
    # This tells the serializer to use itself for any children, creating the nested structure
    children = RecursiveField(many=True)

    class Meta:
        model = Category
        fields = ['id', 'name', 'children']

class ProductSerializer(serializers.ModelSerializer):
    # This tells the serializer to use the SupplierSerializer
    # to represent the supplier, showing its name instead of just its ID.
    supplier = SupplierSerializer(read_only=True)
    category = CategorySerializer(read_only=True)

    class Meta:
        model = Product
        fields = [
            'id',
            'sku',
            'name',
            'description',
            'cost_price',
            'selling_price',
            'promotion',
            'promo_date',
            'cpt_stock_quantity',
            'jhb_stock_quantity',
            'supplier',
            'image_url',
            'brand',
            'color',
            'size',
            'warranty',
            'category',
            'last_updated',
        ]