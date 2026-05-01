from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils.translation import gettext_lazy as _
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from .models import Comment, CommentLike, Review, ReviewHelpful
from exhibits.models import Exhibit
from gallery.models import Exhibition


@require_POST
def comment_create(request):
    if not request.user.is_authenticated and not request.POST.get('guest_name'):
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'success': False,
                'error': _('Please login or provide your name.')
            }, status=400)
        messages.error(request, _('Please login or provide your name.'))
        return redirect(request.META.get('HTTP_REFERER', '/'))
    
    content = request.POST.get('content', '').strip()
    if not content:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'success': False,
                'error': _('Comment content cannot be empty.')
            }, status=400)
        messages.error(request, _('Comment content cannot be empty.'))
        return redirect(request.META.get('HTTP_REFERER', '/'))
    
    comment = Comment()
    comment.content = content
    
    if request.user.is_authenticated:
        comment.user = request.user
    else:
        comment.guest_name = request.POST.get('guest_name', '')
        comment.guest_email = request.POST.get('guest_email', '')
        comment.is_anonymous = bool(request.POST.get('is_anonymous', False))
    
    exhibit_id = request.POST.get('exhibit_id')
    if exhibit_id:
        comment.exhibit = get_object_or_404(Exhibit, id=exhibit_id)
    
    exhibition_id = request.POST.get('exhibition_id')
    if exhibition_id:
        comment.exhibition = get_object_or_404(Exhibition, id=exhibition_id)
    
    parent_id = request.POST.get('parent_id')
    if parent_id:
        comment.parent = get_object_or_404(Comment, id=parent_id)
    
    if request.META.get('REMOTE_ADDR'):
        comment.ip_address = request.META.get('REMOTE_ADDR')
    if request.META.get('HTTP_USER_AGENT'):
        comment.user_agent = request.META.get('HTTP_USER_AGENT')
    
    comment.save()
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'success': True,
            'message': _('Comment submitted successfully. It will be reviewed shortly.')
        })
    
    messages.success(request, _('Comment submitted successfully. It will be reviewed shortly.'))
    return redirect(request.META.get('HTTP_REFERER', '/'))


@login_required
@require_POST
def comment_like(request, comment_id):
    comment = get_object_or_404(Comment, id=comment_id)
    user = request.user
    
    like, created = CommentLike.objects.get_or_create(comment=comment, user=user)
    
    if not created:
        like.delete()
        is_liked = False
        comment.like_count -= 1
    else:
        is_liked = True
        comment.like_count += 1
        if request.META.get('REMOTE_ADDR'):
            like.ip_address = request.META.get('REMOTE_ADDR')
        like.save()
    
    comment.save(update_fields=['like_count'])
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'success': True,
            'is_liked': is_liked,
            'like_count': comment.like_count
        })
    
    return redirect(request.META.get('HTTP_REFERER', '/'))


@login_required
def review_create(request, exhibit_id):
    exhibit = get_object_or_404(Exhibit, id=exhibit_id)
    
    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        content = request.POST.get('content', '').strip()
        rating = request.POST.get('rating')
        
        if not title or not content or not rating:
            messages.error(request, _('Please fill in all required fields.'))
            return redirect('exhibits:detail', slug=exhibit.slug)
        
        try:
            rating = int(rating)
            if rating < 1 or rating > 5:
                raise ValueError
        except (ValueError, TypeError):
            messages.error(request, _('Invalid rating.'))
            return redirect('exhibits:detail', slug=exhibit.slug)
        
        review, created = Review.objects.get_or_create(
            user=request.user,
            exhibit=exhibit,
            defaults={
                'title': title,
                'content': content,
                'rating': rating
            }
        )
        
        if not created:
            review.title = title
            review.content = content
            review.rating = rating
            review.save()
            messages.success(request, _('Review updated successfully.'))
        else:
            messages.success(request, _('Review submitted successfully. It will be reviewed shortly.'))
        
        return redirect('exhibits:detail', slug=exhibit.slug)
    
    return redirect('exhibits:detail', slug=exhibit.slug)


@login_required
@require_POST
def review_helpful(request, review_id):
    review = get_object_or_404(Review, id=review_id)
    user = request.user
    is_helpful = request.POST.get('is_helpful') == 'true'
    
    helpful, created = ReviewHelpful.objects.get_or_create(
        review=review,
        user=user,
        defaults={'is_helpful': is_helpful}
    )
    
    if not created:
        if helpful.is_helpful == is_helpful:
            helpful.delete()
            if is_helpful:
                review.helpful_count -= 1
        else:
            helpful.is_helpful = is_helpful
            helpful.save()
            if is_helpful:
                review.helpful_count += 1
            else:
                review.helpful_count -= 1
    else:
        if is_helpful:
            review.helpful_count += 1
    
    review.save(update_fields=['helpful_count'])
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'success': True,
            'helpful_count': review.helpful_count
        })
    
    return redirect(request.META.get('HTTP_REFERER', '/'))


def comment_list(request):
    comments = Comment.objects.filter(
        status='approved',
        parent__isnull=True
    ).select_related('user', 'exhibit', 'exhibition').prefetch_related('replies')
    
    exhibit_id = request.GET.get('exhibit')
    if exhibit_id:
        comments = comments.filter(exhibit_id=exhibit_id)
    
    exhibition_id = request.GET.get('exhibition')
    if exhibition_id:
        comments = comments.filter(exhibition_id=exhibition_id)
    
    user_id = request.GET.get('user')
    if user_id:
        comments = comments.filter(user_id=user_id)
    
    context = {
        'comments': comments,
        'title': _('Comments'),
    }
    return render(request, 'comments/list.html', context)
