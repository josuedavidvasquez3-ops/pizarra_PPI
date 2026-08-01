# Configuración
from django.conf import settings
from django.db import models
from django.utils import timezone


# Gestión de Notas
class Nota(models.Model):
    titulo = models.CharField(max_length=100)
    detalle = models.TextField()
    color = models.CharField(max_length=20)
    finalizada = models.BooleanField(default=False)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notas',
        null=True,
        blank=True,
    )
    fecha_creacion = models.DateTimeField(default=timezone.now)
    fecha_finalizacion = models.DateTimeField(null=True, blank=True)

    # Utilidades
    def __str__(self):
        return self.titulo