from django.db import models
from orders.models import Order

class Payment(models.Model):
    METHOD_CHOICES = (
        ('cod', 'Thanh toán khi nhận hàng (COD)'),
        ('qr', 'Chuyển khoản mã QR'),
    )
    STATUS_CHOICES = (
        ('unpaid', 'Chưa thanh toán'),
        ('pending', 'Chờ xác nhận'),
        ('paid', 'Đã thanh toán'),
        ('failed', 'Thất bại'),
    )
    
    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name='payment')
    method = models.CharField(max_length=20, choices=METHOD_CHOICES, default='cod')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='unpaid')
    transaction_id = models.CharField(max_length=100, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Payment for {self.order.order_code}"