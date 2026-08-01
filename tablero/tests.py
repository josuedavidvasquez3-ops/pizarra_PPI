# Configuración de pruebas
from django.contrib.auth import get_user_model
from django.contrib.messages import get_messages
from django.test import TestCase
from django.urls import reverse

# Gestión de Notas
from .models import Nota


# Pruebas de permisos y comportamiento de notas
class NotaPermissionsTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username='usuario', password='12345')
        self.other_user = get_user_model().objects.create_user(username='otro', password='12345')
        self.admin = get_user_model().objects.create_user(
            username='admin',
            password='12345',
            is_staff=True,
            is_superuser=True,
        )
        self.note_user = Nota.objects.create(
            titulo='Mi nota',
            detalle='Detalle de prueba',
            color='#fff799',
            owner=self.user,
        )
        self.note_other = Nota.objects.create(
            titulo='Otra nota',
            detalle='Detalle de otro usuario',
            color='#ffcc80',
            owner=self.other_user,
        )
        self.note_other_finalizada = Nota.objects.create(
            titulo='Nota finalizada otro',
            detalle='Finalizada por otro usuario',
            color='#e0e0e0',
            owner=self.other_user,
            finalizada=True,
        )

    def test_usuario_ve_solo_sus_notas(self):
        self.client.login(username='usuario', password='12345')
        response = self.client.get(reverse('index'))

        self.assertContains(response, 'Mi nota')
        self.assertNotContains(response, 'Otra nota')

    def test_admin_ve_todas_las_notas(self):
        self.client.login(username='admin', password='12345')
        response = self.client.get(reverse('index'))

        self.assertContains(response, 'Mi nota')
        self.assertContains(response, 'Otra nota')
        self.assertContains(response, 'Nota finalizada otro')

    def test_usuario_ve_solo_sus_notas_finalizadas(self):
        self.client.login(username='usuario', password='12345')
        response = self.client.get(reverse('finalizadas'))

        self.assertContains(response, 'Mi nota')
        self.assertNotContains(response, 'Nota finalizada otro')

    def test_admin_ve_todas_las_notas_finalizadas(self):
        self.client.login(username='admin', password='12345')
        response = self.client.get(reverse('finalizadas'))

        self.assertContains(response, 'Mi nota')
        self.assertContains(response, 'Nota finalizada otro')

    def test_usuario_ve_contador_de_notas_pendientes_en_index(self):
        self.client.login(username='usuario', password='12345')
        response = self.client.get(reverse('index'))

        self.assertContains(response, '1 nota pendiente')

    def test_login_no_sugiere_usuarios_existentes(self):
        response = self.client.get(reverse('login'))

        self.assertContains(response, 'autocomplete="off"', html=False)

    def test_crear_nota_asigna_usuario_y_muestra_mensaje(self):
        self.client.login(username='usuario', password='12345')
        response = self.client.post(
            reverse('index'),
            {
                'titulo': 'Nueva nota',
                'detalle': 'Creada desde prueba',
                'color': '#a3e635',
            },
            follow=True,
        )

        self.assertEqual(Nota.objects.filter(owner=self.user).count(), 2)
        messages = list(get_messages(response.wsgi_request))
        self.assertTrue(any('Nota guardada correctamente.' in str(message) for message in messages))

    def test_usuario_no_puede_editar_nota_de_otro(self):
        self.client.login(username='usuario', password='12345')
        response = self.client.post(
            reverse('editar', args=[self.note_other.id]),
            {
                'titulo': 'Intento',
                'detalle': 'No permitido',
                'color': '#ffffff',
            },
            follow=True,
        )

        self.assertRedirects(response, reverse('index'))
        self.assertContains(response, 'No tienes permiso')

    def test_usuario_puede_finalizar_nota_y_muestra_mensaje(self):
        self.client.login(username='usuario', password='12345')
        response = self.client.get(reverse('finalizar', args=[self.note_user.id]), follow=True)

        self.note_user.refresh_from_db()
        self.assertTrue(self.note_user.finalizada)
        self.assertIsNotNone(self.note_user.fecha_finalizacion)
        self.assertContains(response, 'Nota finalizada correctamente.')

    def test_usuario_puede_eliminar_nota_y_muestra_mensaje(self):
        self.client.login(username='usuario', password='12345')
        response = self.client.get(reverse('eliminar', args=[self.note_user.id]), follow=True)

        self.assertFalse(Nota.objects.filter(id=self.note_user.id).exists())
        self.assertContains(response, 'Nota eliminada correctamente.')

    def test_usuario_puede_actualizar_sus_datos_de_perfil(self):
        self.client.login(username='usuario', password='12345')
        response = self.client.post(
            reverse('perfil'),
            {
                'username': 'usuario',
                'first_name': 'Juan',
                'last_name': 'Pérez',
                'email': 'juan@example.com',
            },
            follow=True,
        )

        self.assertContains(response, 'Datos actualizados')
        self.user.refresh_from_db()
        self.assertEqual(self.user.first_name, 'Juan')
