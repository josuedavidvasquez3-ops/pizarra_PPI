from django.db import models

class Nota(models.Model):
    titulo = models.CharField(max_length=100)
    detalle = models.TextField()
    color = models.CharField(max_length=20)
    finalizada = models.BooleanField(default=False)

    def __str__(self):
        return self.titulo