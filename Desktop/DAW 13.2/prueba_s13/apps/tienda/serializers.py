from rest_framework import serializers
from .models import Producto, Categoria, Resena

# Renombrado a CategoriaTiendaSerializer
class CategoriaTiendaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Categoria
        fields = '__all__'

class ResenaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Resena
        fields = ['id', 'producto', 'usuario', 'calificacion', 'comentario', 'fecha_creacion']
        read_only_fields = ['usuario', 'fecha_creacion']

class ProductoSerializer(serializers.ModelSerializer):
    categoria = CategoriaTiendaSerializer(read_only=True)
    categoria_id = serializers.PrimaryKeyRelatedField(queryset=Categoria.objects.all(), source='categoria', write_only=True)
    precio_con_descuento = serializers.FloatField(read_only=True)
    disponible = serializers.BooleanField(read_only=True)
    rating_promedio = serializers.SerializerMethodField()

    class Meta:
        model = Producto
        fields = ['id', 'sku', 'nombre', 'precio', 'descuento', 'precio_con_descuento', 
                  'stock', 'disponible', 'especificaciones', 'categoria', 'categoria_id', 'rating_promedio']

    def get_rating_promedio(self, obj):
        resenas = obj.resenas.all()
        if not resenas: return 0
        return round(sum(r.calificacion for r in resenas) / len(resenas), 1)