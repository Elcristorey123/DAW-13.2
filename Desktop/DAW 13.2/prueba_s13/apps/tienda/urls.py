from rest_framework.routers import DefaultRouter
from .views import ProductoViewSet, ResenaViewSet, CategoriaViewSet

router = DefaultRouter()
router.register('productos', ProductoViewSet, basename='producto')
router.register('resenas', ResenaViewSet, basename='resena')
router.register('categorias', CategoriaViewSet, basename='categoria')

urlpatterns = router.urls