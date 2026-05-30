from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.contrib.auth.forms import UserCreationForm

from .models import Material, Comment, Rating
from .forms import MaterialForm, CommentForm, RatingForm


def material_list(request):
    query = request.GET.get('q', '')
    materials = Material.objects.all().order_by('-uploaded_at')

    if query:
        materials = materials.filter(
            Q(title__icontains=query) |
            Q(subject__icontains=query) |
            Q(instructor__icontains=query)
        )

    return render(request, 'materials/material_list.html', {
        'materials': materials,
        'query': query,
    })


def material_detail(request, pk):
    material = get_object_or_404(Material, pk=pk)
    comment_form = CommentForm()
    rating_form = RatingForm()
    user_rating = None

    if request.user.is_authenticated:
        user_rating = Rating.objects.filter(
            material=material,
            user=request.user
        ).first()

    return render(request, 'materials/material_detail.html', {
        'material': material,
        'comment_form': comment_form,
        'rating_form': rating_form,
        'user_rating': user_rating,
    })


@login_required
def upload_material(request):
    if request.method == 'POST':
        form = MaterialForm(request.POST, request.FILES)
        if form.is_valid():
            material = form.save(commit=False)
            material.uploaded_by = request.user
            material.save()
            return redirect('material_detail', pk=material.pk)
    else:
        form = MaterialForm()

    return render(request, 'materials/upload_material.html', {'form': form})


@login_required
def add_comment(request, pk):
    material = get_object_or_404(Material, pk=pk)
    if request.method == 'POST':
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.material = material
            comment.user = request.user
            comment.save()
    return redirect('material_detail', pk=pk)


@login_required
def add_rating(request, pk):
    material = get_object_or_404(Material, pk=pk)
    if request.method == 'POST':
        form = RatingForm(request.POST)
        if form.is_valid():
            value = form.cleaned_data['value']
            Rating.objects.update_or_create(
                material=material,
                user=request.user,
                defaults={'value': value}
            )
    return redirect('material_detail', pk=pk)


def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('login')
    else:
        form = UserCreationForm()

    return render(request, 'registration/register.html', {'form': form})
