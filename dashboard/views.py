from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db import transaction
from django.utils.text import slugify
from django.contrib.auth.decorators import user_passes_test
from django.db.models import Sum

from stores.models import Store
from orders.models import Order
from products.models import Product, ProductImage, ProductVariant
from accounts.models import CustomUser
from .forms import ProductForm, OrderUpdateForm
from .forms import ProductVariantForm # <--- IMPORT FORM QUẢN LÝ BIẾN THỂ

from .forms import BannerForm # <--- IMPORT FORM QUẢN LÝ BANNER
from core.models import Banner # <--- IMPORT MODEL BANNER

# Hàm kiểm tra: Chỉ cho phép người dùng đã đăng nhập VÀ có quyền staff/superuser
def is_admin(user):
    return user.is_authenticated and (user.is_staff or user.is_superuser)

@user_passes_test(is_admin, login_url='/accounts/login/')
def dashboard_index(request):
    # Lấy các thống kê cơ bản hiển thị ra Dashboard
    total_orders = Order.objects.count()
    total_revenue = Order.objects.filter(status='delivered').aggregate(Sum('total_amount'))['total_amount__sum'] or 0
    total_products = Product.objects.count()
    total_customers = CustomUser.objects.filter(is_buyer=True).count()

    # Lấy 5 đơn hàng mới nhất
    recent_orders = Order.objects.order_by('-created_at')[:5]

    context = {
        'total_orders': total_orders,
        'total_revenue': total_revenue,
        'total_products': total_products,
        'total_customers': total_customers,
        'recent_orders': recent_orders,
    }
    return render(request, 'dashboard/index.html', context)


@user_passes_test(is_admin, login_url='/accounts/login/')
def product_create(request):
    # Lấy cửa hàng mặc định của Admin
    admin_store = Store.objects.filter(owner=request.user).first()

    if request.method == 'POST':
        # BẮT BUỘC có request.FILES để nhận dữ liệu ảnh từ form
        form = ProductForm(request.POST, request.FILES)
        
        if form.is_valid():
            try:
                # Dùng transaction.atomic để đảm bảo an toàn: 
                # Nếu lưu ảnh bị lỗi thì hệ thống tự động hủy việc tạo sản phẩm
                with transaction.atomic(): 
                    # 1. Lưu thông tin cơ bản của Sản phẩm
                    new_product = form.save(commit=False)
                    new_product.store = admin_store
                    new_product.slug = slugify(new_product.name) 
                    new_product.save() # Lưu chính thức vào DB để lấy ID

                    # 2. Xử lý lưu nhiều Hình ảnh
                    # Lấy danh sách file từ thẻ input có name="images_field"
                    files = request.FILES.getlist('images_field')
                    for f in files:
                        ProductImage.objects.create(product=new_product, image=f)
                
                messages.success(request, f'Đã thêm thành công sản phẩm: {new_product.name} và {len(files)} hình ảnh!')
                return redirect('dashboard:index') # Tạm thời về trang chủ dashboard
                
            except Exception as e:
                messages.error(request, f"Lỗi trong quá trình lưu dữ liệu: {str(e)}")
        else:
            messages.error(request, 'Vui lòng kiểm tra lại các trường bị lỗi bên dưới.')
    else:
        # Nếu là GET request, hiển thị form trống
        form = ProductForm()

    context = {
        'form': form,
        'title': 'Thêm Sản phẩm mới'
    }
    return render(request, 'dashboard/product_form.html', context)


@user_passes_test(is_admin, login_url='/accounts/login/')
def order_list(request):
    # Lấy toàn bộ đơn hàng, sắp xếp mới nhất lên đầu
    orders = Order.objects.select_related('user', 'payment').order_by('-created_at')
    
    
    return render(request, 'dashboard/order_list.html', {'orders': orders})


