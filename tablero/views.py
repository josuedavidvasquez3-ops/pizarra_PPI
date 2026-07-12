from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import Nota


@login_required
def inicio(request):

    if request.method == "POST":
        Nota.objects.create(
            titulo=request.POST['titulo'],
            detalle=request.POST['detalle'],
            color=request.POST['color']
        )
        return redirect('/')

    pendientes = Nota.objects.filter(finalizada=False)
    finalizadas = Nota.objects.filter(finalizada=True)

    return render(request, "index.html", {
        "pendientes": pendientes,
        "finalizadas": finalizadas
    })


@login_required
def eliminar(request, id):
    nota = Nota.objects.get(id=id)
    nota.delete()
    return redirect('/')

@login_required
def finalizar(request, id):
    nota = Nota.objects.get(id=id)
    nota.finalizada = True
    nota.save()
    return redirect('/')

@login_required
def editar(request, id):
    
    nota = Nota.objects.get(id=id)

    if request.method == "POST":
        nota.titulo = request.POST['titulo']
        nota.detalle = request.POST['detalle']
        nota.color = request.POST['color']
        nota.save()

        return redirect('/')

    return render(request, "editar.html", {
        "nota": nota
    })

@login_required
def finalizadas(request):
    
    notas = Nota.objects.filter(finalizada=True)

    return render(request, "finalizadas.html", {
        "notas": notas
    })