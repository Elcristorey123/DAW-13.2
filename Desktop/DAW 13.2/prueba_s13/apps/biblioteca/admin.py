from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Usuario, Autor, Categoria, Libro, Prestamo


@admin.register(Usuario)
class UsuarioAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ('Datos biblioteca', {'fields': ('tipo', 'carrera', 'telefono')}),
    )
    list_display = ('username', 'email', 'tipo', 'carrera', 'is_staff')


@admin.register(Autor)
class AutorAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'nacionalidad')
    search_fields = ('nombre',)


@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ('nombre',)


@admin.register(Libro)
class LibroAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'isbn', 'autor', 'categoria', 'stock', 'año')
    list_filter = ('categoria', 'año')
    search_fields = ('titulo', 'isbn', 'autor__nombre')


@admin.register(Prestamo)
class PrestamoAdmin(admin.ModelAdmin):
    list_display = ('usuario', 'libro', 'fecha_prestamo', 'fecha_devolucion', 'estado')
    list_filter = ('estado',)