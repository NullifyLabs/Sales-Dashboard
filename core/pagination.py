from rest_framework.pagination import PageNumberPagination

class CustomPagination(PageNumberPagination):
    # This is the URL query parameter the frontend will use, e.g., /api/products/?page_size=50
    page_size_query_param = 'page_size'
    # This sets a maximum page size to prevent performance issues
    max_page_size = 100