from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.contrib.auth.decorators import login_required # <--- BẮT BUỘC IMPORT DÒNG NÀY

# Import các Model và Form cần thiết
from .models import Product, Category, Review, Wishlist
from .forms import ReviewForm 
from cart.forms import CartAddProductForm  
from orders.models import OrderItem 

def product_list(request):
    # Lấy toàn bộ sản phẩm và danh mục đang hoạt động
    products = Product.objects.filter(is_active=True).select_related('category').prefetch_related('images')
    categories = Category.objects.filter(is_active=True)

    # LẤY CÁC THÔNG SỐ TỪ TRÌNH DUYỆT (GET REQUEST)
    category_slug = request.GET.get('category')
    search_query = request.GET.get('q')
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')
    sort_by = request.GET.get('sort')

    # 1. LỌC THEO DANH MỤC
    if category_slug:
        products = products.filter(category__slug=category_slug)

    # 2. TÌM KIẾM THEO TỪ KHÓA
    if search_query:
        products = products.filter(
            Q(name__icontains=search_query) | Q(description__icontains=search_query)
        )

    # 3. LỌC THEO KHOẢNG GIÁ
    if min_price:
        products = products.filter(base_price__gte=min_price)
    if max_price:
        products = products.filter(base_price__lte=max_price)

    # 4. SẮP XẾP SẢN PHẨM
    if sort_by == 'price_asc':
        products = products.order_by('base_price')
    elif sort_by == 'price_desc':
        products = products.order_by('-base_price')
    else:
        products = products.order_by('-created_at')

    # PHÂN TRANG (12 sản phẩm/trang)
    paginator = Paginator(products, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'categories': categories,
        'current_category': category_slug,
        'search_query': search_query,
        'min_price': min_price,
        'max_price': max_price,
        'sort_by': sort_by,
    }
    return render(request, 'products/product_list.html', context)


def product_detail(request, slug):
    # 1. LẤY DATA CƠ BẢN ĐỂ HIỂN THỊ GIAO DIỆN
    product = get_object_or_404(Product, slug=slug, is_active=True)
    variants = product.variants.all()
    reviews = product.reviews.all()
    
    # Lấy 4 sản phẩm cùng danh mục
    related_products = Product.objects.filter(category=product.category, is_active=True).exclude(id=product.id)[:4]
    
    # Khởi tạo form Thêm vào giỏ hàng
    cart_product_form = CartAddProductForm()

    # 2. KIỂM TRA QUYỀN VÀ TRẠNG THÁI (Đã mua chưa? Đã thả tim chưa?)
    has_purchased = False
    is_in_wishlist = False # <--- BIẾN KIỂM TRA TRÁI TIM NẰM Ở ĐÂY
    
    if request.user.is_authenticated:
        has_purchased = OrderItem.objects.filter(
            order__user=request.user, 
            variant__product=product
        ).exists()
        
        is_in_wishlist = Wishlist.objects.filter(user=request.user, product=product).exists()

    # 3. XỬ LÝ FORM ĐÁNH GIÁ
    if request.method == 'POST':
        if not request.user.is_authenticated:
            messages.error(request, 'Bạn cần đăng nhập để đánh giá sản phẩm.')
            return redirect('accounts:login')
            
        if not has_purchased:
            messages.error(request, 'Bạn phải mua và trải nghiệm sản phẩm này thì mới có thể viết đánh giá!')
            return redirect('products:detail', slug=product.slug)
            
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.product = product
            review.user = request.user
            review.save()
            messages.success(request, 'Cảm ơn bạn đã đánh giá sản phẩm!')
            return redirect('products:detail', slug=product.slug)
    else:
        form = ReviewForm()

    # 4. GỬI TẤT CẢ DATA RA NGOÀI HTML
    context = {
        'product': product,
        'variants': variants,
        'reviews': reviews,
        'related_products': related_products,
        'cart_product_form': cart_product_form,
        'review_form': form,
        'has_purchased': has_purchased,
        'is_in_wishlist': is_in_wishlist, # <--- TRUYỀN BIẾN NÀY RA NGOÀI GIAO DIỆN
    }
    return render(request, 'products/product_detail.html', context)


@login_required
def toggle_wishlist(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    wishlist_item, created = Wishlist.objects.get_or_create(user=request.user, product=product)
    
    if not created:
        wishlist_item.delete()
        messages.info(request, f"Đã xóa {product.name} khỏi danh sách yêu thích.")
    else:
        messages.success(request, f"Đã thêm {product.name} vào danh sách yêu thích.")
        
    return redirect(request.META.get('HTTP_REFERER', 'products:list'))

@login_required
def wishlist_view(request):
    # Lấy toàn bộ sản phẩm mà user này đã thả tim, sắp xếp mới nhất lên đầu
    wishlist_items = request.user.wishlist.select_related('product').all().order_by('-created_at')
    
    return render(request, 'products/wishlist.html', {'wishlist_items': wishlist_items})