from django.shortcuts import render
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.filters import SearchFilter, OrderingFilter
from django_filters.rest_framework import DjangoFilterBackend
from .models import Product, Supplier, Category
from .serializers import ProductSerializer, SupplierSerializer, CategorySerializer
from .filters import ProductFilter
from rest_framework.views import APIView
from rest_framework.response import Response

class SupplierViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Supplier.objects.all().order_by('name')
    serializer_class = SupplierSerializer
    permission_classes = [IsAuthenticated]

class ProductViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Product.objects.all().order_by('name')
    serializer_class = ProductSerializer
    permission_classes = [IsAuthenticated]

    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_class = ProductFilter
    search_fields = ['description', 'sku']
    ordering_fields = ['description', 'brand', 'cost_price', 'cpt_stock_quantity', 'jhb_stock_quantity', 'category']

class ProductFacetsView(APIView):
    """
    Provides available filter options (facets) based on the current queryset.
    """
    permission_classes = [IsAuthenticated]

    def get(self, request, *args, **kwargs):
        base_queryset = Product.objects.all()

        # --- Calculate available Suppliers ---
        # Create a copy of the query params, but remove the supplier filter
        supplier_params = request.GET.copy()
        supplier_params.pop('supplier_name', None)
        supplier_filtered_qs = ProductFilter(supplier_params, queryset=base_queryset).qs
        suppliers_qs = supplier_filtered_qs.order_by('supplier__name').values('supplier_id', 'supplier__name').distinct()
        suppliers_data = [
            {'id': s['supplier_id'], 'name': s['supplier__name']} 
            for s in suppliers_qs if s['supplier__name']
        ]

        # --- Calculate available Brands ---
        brand_params = request.GET.copy()
        brand_params.pop('brand__in', None)
        brand_filtered_qs = ProductFilter(brand_params, queryset=base_queryset).qs
        brands = brand_filtered_qs.values_list('brand', flat=True).distinct().order_by('brand')
        brands = [b for b in brands if b]
        
        # --- Calculate available Categories ---
        category_params = request.GET.copy()
        category_params.pop('category__in', None)
        category_filtered_qs = ProductFilter(category_params, queryset=base_queryset).qs
        categories = category_filtered_qs.values_list('category', flat=True).distinct().order_by('category')
        categories = [c for c in categories if c]
        root_categories = Category.objects.filter(level=0)
        category_data = CategorySerializer(root_categories, many=True).data

        return Response({
            'brands': brands,
            'suppliers': suppliers_data,
            'categories': category_data,
        })