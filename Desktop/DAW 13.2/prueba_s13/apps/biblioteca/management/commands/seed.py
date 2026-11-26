"""Comando para poblar la base de datos con datos realistas."""
from django.core.management.base import BaseCommand
from apps.biblioteca.models import Autor, Categoria, Libro
from faker import Faker
import random

class Command(BaseCommand):
    help = 'Poblar BD con datos realistas de la biblioteca'

    def handle(self, *args, **kwargs):
        fake = Faker('es_ES')
        self.stdout.write("Generando datos...")
        
        # Categorías
        categorias_nombres = ['Ingeniería', 'Ciencias', 'Literatura', 'Historia', 'Tecnología']
        categorias = []
        for nombre in categorias_nombres:
            cat, _ = Categoria.objects.get_or_create(nombre=nombre)
            categorias.append(cat)

        # Autores
        autores = []
        for _ in range(15):
            autor = Autor.objects.create(
                nombre=fake.name(),
                nacionalidad=fake.country(),
                biografia=fake.text(max_nb_chars=200)
            )
            autores.append(autor)

        # Libros
        for _ in range(100):
            Libro.objects.create(
                isbn=fake.isbn13(),
                titulo=fake.sentence(nb_words=4),
                autor=random.choice(autores),
                editorial=fake.company(),
                año=random.randint(1990, 2024),
                categoria=random.choice(categorias),
                stock=random.randint(0, 10),
                estante=f"E{random.randint(1,20)}",
                piso=random.randint(1, 4)
            )
            
        self.stdout.write(self.style.SUCCESS('¡Éxito! 100 libros creados.'))