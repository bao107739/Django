from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from orders.models import Order

@login_required(login_url='/accounts/login/')
def confirm_qr_transfer(request, order_id):
    """
    Hàm này xử lý khi khách hàng nhấn nút "Tôi đã chuyển khoản" ở trang Success.
    Trong thực tế cao cấp hơn, đây sẽ là API endpoint để Bank Webhook gọi về.
    """
    order = get_object_or_404(Order, id=order_id, user=request.user)
    payment = order.payment

    if request.method == 'POST':
        if payment.method == 'qr' and payment.status == 'pending':
            # Cập nhật ghi chú hoặc gửi email thông báo cho Admin (giả lập)
            messages.success(request, 'Hệ thống đã ghi nhận thông báo chuyển khoản của bạn! Admin sẽ kiểm tra đối soát và cập nhật trạng thái giao hàng sớm nhất.')
            
    return redirect('orders:success', order_id=order.id)