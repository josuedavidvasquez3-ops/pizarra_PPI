# Configuración
from django.contrib import messages
from django.db.models import Q
from django.shortcuts import render, redirect
from django.contrib.auth import update_session_auth_hash, get_user_model
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from .models import Nota

# Autenticación
# Gestión de Usuarios
# Gestión de Notas
# Vistas
# Utilidades


# Vistas principales
@login_required
def inicio(request):

    if request.method == "POST":
        Nota.objects.create(
            titulo=request.POST['titulo'],
            detalle=request.POST['detalle'],
            color=request.POST['color'],
            owner=request.user,
        )
        messages.success(request, 'Nota guardada correctamente.')
        return redirect('index')

    query = request.GET.get('q', '').strip()
    selected_owner = request.GET.get('owner', '').strip()
    User = get_user_model()

    if request.user.is_superuser:
        pendientes = Nota.objects.filter(finalizada=False)
        finalizadas = Nota.objects.filter(finalizada=True)
        notas_base = Nota.objects.all()
        usuarios = User.objects.all().order_by('username')
    else:
        pendientes = Nota.objects.filter(finalizada=False, owner=request.user)
        finalizadas = Nota.objects.filter(finalizada=True, owner=request.user)
        notas_base = Nota.objects.filter(owner=request.user)
        usuarios = User.objects.filter(pk=request.user.pk)

    if selected_owner:
        pendientes = pendientes.filter(owner_id=selected_owner)
        finalizadas = finalizadas.filter(owner_id=selected_owner)
        notas_base = notas_base.filter(owner_id=selected_owner)

    if query:
        filtro = Q(titulo__icontains=query) | Q(detalle__icontains=query)
        pendientes = pendientes.filter(filtro)
        finalizadas = finalizadas.filter(filtro)

    # Utilidades de búsqueda y sugerencias
    suggestions = []
    for nota in notas_base:
        titulo = (nota.titulo or '').strip()
        if titulo:
            suggestions.append(titulo)

    suggestions = sorted(set(suggestions))[:50]
    pendientes_count = pendientes.count()

    return render(request, "index.html", {
        "pendientes": pendientes,
        "finalizadas": finalizadas,
        "query": query,
        "selected_owner": selected_owner,
        "usuarios": usuarios,
        "suggestions": suggestions,
        "pendientes_count": pendientes_count,
    })


# Gestión de Notas
@login_required
def eliminar(request, id):
    nota = Nota.objects.get(id=id)
    if nota.owner != request.user and not request.user.is_superuser:
        messages.error(request, 'No tienes permiso para eliminar esta nota.')
        return redirect('index')

    nota.delete()
    messages.success(request, 'Nota eliminada correctamente.')
    return redirect('index')

@login_required
def finalizar(request, id):
    nota = Nota.objects.get(id=id)
    if nota.owner != request.user and not request.user.is_superuser:
        messages.error(request, 'No tienes permiso para finalizar esta nota.')
        return redirect('index')

    nota.finalizada = True
    nota.fecha_finalizacion = timezone.now()
    nota.save()
    messages.success(request, 'Nota finalizada correctamente.')
    return redirect('index')

@login_required
def editar(request, id):
    nota = Nota.objects.get(id=id)

    if nota.owner != request.user and not request.user.is_superuser:
        messages.error(request, 'No tienes permiso para editar esta nota.')
        return redirect('index')

    if request.method == "POST":
        nota.titulo = request.POST['titulo']
        nota.detalle = request.POST['detalle']
        nota.color = request.POST['color']
        nota.save()
        messages.success(request, 'Nota actualizada correctamente.')
        return redirect('index')

    return render(request, "editar.html", {
        "nota": nota
    })

# Gestión de Usuarios
@login_required
def perfil(request):
    user = request.user

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        first_name = request.POST.get('first_name', '').strip()
        last_name = request.POST.get('last_name', '').strip()
        password = request.POST.get('password', '')
        password_confirm = request.POST.get('password_confirm', '')

        errors = False

        if username and username != user.username:
            User = get_user_model()
            if User.objects.filter(username=username).exclude(pk=user.pk).exists():
                messages.error(request, 'El nombre de usuario ya está en uso.')
                errors = True
            else:
                user.username = username

        user.email = email
        user.first_name = first_name
        user.last_name = last_name

        if password or password_confirm:
            if password != password_confirm:
                messages.error(request, 'Las contraseñas no coinciden.')
                errors = True
            elif password:
                user.set_password(password)

        if not errors:
            user.save()
            if password:
                update_session_auth_hash(request, user)
            messages.success(request, 'Datos actualizados')
            return redirect('perfil')

        return render(request, 'perfil.html', {
            'user': user
        })

    return render(request, 'perfil.html', {
        'user': user
    })

@login_required
def finalizadas(request):

    User = get_user_model()

    if request.user.is_superuser:
        notas = Nota.objects.filter(finalizada=True)
        usuarios = User.objects.all().order_by('username')
    else:
        notas = Nota.objects.filter(finalizada=True, owner=request.user)
        usuarios = User.objects.filter(pk=request.user.pk)

    return render(request, "finalizadas.html", {
        "notas": notas,
        "usuarios": usuarios,
    })