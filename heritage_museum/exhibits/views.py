from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.utils.translation import gettext_lazy as _
from django.core.paginator import Paginator
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from .models import (
    Exhibit, 
    Category, 
    Tag, 
    HeritageArea, 
    Inheritor, 
    ExhibitImage, 
    ProcessStep
)
from .forms import (
    ExhibitForm, 
    CategoryForm, 
    TagForm, 
    HeritageAreaForm, 
    InheritorForm,
    ExhibitImageForm,
    ProcessStepForm
)
from users.models import Favorite


def is_staff_or_superuser(user):
    return user.is_staff or user.is_superuser


def exhibit_list(request):
    exhibits = Exhibit.objects.filter(status='published').select_related('category', 'area').prefetch_related('tags', 'inheritors')
    
    category_slug = request.GET.get('category')
    if category_slug:
        category = get_object_or_404(Category, slug=category_slug)
        exhibits = exhibits.filter(category=category)
    
    tag_slug = request.GET.get('tag')
    if tag_slug:
        tag = get_object_or_404(Tag, slug=tag_slug)
        exhibits = exhibits.filter(tags=tag)
    
    area_id = request.GET.get('area')
    if area_id:
        exhibits = exhibits.filter(area_id=area_id)
    
    inheritor_id = request.GET.get('inheritor')
    if inheritor_id:
        exhibits = exhibits.filter(inheritors__id=inheritor_id)
    
    featured = request.GET.get('featured')
    if featured:
        exhibits = exhibits.filter(featured=True)
    
    sort = request.GET.get('sort', '-created_at')
    exhibits = exhibits.order_by(sort)
    
    paginator = Paginator(exhibits, 12)
    page = request.GET.get('page')
    exhibits_page = paginator.get_page(page)
    
    categories = Category.objects.filter(is_active=True)
    tags = Tag.objects.all()
    areas = HeritageArea.objects.all()
    inheritors = Inheritor.objects.filter(is_active=True)
    
    context = {
        'exhibits': exhibits_page,
        'categories': categories,
        'tags': tags,
        'areas': areas,
        'inheritors': inheritors,
        'title': _('Exhibits'),
    }
    return render(request, 'exhibits/list.html', context)


def exhibit_detail(request, slug):
    exhibit = get_object_or_404(Exhibit, slug=slug, status='published')
    exhibit.increment_view_count()
    
    images = exhibit.images.all()
    process_steps = exhibit.process_steps.all()
    comments = exhibit.comments.filter(status='approved', parent__isnull=True).select_related('user')
    
    is_favorite = False
    if request.user.is_authenticated:
        is_favorite = Favorite.objects.filter(user=request.user, exhibit=exhibit).exists()
    
    related_exhibits = Exhibit.objects.filter(
        status='published',
        category=exhibit.category
    ).exclude(id=exhibit.id)[:6]
    
    context = {
        'exhibit': exhibit,
        'images': images,
        'process_steps': process_steps,
        'comments': comments,
        'is_favorite': is_favorite,
        'related_exhibits': related_exhibits,
        'title': exhibit.title,
    }
    return render(request, 'exhibits/detail.html', context)


@login_required
@user_passes_test(is_staff_or_superuser)
def exhibit_create(request):
    if request.method == 'POST':
        form = ExhibitForm(request.POST, request.FILES)
        if form.is_valid():
            exhibit = form.save(commit=False)
            exhibit.created_by = request.user
            exhibit.save()
            form.save_m2m()
            messages.success(request, _('Exhibit created successfully.'))
            return redirect('exhibits:detail', slug=exhibit.slug)
    else:
        form = ExhibitForm()
    
    context = {
        'form': form,
        'title': _('Create Exhibit'),
    }
    return render(request, 'exhibits/form.html', context)


@login_required
@user_passes_test(is_staff_or_superuser)
def exhibit_edit(request, slug):
    exhibit = get_object_or_404(Exhibit, slug=slug)
    
    if request.method == 'POST':
        form = ExhibitForm(request.POST, request.FILES, instance=exhibit)
        if form.is_valid():
            form.save()
            messages.success(request, _('Exhibit updated successfully.'))
            return redirect('exhibits:detail', slug=exhibit.slug)
    else:
        form = ExhibitForm(instance=exhibit)
    
    context = {
        'form': form,
        'exhibit': exhibit,
        'title': _('Edit Exhibit'),
    }
    return render(request, 'exhibits/form.html', context)


