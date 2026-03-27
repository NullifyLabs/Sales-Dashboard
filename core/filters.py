# core/filters.py
from django_filters import rest_framework as filters
from .models import Product, Category

class NumberInFilter(filters.BaseInFilter, filters.NumberFilter):
    pass

class CharInFilter(filters.BaseInFilter, filters.CharFilter):
    """
    A custom filter that allows filtering by multiple comma-separated character values.
    Example: ?brand__in=HP,Dell
    """
    pass

class ProductFilter(filters.FilterSet):
    # Allow filtering by supplier name (case-insensitive)
    supplier_name = filters.CharFilter(field_name='supplier__name', lookup_expr='icontains')
    min_price = filters.NumberFilter(field_name="cost_price", lookup_expr='gte')
    max_price = filters.NumberFilter(field_name="cost_price", lookup_expr='lte')
    brand__in = CharInFilter(field_name='brand', lookup_expr='in')
    category = NumberInFilter(method='filter_by_category_tree')
    on_promotion = filters.BooleanFilter(field_name='promotion', lookup_expr='isnull', exclude=True)

    class Meta:
        model = Product
        fields = ['supplier_name', 'min_price', 'max_price', 'brand__in', 'on_promotion', 'category']
    
    def filter_by_category_tree(self, queryset, name, value):
        # The 'value' will now be a list of category IDs
        if not value:
            return queryset
        
        # Get all categories that are descendants of the selected IDs (including themselves)
        descendant_categories = Category.objects.get_queryset_descendants(
            queryset=Category.objects.filter(pk__in=value), 
            include_self=True
        )
        
        # Filter products that belong to any of these descendant categories
        return queryset.filter(category__in=descendant_categories)