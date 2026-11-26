from rest_framework import viewsets, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Producto, Resena, Categoria
from .serializers import ProductoSerializer, ResenaSerializer, CategoriaTiendaSerializer
from .filters import ProductoFilter
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter

class ProductoViewSet(viewsets.ModelViewSet):
    queryset = Producto.objects.select_related('categoria').all()
    serializer_class = ProductoSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    
    # Usamos la clase de filtro que creamos arriba
    filterset_class = ProductoFilter 
    
    search_fields = ['nombre', 'sku']
    ordering_fields = ['precio', 'fecha_creacion']

    @action(detail=True, methods=['get'])
    def resenas(self, request, pk=None):
        producto = self.get_object()
        resenas = producto.resenas.all()
        return Response(ResenaSerializer(resenas, many=True).data)

class ResenaViewSet(viewsets.ModelViewSet):
    queryset = Resena.objects.all()
    serializer_class = ResenaSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def perform_create(self, serializer):
        serializer.save(usuario=self.request.user)

class CategoriaViewSet(viewsets.ModelViewSet):
    queryset = Categoria.objects.all()
    serializer_class = CategoriaTiendaSerializer  # <-- Nombre cambiado para evitar choque
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]