@user_passes_test(is_admin, login_url='/accounts/login/')
def order_update(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    
    if request.method == 'POST':
        form = OrderUpdateForm(request.POST, instance=order) # Truyền instance để update dữ liệu cũ
        if form.is_valid():
            form.save()
            messages.success(request, f'Đã cập nhật trạng thái đơn hàng {order.order_code}!')
            return redirect('dashboard:order_list')
    else:
        form = OrderUpdateForm(instance=order)

    context = {
        'form': form,
        'order': order
    }
    return render(request, 'dashboard/order_update.html', context)


# Bổ sung hàm này vào cuối file dashboard/views.py

@user_passes_test(is_admin, login_url='/accounts/login/')
def product_list(request):
    # Lấy toàn bộ sản phẩm trong hệ thống, sắp xếp mới nhất lên đầu
    products = Product.objects.all().order_by('-created_at')
    
    context = {
        'products': products,
        'title': 'Quản lý Sản phẩm'
    }
    return render(request, 'dashboard/product_list.html', context)

# ... (các hàm cũ giữ nguyên)

@user_passes_test(is_admin, login_url='/accounts/login/')
def product_update(request, pk):
    product = get_object_or_404(Product, pk=pk)
    
    if request.method == 'POST':
        # Truyền instance=product để form hiện dữ liệu cũ và ghi đè lên nó
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, f'Đã cập nhật thành công sản phẩm: {product.name}')
            return redirect('dashboard:product_list')
    else:
        form = ProductForm(instance=product)

    context = {
        'form': form,
        'title': f'Sửa Sản phẩm: {product.name}',
        'product': product # Truyền thêm product để HTML biết là đang ở chế độ Sửa
    }
    # Tái sử dụng lại chính form thêm mới lúc nãy!
    return render(request, 'dashboard/product_form.html', context)


@user_passes_test(is_admin, login_url='/accounts/login/')
def product_delete(request, pk):
    product = get_object_or_404(Product, pk=pk)
    
    if request.method == 'POST':
        product_name = product.name
        product.delete()
        messages.success(request, f'Đã xóa vĩnh viễn sản phẩm: {product_name}')
        return redirect('dashboard:product_list')
        
    return render(request, 'dashboard/product_confirm_delete.html', {'product': product})


@user_passes_test(is_admin, login_url='/accounts/login/')
def product_variants(request, pk):
    # Lấy sản phẩm hiện tại
    product = get_object_or_404(Product, pk=pk)
    # Lấy các biến thể của sản phẩm này
    variants = product.variants.all().order_by('-id')

    if request.method == 'POST':
        form = ProductVariantForm(request.POST)
        if form.is_valid():
            new_variant = form.save(commit=False)
            new_variant.product = product # Gắn biến thể này vào đúng sản phẩm
            new_variant.save()
            messages.success(request, f'Đã thêm biến thể mới cho {product.name}!')
            return redirect('dashboard:product_variants', pk=product.id)
    else:
        form = ProductVariantForm()

    context = {
        'product': product,
        'variants': variants,
        'form': form,
    }
    return render(request, 'dashboard/product_variants.html', context)

def variant_delete(request, variant_id):
    # Tìm biến thể cần xóa
    variant = get_object_or_404(ProductVariant, id=variant_id)
    # Lưu lại ID của sản phẩm gốc để lát nữa quay về đúng trang
    product_id = variant.product.id 
    
    # Thực hiện xóa
    variant.delete()
    messages.success(request, 'Đã xóa biến thể thành công!')
    
    # Trở lại trang danh sách biến thể của chính sản phẩm đó
    return redirect('dashboard:product_variants', pk=product_id)

# View hiển thị danh sách Banner
def banner_list(request):
    banners = Banner.objects.all().order_by('-created_at')
    return render(request, 'dashboard/banner_list.html', {'banners': banners})

# View thêm Banner mới
def banner_add(request):
    if request.method == 'POST':
        form = BannerForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "Thêm Banner thành công!")
            return redirect('dashboard:banner_list')
    else:
        form = BannerForm()
    return render(request, 'dashboard/banner_form.html', {'form': form, 'title': 'Thêm Banner mới'})