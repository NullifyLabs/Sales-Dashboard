# core/urls.py
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ProductViewSet, SupplierViewSet, ProductFacetsView

# Create a router and register our viewset with it.
router = DefaultRouter()
router.register(r'products', ProductViewSet, basename='product')
router.register(r'suppliers', SupplierViewSet, basename='supplier')

# The API URLs are now determined automatically by the router.
urlpatterns = [
    path('products/facets/', ProductFacetsView.as_view(), name='product-facets'),
    path('', include(router.urls)),
]