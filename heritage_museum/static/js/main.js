// 非遗手工艺线上博物馆 - 主JavaScript文件

document.addEventListener('DOMContentLoaded', function() {
    // 初始化所有功能
    initSearchSuggestions();
    initFavoriteButtons();
    initCommentLikes();
    initStarRatings();
    initImageGalleries();
    initVirtualTours();
    initSmoothScroll();
    initLazyLoading();
});

// 搜索建议功能
function initSearchSuggestions() {
    const searchInputs = document.querySelectorAll('input[name="q"]');
    
    searchInputs.forEach(input => {
        let debounceTimer;
        
        input.addEventListener('input', function() {
            clearTimeout(debounceTimer);
            const query = this.value.trim();
            
            if (query.length >= 2) {
                debounceTimer = setTimeout(() => {
                    fetchSearchSuggestions(query, this);
                }, 300);
            } else {
                hideSearchSuggestions(this);
            }
        });
        
        input.addEventListener('focus', function() {
            const query = this.value.trim();
            if (query.length >= 2) {
                fetchSearchSuggestions(query, this);
            }
        });
        
        document.addEventListener('click', function(e) {
            if (!input.contains(e.target)) {
                hideSearchSuggestions(input);
            }
        });
    });
}

function fetchSearchSuggestions(query, input) {
    fetch(`/search/suggestions/?q=${encodeURIComponent(query)}`)
        .then(response => response.json())
        .then(data => {
            displaySearchSuggestions(data.suggestions, input);
        })
        .catch(error => {
            console.error('Error fetching search suggestions:', error);
        });
}

function displaySearchSuggestions(suggestions, input) {
    hideSearchSuggestions(input);
    
    if (suggestions.length === 0) return;
    
    const container = document.createElement('div');
    container.className = 'search-suggestions show';
    container.style.position = 'absolute';
    container.style.top = '100%';
    container.style.left = '0';
    container.style.right = '0';
    container.style.background = 'white';
    container.style.border = '1px solid #ddd';
    container.style.borderTop = 'none';
    container.style.maxHeight = '300px';
    container.style.overflowY = 'auto';
    container.style.zIndex = '1000';
    
    suggestions.forEach(suggestion => {
        const item = document.createElement('div');
        item.className = 'search-suggestion-item';
        item.innerHTML = `<i class="fas fa-search me-2 text-muted"></i>${suggestion}`;
        item.style.padding = '0.5rem 1rem';
        item.style.cursor = 'pointer';
        item.style.borderBottom = '1px solid #eee';
        
        item.addEventListener('click', function() {
            input.value = suggestion;
            input.form.submit();
        });
        
        item.addEventListener('mouseenter', function() {
            this.style.backgroundColor = '#f8f9fa';
        });
        
        item.addEventListener('mouseleave', function() {
            this.style.backgroundColor = '';
        });
        
        container.appendChild(item);
    });
    
    const lastItem = container.lastElementChild;
    if (lastItem) {
        lastItem.style.borderBottom = 'none';
    }
    
    input.parentElement.style.position = 'relative';
    input.parentElement.appendChild(container);
}

function hideSearchSuggestions(input) {
    const existing = input.parentElement.querySelector('.search-suggestions');
    if (existing) {
        existing.remove();
    }
}

// 收藏按钮功能
function initFavoriteButtons() {
    const favoriteButtons = document.querySelectorAll('.favorite-btn');
    
    favoriteButtons.forEach(btn => {
        btn.addEventListener('click', function(e) {
            e.preventDefault();
            const exhibitId = this.dataset.exhibitId;
            
            if (!exhibitId) return;
            
            fetch(`/users/toggle-favorite/${exhibitId}/`, {
                method: 'POST',
                headers: {
                    'X-CSRFToken': getCSRFToken(),
                    'X-Requested-With': 'XMLHttpRequest',
                    'Content-Type': 'application/json'
                }
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    updateFavoriteButton(this, data.is_favorite);
                    showToast(data.message, 'success');
                }
            })
            .catch(error => {
                console.error('Error toggling favorite:', error);
                showToast('操作失败，请稍后重试', 'error');
            });
        });
    });
}

function updateFavoriteButton(btn, isFavorite) {
    const icon = btn.querySelector('i') || btn;
    
    if (isFavorite) {
        btn.classList.add('active');
        if (icon.classList) {
            icon.classList.remove('far');
            icon.classList.add('fas');
        }
    } else {
        btn.classList.remove('active');
        if (icon.classList) {
            icon.classList.remove('fas');
            icon.classList.add('far');
        }
    }
}

