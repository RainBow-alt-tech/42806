from django.urls import path
from . import views

app_name = 'users'

urlpatterns = [
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('profile/', views.profile, name='profile'),
    path('profile/edit/', views.edit_profile, name='edit_profile'),
    path('profile/change-password/', views.change_password, name='change_password'),
    path('favorites/', views.my_favorites, name='favorites'),
    path('toggle-favorite/<int:exhibit_id>/', views.toggle_favorite, name='toggle_favorite'),
    path('user/<str:username>/', views.user_public_profile, name='public_profile'),
]
