from django.urls import path
from . import views

app_name = 'gallery'

urlpatterns = [
    path('', views.index, name='index'),
    path('halls/', views.hall_list, name='hall_list'),
    path('halls/<slug:slug>/', views.hall_detail, name='hall_detail'),
    path('exhibitions/', views.exhibition_list, name='exhibition_list'),
    path('exhibitions/<slug:slug>/', views.exhibition_detail, name='exhibition_detail'),
    path('exhibitions/<slug:slug>/virtual-tour/', views.virtual_tour_view, name='virtual_tour'),
    path('exhibitions/create/', views.exhibition_create, name='exhibition_create'),
    path('exhibitions/<slug:slug>/edit/', views.exhibition_edit, name='exhibition_edit'),
]
