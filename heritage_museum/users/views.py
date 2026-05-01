from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils.translation import gettext_lazy as _
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from .models import CustomUser, Favorite
from .forms import (
    CustomUserCreationForm, 
    UserLoginForm, 
    UserProfileForm, 
    PasswordChangeForm
)
from exhibits.models import Exhibit


def register(request):
    if request.user.is_authenticated:
        return redirect('gallery:index')
    
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, _('Registration successful! Welcome to the Heritage Museum.'))
            return redirect('gallery:index')
    else:
        form = CustomUserCreationForm()
    
    context = {
        'form': form,
        'title': _('Register'),
    }
    return render(request, 'users/register.html', context)


def user_login(request):
    if request.user.is_authenticated:
        return redirect('gallery:index')
    
    if request.method == 'POST':
        form = UserLoginForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            
            user = authenticate(request, username=username, password=password)
            if user is None:
                try:
                    user = CustomUser.objects.get(email=username)
                    user = authenticate(request, username=user.username, password=password)
                except CustomUser.DoesNotExist:
                    pass
            
            if user is not None:
                login(request, user)
                messages.success(request, _('Login successful! Welcome back.'))
                next_url = request.GET.get('next')
                if next_url:
                    return redirect(next_url)
                return redirect('gallery:index')
    else:
        form = UserLoginForm()
    
    context = {
        'form': form,
        'title': _('Login'),
    }
    return render(request, 'users/login.html', context)


def user_logout(request):
    logout(request)
    messages.success(request, _('You have been logged out successfully.'))
    return redirect('gallery:index')


@login_required
def profile(request):
    user = request.user
    context = {
        'user': user,
        'title': _('My Profile'),
    }
    return render(request, 'users/profile.html', context)


@login_required
def edit_profile(request):
    user = request.user
    
    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, _('Profile updated successfully.'))
            return redirect('users:profile')
    else:
        form = UserProfileForm(instance=user)
    
    context = {
        'form': form,
        'title': _('Edit Profile'),
    }
    return render(request, 'users/edit_profile.html', context)


@login_required
def change_password(request):
    user = request.user
    
    if request.method == 'POST':
        form = PasswordChangeForm(user, request.POST)
        if form.is_valid():
            new_password = form.cleaned_data.get('new_password1')
            user.set_password(new_password)
            user.save()
            update_session_auth_hash(request, user)
            messages.success(request, _('Password changed successfully.'))
            return redirect('users:profile')
    else:
        form = PasswordChangeForm(user)
    
    context = {
        'form': form,
        'title': _('Change Password'),
    }
    return render(request, 'users/change_password.html', context)


@login_required
def my_favorites(request):
    user = request.user
    favorites = Favorite.objects.filter(user=user).select_related('exhibit')
    exhibits = [fav.exhibit for fav in favorites]
    
    context = {
        'exhibits': exhibits,
        'title': _('My Favorites'),
    }
    return render(request, 'users/favorites.html', context)


@login_required
@require_POST
def toggle_favorite(request, exhibit_id):
    user = request.user
    exhibit = get_object_or_404(Exhibit, id=exhibit_id)
    
    favorite, created = Favorite.objects.get_or_create(user=user, exhibit=exhibit)
    
    if not created:
        favorite.delete()
        is_favorite = False
        message = _('Removed from favorites')
    else:
        is_favorite = True
        message = _('Added to favorites')
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'success': True,
            'is_favorite': is_favorite,
            'message': message
        })
    
    messages.success(request, message)
    return redirect('exhibits:detail', slug=exhibit.slug)


def user_public_profile(request, username):
    user = get_object_or_404(CustomUser, username=username)
    
    context = {
        'profile_user': user,
        'title': _('Profile: {username}').format(username=user.username),
    }
    return render(request, 'users/public_profile.html', context)
