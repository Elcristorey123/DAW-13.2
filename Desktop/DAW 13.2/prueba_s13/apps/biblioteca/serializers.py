"""Serializers del Caso 1: Biblioteca."""
from rest_framework import serializers
from .models import Libro, Autor, Categoria, Prestamo, Usuario


# -------------------- Serializers anidados --------------------
class AutorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Autor
        fields = ['id', 'nombre', 'nacionalidad', 'biografia']


class CategoriaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Categoria
        fields = ['id', 'nombre']


# -------------------- Libro --------------------
class LibroSerializer(serializers.HyperlinkedModelSerializer):
    url = serializers.HyperlinkedIdentityField(view_name='libro-detail')
    autor = AutorSerializer(read_only=True)
    autor_id = serializers.PrimaryKeyRelatedField(
        queryset=Autor.objects.all(), source='autor', write_only=True
    )
    categoria = CategoriaSerializer(read_only=True)
    categoria_id = serializers.PrimaryKeyRelatedField(
        queryset=Categoria.objects.all(), source='categoria', write_only=True
    )
    disponible = serializers.BooleanField(read_only=True)

    class Meta:
        model = Libro
        fields = [
            'id', 'url', 'isbn', 'titulo',
            'autor', 'autor_id',
            'editorial', 'año',
            'categoria', 'categoria_id',
            'stock', 'disponible', 'estante', 'piso',
        ]


# -------------------- Usuario (vista diferenciada) --------------------
class UsuarioPublicoSerializer(serializers.ModelSerializer):
    """Vista pública: solo nombre, tipo, carrera."""
    class Meta:
        model = Usuario
        fields = ['id', 'username', 'tipo', 'carrera']


class UsuarioPrivadoSerializer(serializers.ModelSerializer):
    """Vista autenticada: incluye contacto e historial."""
    prestamos_activos = serializers.SerializerMethodField()

    class Meta:
        model = Usuario
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name',
            'tipo', 'carrera', 'telefono',
            'prestamos_activos',
        ]

    def get_prestamos_activos(self, obj):
        return obj.prestamos.filter(estado='activo').count()


# -------------------- Prestamo --------------------
class PrestamoSerializer(serializers.ModelSerializer):
    dias_restantes = serializers.IntegerField(read_only=True)
    multa = serializers.FloatField(read_only=True)
    libro_titulo = serializers.CharField(source='libro.titulo', read_only=True)
    usuario_nombre = serializers.CharField(source='usuario.username', read_only=True)

    class Meta:
        model = Prestamo
        fields = [
            'id', 'usuario', 'usuario_nombre',
            'libro', 'libro_titulo',
            'fecha_prestamo', 'fecha_devolucion',
            'estado', 'dias_restantes', 'multa',
        ]
        read_only_fields = ['fecha_prestamo', 'estado']

    def validate(self, data):
        usuario = data.get('usuario')
        libro = data.get('libro')

        if usuario and usuario.prestamos.filter(estado='activo').count() >= 5:
            raise serializers.ValidationError(
                "El usuario ya tiene 5 préstamos activos (límite alcanzado)."
            )
        if libro and libro.stock <= 0:
            raise serializers.ValidationError("El libro no tiene stock disponible.")
        return data

    def create(self, validated_data):
        libro = validated_data['libro']
        libro.stock -= 1
        libro.save()
        return super().create(validated_data)