@login_required
@user_passes_test(is_staff_or_superuser)
def exhibit_delete(request, slug):
    exhibit = get_object_or_404(Exhibit, slug=slug)
    
    if request.method == 'POST':
        exhibit.delete()
        messages.success(request, _('Exhibit deleted successfully.'))
        return redirect('exhibits:list')
    
    context = {
        'exhibit': exhibit,
        'title': _('Delete Exhibit'),
    }
    return render(request, 'exhibits/delete_confirm.html', context)


@login_required
@user_passes_test(is_staff_or_superuser)
def exhibit_image_add(request, exhibit_id):
    exhibit = get_object_or_404(Exhibit, id=exhibit_id)
    
    if request.method == 'POST':
        form = ExhibitImageForm(request.POST, request.FILES)
        if form.is_valid():
            image = form.save(commit=False)
            image.exhibit = exhibit
            image.save()
            messages.success(request, _('Image added successfully.'))
            return redirect('exhibits:edit', slug=exhibit.slug)
    else:
        form = ExhibitImageForm()
    
    context = {
        'form': form,
        'exhibit': exhibit,
        'title': _('Add Image'),
    }
    return render(request, 'exhibits/image_form.html', context)


@login_required
@user_passes_test(is_staff_or_superuser)
def exhibit_image_delete(request, image_id):
    image = get_object_or_404(ExhibitImage, id=image_id)
    exhibit = image.exhibit
    image.delete()
    messages.success(request, _('Image deleted successfully.'))
    return redirect('exhibits:edit', slug=exhibit.slug)


@login_required
@user_passes_test(is_staff_or_superuser)
def process_step_add(request, exhibit_id):
    exhibit = get_object_or_404(Exhibit, id=exhibit_id)
    
    if request.method == 'POST':
        form = ProcessStepForm(request.POST, request.FILES)
        if form.is_valid():
            step = form.save(commit=False)
            step.exhibit = exhibit
            step.save()
            messages.success(request, _('Process step added successfully.'))
            return redirect('exhibits:edit', slug=exhibit.slug)
    else:
        form = ProcessStepForm()
    
    context = {
        'form': form,
        'exhibit': exhibit,
        'title': _('Add Process Step'),
    }
    return render(request, 'exhibits/process_step_form.html', context)


@login_required
@user_passes_test(is_staff_or_superuser)
def process_step_delete(request, step_id):
    step = get_object_or_404(ProcessStep, id=step_id)
    exhibit = step.exhibit
    step.delete()
    messages.success(request, _('Process step deleted successfully.'))
    return redirect('exhibits:edit', slug=exhibit.slug)


def category_list(request):
    categories = Category.objects.filter(is_active=True).prefetch_related('children', 'exhibits')
    
    context = {
        'categories': categories,
        'title': _('Categories'),
    }
    return render(request, 'exhibits/category_list.html', context)


def category_detail(request, slug):
    category = get_object_or_404(Category, slug=slug, is_active=True)
    exhibits = Exhibit.objects.filter(category=category, status='published').select_related('area')
    
    paginator = Paginator(exhibits, 12)
    page = request.GET.get('page')
    exhibits_page = paginator.get_page(page)
    
    context = {
        'category': category,
        'exhibits': exhibits_page,
        'title': category.name,
    }
    return render(request, 'exhibits/category_detail.html', context)


def inheritor_list(request):
    inheritors = Inheritor.objects.filter(is_active=True).select_related('area').prefetch_related('exhibits')
    
    context = {
        'inheritors': inheritors,
        'title': _('Inheritors'),
    }
    return render(request, 'exhibits/inheritor_list.html', context)


def inheritor_detail(request, pk):
    inheritor = get_object_or_404(Inheritor, pk=pk, is_active=True)
    exhibits = Exhibit.objects.filter(inheritors=inheritor, status='published')
    
    context = {
        'inheritor': inheritor,
        'exhibits': exhibits,
        'title': inheritor.name,
    }
    return render(request, 'exhibits/inheritor_detail.html', context)
