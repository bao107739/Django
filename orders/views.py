# Cập nhật lại phần đầu của file orders/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from cart.models import Cart, CartItem
from .models import Order, OrderItem
from payments.models import Payment
from .forms import OrderCreateForm # <--- IMPORT FORM VỪA TẠO
from django.core.paginator import Paginator
from django.utils import timezone
from .models import Coupon
from django.views.decorators.http import require_POST

@login_required(login_url='/accounts/login/')
def checkout(request):
    cart, _ = Cart.objects.get_or_create(user=request.user)
    
    if cart.items.count() == 0:
        messages.warning(request, "Giỏ hàng của bạn đang trống.")
        return redirect('cart:detail')

    if request.method == 'POST':
        form = OrderCreateForm(request.POST) # Truyền dữ liệu vào Form
        if form.is_valid(): # Django tự động kiểm tra lỗi (VD: thiếu field, sai định dạng)
            try:
                with transaction.atomic():
                    # 1. Lưu Order (nhưng chưa commit vào DB để điền nốt dữ liệu)
                    order = form.save(commit=False)
                    order.user = request.user
                    order.total_amount = cart.total_cart_price
                    order.save() # Lưu chính thức

                    # 2. Tạo Order Items & Trừ Tồn Kho
                    for item in cart.items.all():
                        if item.quantity > item.variant.stock:
                            raise ValueError(f"Sản phẩm {item.variant.product.name} không đủ số lượng trong kho.")
                        
                        item.variant.stock -= item.quantity
                        item.variant.save()

                        unit_price = item.variant.product.base_price + item.variant.price_modifier
                        OrderItem.objects.create(
                            order=order,
                            variant=item.variant,
                            product_name=item.variant.product.name,
                            variant_info=f"{item.variant.color} - {item.variant.ram_storage}",
                            price=unit_price,
                            quantity=item.quantity
                        )

                    # 3. Tạo Payment (Lấy dữ liệu từ field phụ trong Form)
                    payment_method = form.cleaned_data['payment_method']
                    Payment.objects.create(
                        order=order,
                        method=payment_method,
                        status='unpaid' if payment_method == 'cod' else 'pending'
                    )

                    # 4. Xóa Giỏ hàng & Chuyển hướng
                    cart.items.all().delete()
                    messages.success(request, f"Đặt hàng thành công! Mã đơn: {order.order_code}")
                    return redirect('orders:success', order_id=order.id)

            except ValueError as e:
                messages.error(request, str(e))
                return redirect('cart:detail')
            except Exception as e:
                messages.error(request, f"LỖI HỆ THỐNG: {str(e)}")
                return redirect('orders:checkout')
        else:
            messages.error(request, "Vui lòng kiểm tra lại thông tin nhập vào.")
    else:
        # Nếu là GET request, tự động điền sẵn thông tin Profile của User vào Form
        initial_data = {
            'full_name': request.user.profile.user.get_full_name() or request.user.username,
            'phone': request.user.profile.phone,
            'shipping_address': request.user.profile.address,
        }
        form = OrderCreateForm(initial=initial_data)

    return render(request, 'orders/checkout.html', {'cart': cart, 'form': form})


# Dán đoạn này vào cuối file orders/views.py

@login_required(login_url='/accounts/login/')
def order_success(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, 'orders/success.html', {'order': order})

@login_required(login_url='/accounts/login/')
def customer_order_list(request):
    # Chỉ lấy các đơn hàng thuộc về user đang đăng nhập
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    
    # Phân trang (10 đơn hàng / 1 trang)
    paginator = Paginator(orders, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'orders/my_orders.html', {'page_obj': page_obj})

@login_required(login_url='/accounts/login/')
def customer_order_detail(request, order_id):
    # Chỉ cho phép xem chi tiết nếu đơn hàng đó là của user này
    order = get_object_or_404(Order, id=order_id, user=request.user)
    
    return render(request, 'orders/my_order_detail.html', {'order': order})


@require_POST
def apply_coupon(request):
    code = request.POST.get('coupon_code')
    now = timezone.now()
    try:
        # Tìm mã hợp lệ và còn hạn
        coupon = Coupon.objects.get(code__iexact=code, valid_from__lte=now, valid_to__gte=now, is_active=True)
        request.session['coupon_id'] = coupon.id
        messages.success(request, f'Áp dụng mã {code} thành công! Giảm {coupon.discount_percent}%.')
    except Coupon.DoesNotExist:
        request.session['coupon_id'] = None
        messages.error(request, 'Mã giảm giá không hợp lệ hoặc đã hết hạn.')
    
    # Trở lại trang giỏ hàng
    return redirect('cart:detail')


@login_required
def reorder(request, order_id):
    old_order = get_object_or_404(Order, id=order_id, user=request.user)
    cart = request.user.cart # Giả định user đã có 1 cart gắn liền
    
    reorder_count = 0
    for item in old_order.items.all():
        # Kiểm tra xem sản phẩm/biến thể đó còn hàng không
        if item.variant and item.variant.stock > 0:
            # Thêm vào giỏ hàng (Sử dụng logic của app Cart)
            CartItem.objects.create(
                cart=cart, 
                variant=item.variant, 
                quantity=item.quantity
            )
            reorder_count += 1
            
    if reorder_count > 0:
        messages.success(request, f"Đã thêm {reorder_count} sản phẩm từ đơn cũ vào giỏ hàng.")
    else:
        messages.error(request, "Sản phẩm trong đơn cũ đã hết hàng hoặc không còn tồn tại.")
        
    return redirect('cart:detail')