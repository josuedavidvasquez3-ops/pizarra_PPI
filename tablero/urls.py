from django.urls import path
from . import views

urlpatterns = [
    path('', views.inicio, name='index'),
    path('eliminar/<int:id>/', views.eliminar, name='eliminar'),
    path('finalizar/<int:id>/', views.finalizar, name='finalizar'),
    path('editar/<int:id>/', views.editar, name='editar'),
    path('finalizadas/', views.finalizadas, name='finalizadas'),
]