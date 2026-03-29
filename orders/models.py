import uuid
from django.db import models
from accounts.models import CustomUser
from products.models import ProductVariant
from django.core.validators import MinValueValidator, MaxValueValidator
class Order(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Chờ xác nhận'),
        ('confirmed', 'Đã xác nhận'),
        ('shipping', 'Đang giao'),
        ('delivered', 'Đã giao'),
        ('cancelled', 'Đã hủy'),
    )
    
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='orders')
    order_code = models.CharField(max_length=50, unique=True, blank=True)
    
    # Thông tin giao hàng lưu cứng vào đơn hàng để tránh việc user đổi Profile làm sai lệch lịch sử
    full_name = models.CharField(max_length=100)
    phone = models.CharField(max_length=15)
    shipping_address = models.TextField()
    note = models.TextField(blank=True, null=True)
    
    total_amount = models.DecimalField(max_digits=12, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        # Tự động tạo mã đơn hàng duy nhất nếu chưa có
        if not self.order_code:
            self.order_code = f"OABAO-{uuid.uuid4().hex[:8].upper()}"
        super().save(*args, **kwargs)

    def __str__(self):
        return self.order_code

class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    variant = models.ForeignKey(ProductVariant, on_delete=models.SET_NULL, null=True)
    # Lưu cứng thông tin sản phẩm lúc mua (phòng khi giá SP thay đổi sau này)
    product_name = models.CharField(max_length=255)
    variant_info = models.CharField(max_length=255) # VD: Đen - 256GB
    price = models.DecimalField(max_digits=12, decimal_places=2) 
    quantity = models.PositiveIntegerField()

    def __str__(self):
        return f"{self.quantity} x {self.product_name}"
    
    
class Coupon(models.Model):
    code = models.CharField(max_length=50, unique=True, verbose_name="Mã giảm giá")
    discount_percent = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(100)], verbose_name="Phần trăm giảm (%)")
    valid_from = models.DateTimeField(verbose_name="Có hiệu lực từ")
    valid_to = models.DateTimeField(verbose_name="Hết hạn lúc")
    is_active = models.BooleanField(default=True, verbose_name="Đang kích hoạt")

    def __str__(self):
        return self.code