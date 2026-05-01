from django.urls import path
from . import views

app_name = 'exhibits'

urlpatterns = [
    path('', views.exhibit_list, name='list'),
    path('create/', views.exhibit_create, name='create'),
    path('<slug:slug>/', views.exhibit_detail, name='detail'),
    path('<slug:slug>/edit/', views.exhibit_edit, name='edit'),
    path('<slug:slug>/delete/', views.exhibit_delete, name='delete'),
    path('<int:exhibit_id>/images/add/', views.exhibit_image_add, name='image_add'),
    path('images/<int:image_id>/delete/', views.exhibit_image_delete, name='image_delete'),
    path('<int:exhibit_id>/process-steps/add/', views.process_step_add, name='process_step_add'),
    path('process-steps/<int:step_id>/delete/', views.process_step_delete, name='process_step_delete'),
    path('categories/', views.category_list, name='category_list'),
    path('categories/<slug:slug>/', views.category_detail, name='category_detail'),
    path('inheritors/', views.inheritor_list, name='inheritor_list'),
    path('inheritors/<int:pk>/', views.inheritor_detail, name='inheritor_detail'),
]
