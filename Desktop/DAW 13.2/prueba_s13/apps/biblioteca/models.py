"""
Modelos del Caso 1: Sistema de Gestión de Biblioteca Universitaria.
"""
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone


class Usuario(AbstractUser):
    TIPO_CHOICES = [
        ('estudiante', 'Estudiante'),
        ('docente', 'Docente'),
        ('admin', 'Administrador'),
    ]
    tipo = models.CharField(max_length=20, choices=TIPO_CHOICES, default='estudiante')
    carrera = models.CharField(max_length=100, blank=True)
    telefono = models.CharField(max_length=15, blank=True)

    class Meta:
        verbose_name = 'Usuario'
        verbose_name_plural = 'Usuarios'

    def __str__(self):
        return f"{self.username} ({self.get_tipo_display()})"


class Autor(models.Model):
    nombre = models.CharField(max_length=150)
    nacionalidad = models.CharField(max_length=80, blank=True)
    biografia = models.TextField(blank=True)

    class Meta:
        ordering = ['nombre']

    def __str__(self):
        return self.nombre


class Categoria(models.Model):
    nombre = models.CharField(max_length=80, unique=True)

    class Meta:
        ordering = ['nombre']

    def __str__(self):
        return self.nombre


class Libro(models.Model):
    isbn = models.CharField(max_length=20, unique=True)
    titulo = models.CharField(max_length=200)
    autor = models.ForeignKey(Autor, on_delete=models.CASCADE, related_name='libros')
    editorial = models.CharField(max_length=120)
    año = models.PositiveIntegerField()
    categoria = models.ForeignKey(
        Categoria, on_delete=models.PROTECT, related_name='libros'
    )
    stock = models.PositiveIntegerField(default=0)
    estante = models.CharField(max_length=20)
    piso = models.PositiveSmallIntegerField(default=1)

    class Meta:
        ordering = ['titulo']

    @property
    def disponible(self):
        """Campo calculado: True si hay stock."""
        return self.stock > 0

    def __str__(self):
        return f"{self.titulo} ({self.año})"


class Prestamo(models.Model):
    ESTADOS = [
        ('activo', 'Activo'),
        ('devuelto', 'Devuelto'),
        ('vencido', 'Vencido'),
    ]
    usuario = models.ForeignKey(
        Usuario, on_delete=models.CASCADE, related_name='prestamos'
    )
    libro = models.ForeignKey(
        Libro, on_delete=models.CASCADE, related_name='prestamos'
    )
    fecha_prestamo = models.DateField(auto_now_add=True)
    fecha_devolucion = models.DateField()
    estado = models.CharField(max_length=10, choices=ESTADOS, default='activo')

    class Meta:
        ordering = ['-fecha_prestamo']

    @property
    def dias_restantes(self):
        """Días hasta la devolución (negativo si ya venció)."""
        return (self.fecha_devolucion - timezone.now().date()).days

    @property
    def multa(self):
        """S/ 2.00 por cada día vencido."""
        dias_vencido = -self.dias_restantes
        return round(dias_vencido * 2.0, 2) if dias_vencido > 0 else 0.0

    def __str__(self):
        return f"{self.usuario} → {self.libro} ({self.estado})"