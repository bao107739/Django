from django.shortcuts import render
from django.core.cache import cache
from products.models import Category, Product
from .models import Banner # Đảm bảo bạn đã tạo model Banner trong core/models.py

def index(request):
    # --- 1. XỬ LÝ BANNER (Lấy trực tiếp để đảm bảo thay đổi là hiện ngay) ---
    large_banners = Banner.objects.filter(position='large', is_active=True).order_by('-created_at')
    small_top = Banner.objects.filter(position='small_top', is_active=True)
    small_bottom = Banner.objects.filter(position='small_bottom', is_active=True)

    # --- 2. XỬ LÝ DANH MỤC (Dùng Cache 15 phút) ---
    categories = cache.get('home_categories')
    if not categories:
        categories = Category.objects.filter(is_active=True)
        cache.set('home_categories', categories, 900)

    # --- 3. XỬ LÝ SẢN PHẨM MỚI NHẤT (Dùng Cache 15 phút) ---
    latest_products = cache.get('home_latest_products')
    if not latest_products:
        # Tối ưu N+1 với prefetch_related và giới hạn 8 sản phẩm
        latest_products = Product.objects.filter(is_active=True).prefetch_related('images').order_by('-created_at')[:8]
        cache.set('home_latest_products', latest_products, 900)

    # --- 4. XỬ LÝ SẢN PHẨM NỔI BẬT (Trường mới thêm is_featured) ---
    featured_products = Product.objects.filter(is_active=True, is_featured=True).prefetch_related('images')[:4]

    context = {
        'large_banners': large_banners,
        'small_top': small_top.first() if small_top.exists() else None,
        'small_bottom': small_bottom.first() if small_bottom.exists() else None,
        'categories': categories,
        'latest_products': latest_products,
        'featured_products': featured_products,
    }
    
    return render(request, 'core/index.html', context)