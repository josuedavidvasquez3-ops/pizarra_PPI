# Configuración de la aplicación
from django.apps import AppConfig

# Gestión de la app de tablero
class TableroConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'tablero'