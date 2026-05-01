from django.urls import path
from . import views

app_name = 'comments'

urlpatterns = [
    path('', views.comment_list, name='list'),
    path('create/', views.comment_create, name='create'),
    path('<int:comment_id>/like/', views.comment_like, name='like'),
    path('reviews/create/<int:exhibit_id>/', views.review_create, name='review_create'),
    path('reviews/<int:review_id>/helpful/', views.review_helpful, name='review_helpful'),
]
