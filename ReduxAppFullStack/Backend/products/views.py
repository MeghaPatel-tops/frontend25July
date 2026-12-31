from rest_framework import viewsets

from .models import Product
from .serializers import ProductSerializer


class ProductViewSet(viewsets.ModelViewSet):
    """
    Provides full CRUD operations for Product:
    - GET    /api/products/       (list all products)
    - POST   /api/products/       (create a product)
    - GET    /api/products/{id}/  (retrieve a single product)
    - PUT    /api/products/{id}/  (replace/update a product)
    - PATCH  /api/products/{id}/  (partially update a product)
    - DELETE /api/products/{id}/  (delete a product)
    """

    queryset = Product.objects.all()
    serializer_class = ProductSerializer
