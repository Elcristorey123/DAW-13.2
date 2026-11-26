from django.db import models
from django.contrib.auth import get_user_model

Usuario = get_user_model()

class Categoria(models.Model):
    nombre = models.CharField(max_length=80, unique=True)
    def __str__(self): return self.nombre

class Producto(models.Model):
    sku = models.CharField(max_length=40, unique=True)
    nombre = models.CharField(max_length=200)
    precio = models.DecimalField(max_digits=10, decimal_places=2)
    descuento = models.PositiveSmallIntegerField(default=0, help_text="Porcentaje de 0 a 100")
    stock = models.PositiveIntegerField(default=0)
    especificaciones = models.JSONField(default=dict, blank=True)
    categoria = models.ForeignKey(Categoria, on_delete=models.PROTECT, related_name='productos')

    @property
    def precio_con_descuento(self):
        return round(float(self.precio) * (1 - self.descuento / 100), 2)

    @property
    def disponible(self):
        return self.stock > 0

    def __str__(self): return self.nombre

class Resena(models.Model):
    producto = models.ForeignKey(Producto, on_delete=models.CASCADE, related_name='resenas')
    usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE)
    calificacion = models.PositiveSmallIntegerField(choices=[(i, str(i)) for i in range(1, 6)])
    comentario = models.TextField()
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    def __str__(self): return f"{self.usuario} - {self.producto} ({self.calificacion}★)"