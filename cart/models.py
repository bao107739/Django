from django.db import models
from accounts.models import CustomUser
from products.models import ProductVariant

class Cart(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name='cart')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Giỏ hàng của {self.user.username}"

    @property
    def total_cart_price(self):
        return sum(item.total_price for item in self.items.all())

class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    # Liên kết trực tiếp với ProductVariant (Biến thể) vì khách mua màu/RAM cụ thể
    variant = models.ForeignKey(ProductVariant, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    added_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.quantity} x {self.variant}"

    @property
    def total_price(self):
        # Giá tổng = (Giá gốc sản phẩm + Giá chênh lệch của biến thể) * Số lượng
        unit_price = self.variant.product.base_price + self.variant.price_modifier
        return unit_price * self.quantity