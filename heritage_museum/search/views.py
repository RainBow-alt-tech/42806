from django.shortcuts import render, redirect
from django.contrib import messages
from django.utils.translation import gettext_lazy as _
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import JsonResponse
from .models import SearchHistory, HotSearch, SearchSuggestion
from exhibits.models import Exhibit, Category, Inheritor
from gallery.models import Exhibition


def search(request):
    query = request.GET.get('q', '').strip()
    search_type = request.GET.get('type', 'all')
    
    exhibits = []
    exhibitions = []
    inheritors = []
    categories = []
    results_count = 0
    
    if query:
        filters = {
            'category': request.GET.get('category'),
            'area': request.GET.get('area'),
            'inheritor': request.GET.get('inheritor'),
            'featured': request.GET.get('featured'),
            'sort': request.GET.get('sort', '-created_at')
        }
        
        if search_type in ['all', 'exhibits']:
            exhibits = Exhibit.objects.filter(status='published').select_related('category', 'area')
            exhibits = exhibits.filter(
                Q(title__icontains=query) |
                Q(description__icontains=query) |
                Q(content__icontains=query) |
                Q(materials__icontains=query) |
                Q(techniques__icontains=query)
            )
            
            if filters['category']:
                exhibits = exhibits.filter(category__slug=filters['category'])
            if filters['area']:
                exhibits = exhibits.filter(area_id=filters['area'])
            if filters['inheritor']:
                exhibits = exhibits.filter(inheritors__id=filters['inheritor'])
            if filters['featured']:
                exhibits = exhibits.filter(featured=True)
            
            exhibits = exhibits.order_by(filters['sort']).distinct()
            results_count += exhibits.count()
        
        if search_type in ['all', 'exhibitions']:
            exhibitions = Exhibition.objects.filter(status='active').select_related('hall', 'category')
            exhibitions = exhibitions.filter(
                Q(title__icontains=query) |
                Q(description__icontains=query) |
                Q(content__icontains=query)
            ).distinct()
            results_count += exhibitions.count()
        
        if search_type in ['all', 'inheritors']:
            inheritors = Inheritor.objects.filter(is_active=True).select_related('area')
            inheritors = inheritors.filter(
                Q(name__icontains=query) |
                Q(title__icontains=query) |
                Q(biography__icontains=query) |
                Q(achievements__icontains=query)
            ).distinct()
            results_count += inheritors.count()
        
        if search_type in ['all', 'categories']:
            categories = Category.objects.filter(is_active=True)
            categories = categories.filter(
                Q(name__icontains=query) |
                Q(description__icontains=query)
            ).distinct()
            results_count += categories.count()
        
        if request.user.is_authenticated or request.META.get('REMOTE_ADDR'):
            SearchHistory.objects.create(
                user=request.user if request.user.is_authenticated else None,
                query=query,
                search_type=search_type,
                filters=filters,
                results_count=results_count,
                ip_address=request.META.get('REMOTE_ADDR'),
                user_agent=request.META.get('HTTP_USER_AGENT', '')
            )
        
        hot_search, created = HotSearch.objects.get_or_create(query=query)
        hot_search.increment_count()
    
    paginator_exhibits = Paginator(exhibits, 12) if exhibits else None
    page = request.GET.get('page')
    exhibits_page = paginator_exhibits.get_page(page) if paginator_exhibits else []
    
    hot_searches = HotSearch.objects.filter(is_active=True).order_by('-search_count')[:10]
    suggestions = SearchSuggestion.objects.filter(is_active=True).order_by('sort_order')
    
    categories = Category.objects.filter(is_active=True)
    
    context = {
        'query': query,
        'search_type': search_type,
        'exhibits': exhibits_page,
        'exhibitions': exhibitions,
        'inheritors': inheritors,
        'categories': categories,
        'results_count': results_count,
        'hot_searches': hot_searches,
        'suggestions': suggestions,
        'title': _('Search') if not query else _('Search Results for: {query}').format(query=query),
    }
    return render(request, 'search/results.html', context)


def search_suggestions(request):
    query = request.GET.get('q', '').strip()
    suggestions = []
    
    if query and len(query) >= 2:
        exhibit_suggestions = Exhibit.objects.filter(
            status='published',
            title__icontains=query
        ).values_list('title', flat=True)[:5]
        
        inheritor_suggestions = Inheritor.objects.filter(
            is_active=True,
            name__icontains=query
        ).values_list('name', flat=True)[:5]
        
        category_suggestions = Category.objects.filter(
            is_active=True,
            name__icontains=query
        ).values_list('name', flat=True)[:3]
        
        manual_suggestions = SearchSuggestion.objects.filter(
            is_active=True,
            text__icontains=query
        ).values_list('text', flat=True)[:5]
        
        suggestions = list(exhibit_suggestions) + list(inheritor_suggestions) + list(category_suggestions) + list(manual_suggestions)
        suggestions = list(set(suggestions))[:10]
    
    return JsonResponse({'suggestions': suggestions})
