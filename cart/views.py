from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Cart, CartItem
from products.models import ProductVariant

# Cập nhật đầu file cart/views.py
from .forms import CartAddProductForm

@login_required(login_url='/accounts/login/')
def add_to_cart(request):
    if request.method == 'POST':
        form = CartAddProductForm(request.POST)
        if form.is_valid():
            variant_id = form.cleaned_data['variant_id']
            quantity = form.cleaned_data['quantity']

            variant = get_object_or_404(ProductVariant, id=variant_id)
            
            if quantity > variant.stock:
                messages.error(request, f'Xin lỗi, sản phẩm này chỉ còn {variant.stock} chiếc trong kho.')
                return redirect(request.META.get('HTTP_REFERER', 'core:index'))

            cart, _ = Cart.objects.get_or_create(user=request.user)
            cart_item, item_created = CartItem.objects.get_or_create(cart=cart, variant=variant)

            if not item_created:
                if cart_item.quantity + quantity > variant.stock:
                    messages.error(request, f'Tổng số lượng trong giỏ vượt quá tồn kho ({variant.stock}).')
                else:
                    cart_item.quantity += quantity
                    cart_item.save()
                    messages.success(request, 'Đã cập nhật số lượng trong giỏ hàng.')
            else:
                cart_item.quantity = quantity
                cart_item.save()
                messages.success(request, 'Đã thêm sản phẩm vào giỏ hàng thành công!')
        else:
            messages.error(request, "Dữ liệu không hợp lệ. Vui lòng không nhập sai định dạng số lượng.")
            
    return redirect(request.META.get('HTTP_REFERER', 'cart:detail'))

@login_required(login_url='/accounts/login/')
def cart_detail(request):
    cart, created = Cart.objects.get_or_create(user=request.user)
    context = {
        'cart': cart,
    }
    return render(request, 'cart/cart_detail.html', context)

@login_required(login_url='/accounts/login/')
def update_cart(request, item_id):
    if request.method == 'POST':
        cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
        action = request.POST.get('action') # 'increase' hoặc 'decrease'
        
        if action == 'increase':
            if cart_item.quantity < cart_item.variant.stock:
                cart_item.quantity += 1
                cart_item.save()
                messages.success(request, 'Đã tăng số lượng.')
            else:
                messages.error(request, 'Đã đạt giới hạn tồn kho.')
        elif action == 'decrease':
            if cart_item.quantity > 1:
                cart_item.quantity -= 1
                cart_item.save()
                messages.success(request, 'Đã giảm số lượng.')
            else:
                cart_item.delete()
                messages.info(request, 'Đã xóa sản phẩm khỏi giỏ hàng.')
                
    return redirect('cart:detail')

@login_required(login_url='/accounts/login/')
def remove_from_cart(request, item_id):
    cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    cart_item.delete()
    messages.success(request, 'Đã xóa sản phẩm khỏi giỏ hàng.')
    return redirect('cart:detail')