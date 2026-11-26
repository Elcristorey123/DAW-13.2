from django_filters import rest_framework as filters
from .models import Producto

class ProductoFilter(filters.FilterSet):
    # Filtro exacto por categoría
    categoria = filters.NumberFilter(field_name='categoria__id')
    # Filtro personalizado para la propiedad 'disponible'
    disponible = filters.BooleanFilter(method='filter_disponible')

    class Meta:
        model = Producto
        fields = ['categoria', 'disponible']

    def filter_disponible(self, queryset, name, value):
        if value:
            return queryset.filter(stock__gt=0)
        return queryset.filter(stock=0)