// 评论点赞功能
function initCommentLikes() {
    const likeButtons = document.querySelectorAll('.comment-like-btn');
    
    likeButtons.forEach(btn => {
        btn.addEventListener('click', function(e) {
            e.preventDefault();
            const commentId = this.dataset.commentId;
            
            if (!commentId) return;
            
            fetch(`/comments/${commentId}/like/`, {
                method: 'POST',
                headers: {
                    'X-CSRFToken': getCSRFToken(),
                    'X-Requested-With': 'XMLHttpRequest'
                }
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    const countElement = this.querySelector('.like-count');
                    if (countElement) {
                        countElement.textContent = data.like_count;
                    }
                    
                    const icon = this.querySelector('i');
                    if (data.is_liked) {
                        icon.classList.remove('far');
                        icon.classList.add('fas');
                    } else {
                        icon.classList.remove('fas');
                        icon.classList.add('far');
                    }
                }
            })
            .catch(error => {
                console.error('Error liking comment:', error);
            });
        });
    });
}

// 星级评分功能
function initStarRatings() {
    const starRatings = document.querySelectorAll('.star-rating:not(.readonly)');
    
    starRatings.forEach(rating => {
        const stars = rating.querySelectorAll('.star');
        const input = rating.querySelector('input[type="hidden"]') || 
                      rating.closest('form').querySelector('input[name="rating"]');
        
        stars.forEach((star, index) => {
            star.addEventListener('click', function() {
                const value = this.dataset.value || (index + 1);
                
                stars.forEach((s, i) => {
                    if (i <= index) {
                        s.classList.add('active');
                    } else {
                        s.classList.remove('active');
                    }
                });
                
                if (input) {
                    input.value = value;
                }
            });
            
            star.addEventListener('mouseenter', function() {
                stars.forEach((s, i) => {
                    if (i <= index) {
                        s.classList.add('active');
                    } else {
                        s.classList.remove('active');
                    }
                });
            });
        });
        
        rating.addEventListener('mouseleave', function() {
            const activeValue = input ? parseInt(input.value) : 0;
            
            stars.forEach((s, i) => {
                if (i < activeValue) {
                    s.classList.add('active');
                } else {
                    s.classList.remove('active');
                }
            });
        });
    });
}

// 图片画廊功能
function initImageGalleries() {
    const galleryItems = document.querySelectorAll('.gallery-item');
    
    galleryItems.forEach(item => {
        item.addEventListener('click', function() {
            const imgSrc = this.querySelector('img').src;
            openLightbox(imgSrc);
        });
    });
    
    const lightbox = document.getElementById('lightbox');
    if (lightbox) {
        lightbox.addEventListener('click', function(e) {
            if (e.target === this || e.target.classList.contains('lightbox-close')) {
                closeLightbox();
            }
        });
    }
    
    document.addEventListener('keydown', function(e) {
        if (e.key === 'Escape') {
            closeLightbox();
        }
    });
}

function openLightbox(imgSrc) {
    let lightbox = document.getElementById('lightbox');
    
    if (!lightbox) {
        lightbox = document.createElement('div');
        lightbox.id = 'lightbox';
        lightbox.className = 'lightbox-overlay';
        lightbox.style.cssText = `
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: rgba(0, 0, 0, 0.9);
            display: flex;
            align-items: center;
            justify-content: center;
            z-index: 9999;
            cursor: pointer;
        `;
        
        lightbox.innerHTML = `
            <button class="lightbox-close" style="
                position: absolute;
                top: 20px;
                right: 20px;
                background: none;
                border: none;
                color: white;
                font-size: 2rem;
                cursor: pointer;
                z-index: 1;
            ">&times;</button>
            <img src="" alt="Lightbox Image" style="
                max-width: 90%;
                max-height: 90%;
                object-fit: contain;
            ">
        `;
        
        document.body.appendChild(lightbox);
    }
    
    lightbox.querySelector('img').src = imgSrc;
    lightbox.style.display = 'flex';
    document.body.style.overflow = 'hidden';
}

function closeLightbox() {
    const lightbox = document.getElementById('lightbox');
    if (lightbox) {
        lightbox.style.display = 'none';
        document.body.style.overflow = '';
    }
}

// 虚拟导览功能
function initVirtualTours() {
    const tourSpots = document.querySelectorAll('.tour-spot');
    
    tourSpots.forEach(spot => {
        spot.addEventListener('click', function(e) {
            e.stopPropagation();
            const popup = this.querySelector('.tour-spot-popup') || 
                         document.getElementById(`spot-popup-${this.dataset.spotId}`);
            
            if (popup) {
                popup.classList.toggle('show');
            }
        });
    });
    
    document.addEventListener('click', function() {
        document.querySelectorAll('.tour-spot-popup.show').forEach(popup => {
            popup.classList.remove('show');
        });
    });
}

// 平滑滚动
function initSmoothScroll() {
    const anchorLinks = document.querySelectorAll('a[href^="#"]');
    
    anchorLinks.forEach(link => {
        link.addEventListener('click', function(e) {
            const targetId = this.getAttribute('href').substring(1);
            const targetElement = document.getElementById(targetId);
            
            if (targetElement) {
                e.preventDefault();
                targetElement.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });
}

// 图片懒加载
function initLazyLoading() {
    if ('IntersectionObserver' in window) {
        const lazyImages = document.querySelectorAll('img[data-src]');
        
        const imageObserver = new IntersectionObserver((entries, observer) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    const img = entry.target;
                    img.src = img.dataset.src;
                    img.classList.remove('lazy');
                    imageObserver.unobserve(img);
                }
            });
        });
        
        lazyImages.forEach(img => {
            imageObserver.observe(img);
        });
    }
}

