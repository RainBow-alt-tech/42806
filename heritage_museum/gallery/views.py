from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.utils.translation import gettext_lazy as _
from django.core.paginator import Paginator
from .models import ExhibitionHall, Exhibition, VirtualTour, TourSpot
from exhibits.models import Exhibit, Category


def is_staff_or_superuser(user):
    return user.is_staff or user.is_superuser


def index(request):
    featured_exhibitions = Exhibition.objects.filter(
        status='active', 
        featured=True
    ).select_related('hall', 'category').prefetch_related('exhibits')[:6]
    
    featured_exhibits = Exhibit.objects.filter(
        status='published', 
        featured=True
    ).select_related('category', 'area').prefetch_related('tags')[:12]
    
    halls = ExhibitionHall.objects.filter(is_active=True).prefetch_related('exhibitions')
    
    context = {
        'featured_exhibitions': featured_exhibitions,
        'featured_exhibits': featured_exhibits,
        'halls': halls,
        'title': _('Heritage Museum'),
    }
    return render(request, 'gallery/index.html', context)


def hall_list(request):
    halls = ExhibitionHall.objects.filter(is_active=True).prefetch_related('exhibitions')
    
    context = {
        'halls': halls,
        'title': _('Exhibition Halls'),
    }
    return render(request, 'gallery/hall_list.html', context)


def hall_detail(request, slug):
    hall = get_object_or_404(ExhibitionHall, slug=slug, is_active=True)
    exhibitions = Exhibition.objects.filter(
        hall=hall, 
        status='active'
    ).select_related('category').prefetch_related('exhibits')
    
    context = {
        'hall': hall,
        'exhibitions': exhibitions,
        'title': hall.name,
    }
    return render(request, 'gallery/hall_detail.html', context)


def exhibition_list(request):
    exhibitions = Exhibition.objects.filter(
        status='active'
    ).select_related('hall', 'category').prefetch_related('exhibits')
    
    category_slug = request.GET.get('category')
    if category_slug:
        category = get_object_or_404(Category, slug=category_slug)
        exhibitions = exhibitions.filter(category=category)
    
    hall_slug = request.GET.get('hall')
    if hall_slug:
        hall = get_object_or_404(ExhibitionHall, slug=hall_slug)
        exhibitions = exhibitions.filter(hall=hall)
    
    featured = request.GET.get('featured')
    if featured:
        exhibitions = exhibitions.filter(featured=True)
    
    sort = request.GET.get('sort', '-created_at')
    exhibitions = exhibitions.order_by(sort)
    
    paginator = Paginator(exhibitions, 9)
    page = request.GET.get('page')
    exhibitions_page = paginator.get_page(page)
    
    categories = Category.objects.filter(is_active=True)
    halls = ExhibitionHall.objects.filter(is_active=True)
    
    context = {
        'exhibitions': exhibitions_page,
        'categories': categories,
        'halls': halls,
        'title': _('Exhibitions'),
    }
    return render(request, 'gallery/exhibition_list.html', context)


def exhibition_detail(request, slug):
    exhibition = get_object_or_404(Exhibition, slug=slug, status='active')
    exhibition.increment_view_count()
    
    exhibits = exhibition.exhibits.filter(status='published').select_related('category', 'area')
    
    try:
        virtual_tour = exhibition.virtual_tour
        tour_spots = virtual_tour.spots.all()
    except VirtualTour.DoesNotExist:
        virtual_tour = None
        tour_spots = []
    
    context = {
        'exhibition': exhibition,
        'exhibits': exhibits,
        'virtual_tour': virtual_tour,
        'tour_spots': tour_spots,
        'title': exhibition.title,
    }
    return render(request, 'gallery/exhibition_detail.html', context)


def virtual_tour_view(request, exhibition_slug):
    exhibition = get_object_or_404(Exhibition, slug=exhibition_slug, status='active')
    virtual_tour = get_object_or_404(VirtualTour, exhibition=exhibition, is_active=True)
    tour_spots = virtual_tour.spots.all()
    
    context = {
        'exhibition': exhibition,
        'virtual_tour': virtual_tour,
        'tour_spots': tour_spots,
        'title': _('Virtual Tour: {title}').format(title=exhibition.title),
    }
    return render(request, 'gallery/virtual_tour.html', context)


@login_required
@user_passes_test(is_staff_or_superuser)
def exhibition_create(request):
    if request.method == 'POST':
        pass
    else:
        pass
    
    context = {
        'title': _('Create Exhibition'),
    }
    return render(request, 'gallery/exhibition_form.html', context)


@login_required
@user_passes_test(is_staff_or_superuser)
def exhibition_edit(request, slug):
    exhibition = get_object_or_404(Exhibition, slug=slug)
    
    context = {
        'exhibition': exhibition,
        'title': _('Edit Exhibition'),
    }
    return render(request, 'gallery/exhibition_form.html', context)
