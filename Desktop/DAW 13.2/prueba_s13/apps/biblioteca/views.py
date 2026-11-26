"""ViewSets del Caso 1: Biblioteca."""
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter

from .models import Libro, Prestamo, Usuario
from .serializers import (
    LibroSerializer,
    PrestamoSerializer,
    UsuarioPublicoSerializer,
    UsuarioPrivadoSerializer,
)
from .permissions import IsAdminOrReadOnly, IsOwnerOrAdmin, PuedeCrearPrestamo
from .filters import LibroFilter


class LibroViewSet(viewsets.ModelViewSet):
    """
    CRUD de libros.
    - Lectura: público (con throttling).
    - Escritura: solo admin.
    """
    queryset = Libro.objects.select_related('autor', 'categoria').all()
    serializer_class = LibroSerializer
    permission_classes = [IsAdminOrReadOnly]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_class = LibroFilter
    search_fields = ['titulo', 'autor__nombre', 'isbn']
    ordering_fields = ['año', 'titulo', 'stock']
    ordering = ['titulo']
    lookup_field = 'pk'


class PrestamoViewSet(viewsets.ModelViewSet):
    """
    Gestión de préstamos.
    - Crear: bibliotecario/admin.
    - Consultar: propietario o admin.
    - Devolver: bibliotecario/admin.
    """
    serializer_class = PrestamoSerializer

    def get_queryset(self):
        # ESTO EVITA EL ERROR EN SWAGGER (swagger_fake_view)
        if getattr(self, 'swagger_fake_view', False):
            return Prestamo.objects.none()
            
        user = self.request.user
        qs = Prestamo.objects.select_related('libro', 'usuario')
        if user.is_staff:
            return qs
        return qs.filter(usuario=user)

    def get_permissions(self):
        if self.action == 'create':
            return [PuedeCrearPrestamo()]
        if self.action in ('update', 'partial_update', 'destroy', 'devolver'):
            return [permissions.IsAdminUser()]
        return [IsOwnerOrAdmin()]

    @action(detail=True, methods=['post'])
    def devolver(self, request, pk=None):
        prestamo = self.get_object()
        if prestamo.estado == 'devuelto':
            return Response(
                {'error': 'Este préstamo ya fue devuelto.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        prestamo.estado = 'devuelto'
        prestamo.libro.stock += 1
        prestamo.libro.save()
        prestamo.save()
        return Response(self.get_serializer(prestamo).data)

    @action(detail=False, methods=['get'])
    def vencidos(self, request):
        qs = self.get_queryset().filter(
            estado='activo',
            fecha_devolucion__lt=timezone.now().date(),
        )
        return Response(self.get_serializer(qs, many=True).data)


class UsuarioViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Vista de usuarios.
    - Listar: solo admin.
    - Detalle: propio o admin.
    - /perfil/: perfil del usuario autenticado.
    """
    queryset = Usuario.objects.all()

    def get_serializer_class(self):
        if self.request.user.is_authenticated:
            return UsuarioPrivadoSerializer
        return UsuarioPublicoSerializer

    def get_permissions(self):
        if self.action == 'perfil':
            return [permissions.IsAuthenticated()]
        if self.action == 'list':
            return [permissions.IsAdminUser()]
        return [permissions.IsAuthenticated()]

    @action(detail=False, methods=['get'])
    def perfil(self, request):
        return Response(UsuarioPrivadoSerializer(request.user).data)