// 工具函数
function getCSRFToken() {
    const cookieValue = document.cookie
        .split('; ')
        .find(row => row.startsWith('csrftoken='));
    
    return cookieValue ? cookieValue.split('=')[1] : '';
}

// Toast通知
function showToast(message, type = 'info') {
    let toastContainer = document.getElementById('toast-container');
    
    if (!toastContainer) {
        toastContainer = document.createElement('div');
        toastContainer.id = 'toast-container';
        toastContainer.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            z-index: 9999;
        `;
        document.body.appendChild(toastContainer);
    }
    
    const toast = document.createElement('div');
    const bgColor = type === 'success' ? '#28a745' : 
                    type === 'error' ? '#dc3545' : 
                    type === 'warning' ? '#ffc107' : '#17a2b8';
    
    toast.className = 'toast-notification';
    toast.style.cssText = `
        background: ${bgColor};
        color: white;
        padding: 1rem 1.5rem;
        border-radius: 8px;
        margin-bottom: 10px;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
        animation: slideIn 0.3s ease;
        display: flex;
        align-items: center;
        gap: 10px;
    `;
    
    const icon = type === 'success' ? 'fa-check-circle' :
                 type === 'error' ? 'fa-times-circle' :
                 type === 'warning' ? 'fa-exclamation-circle' : 'fa-info-circle';
    
    toast.innerHTML = `<i class="fas ${icon}"></i>${message}`;
    toastContainer.appendChild(toast);
    
    setTimeout(() => {
        toast.style.animation = 'slideOut 0.3s ease';
        setTimeout(() => {
            toast.remove();
        }, 300);
    }, 3000);
}

// 添加动画样式
const style = document.createElement('style');
style.textContent = `
    @keyframes slideIn {
        from {
            transform: translateX(100%);
            opacity: 0;
        }
        to {
            transform: translateX(0);
            opacity: 1;
        }
    }
    
    @keyframes slideOut {
        from {
            transform: translateX(0);
            opacity: 1;
        }
        to {
            transform: translateX(100%);
            opacity: 0;
        }
    }
    
    .lazy {
        opacity: 0.5;
        transition: opacity 0.3s ease;
    }
`;
document.head.appendChild(style);

// 表单验证辅助函数
function validateEmail(email) {
    const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return re.test(email);
}

function validatePassword(password) {
    if (password.length < 8) return false;
    if (!/[A-Z]/.test(password)) return false;
    if (!/[0-9]/.test(password)) return false;
    return true;
}

// 数字格式化
function formatNumber(num) {
    return num.toString().replace(/\B(?=(\d{3})+(?!\d))/g, ',');
}

// 日期格式化
function formatDate(dateString) {
    const date = new Date(dateString);
    const year = date.getFullYear();
    const month = String(date.getMonth() + 1).padStart(2, '0');
    const day = String(date.getDate()).padStart(2, '0');
    return `${year}-${month}-${day}`;
}

// 相对时间显示
function timeAgo(dateString) {
    const seconds = Math.floor((new Date() - new Date(dateString)) / 1000);
    
    const intervals = [
        { label: '年', seconds: 31536000 },
        { label: '月', seconds: 2592000 },
        { label: '天', seconds: 86400 },
        { label: '小时', seconds: 3600 },
        { label: '分钟', seconds: 60 },
    ];
    
    for (const interval of intervals) {
        const count = Math.floor(seconds / interval.seconds);
        if (count >= 1) {
            return `${count}${interval.label}前`;
        }
    }
    
    return '刚刚';
}

// 复制到剪贴板
function copyToClipboard(text) {
    navigator.clipboard.writeText(text).then(() => {
        showToast('已复制到剪贴板', 'success');
    }).catch(() => {
        showToast('复制失败，请手动复制', 'error');
    });
}

// 分享功能
function shareToWeibo(title, url) {
    const shareUrl = `https://service.weibo.com/share/share.php?url=${encodeURIComponent(url)}&title=${encodeURIComponent(title)}`;
    window.open(shareUrl, '_blank', 'width=600,height=400');
}

function shareToQQ(title, url) {
    const shareUrl = `https://connect.qq.com/widget/shareqq/index.html?url=${encodeURIComponent(url)}&title=${encodeURIComponent(title)}`;
    window.open(shareUrl, '_blank', 'width=600,height=400');
}

// 防抖函数
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// 节流函数
function throttle(func, limit) {
    let inThrottle;
    return function(...args) {
        if (!inThrottle) {
            func.apply(this, args);
            inThrottle = true;
            setTimeout(() => inThrottle = false, limit);
        }
    };
}
