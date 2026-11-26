"""Filtros para libros."""
from django_filters import rest_framework as filters
from .models import Libro


class LibroFilter(filters.FilterSet):
    categoria = filters.CharFilter(
        field_name='categoria__nombre', lookup_expr='iexact'
    )
    año__gte = filters.NumberFilter(field_name='año', lookup_expr='gte')
    año__lte = filters.NumberFilter(field_name='año', lookup_expr='lte')
    disponible = filters.BooleanFilter(method='filter_disponible')

    class Meta:
        model = Libro
        fields = ['categoria', 'disponible', 'año__gte', 'año__lte']

    def filter_disponible(self, queryset, name, value):
        return queryset.filter(stock__gt=0) if value else queryset.filter(stock=0)