from django.db import models
from stores.models import Store
from django.conf import settings

# 1. CATEGORY (Dùng cho quan hệ ForeignKey phía dưới)
class Category(models.Model):
    name = models.CharField(max_length=255)
    slug = models.SlugField(unique=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name

# 2. PRODUCT (Sắp xếp lên trên để các class con như Variant, Image nhìn thấy nó)
class Product(models.Model):
    # Danh sách thương hiệu cố định để Admin chọn (Dropdown)
    BRAND_CHOICES = [
        ('Apple', 'Apple'),
        ('Samsung', 'Samsung'),
        ('Xiaomi', 'Xiaomi'),
        ('Oppo', 'Oppo'),
        ('Asus', 'Asus'),
        ('Dell', 'Dell'),
        ('HP', 'HP'),
        ('Sony', 'Sony'),
        ('Khác', 'Khác'),
    ]

    store = models.ForeignKey(Store, on_delete=models.CASCADE, related_name='products')
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, related_name='products')
    name = models.CharField(max_length=255)
    slug = models.SlugField(unique=True)
    
    # Đã sửa thành choices để Admin chọn thay vì nhập tay
    brand = models.CharField(max_length=100, choices=BRAND_CHOICES, default='Apple') 
    
    description = models.TextField()
    base_price = models.DecimalField(max_digits=12, decimal_places=2) # Giá gốc
    
    # Các trường bổ sung theo yêu cầu thực tế
    is_active = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False, verbose_name="Sản phẩm nổi bật")
    is_hot_sale = models.BooleanField(default=False, verbose_name="Sản phẩm Hot Sale")
    
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

# 3. CÁC CLASS PHỤ THUỘC (Đặt dưới Product)
class ProductVariant(models.Model):
    """Biến thể sản phẩm: Quản lý Tồn kho và Giá cộng thêm"""
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='variants')
    sku = models.CharField(max_length=50, unique=True, blank=True) # Có thể để trống để code tự tạo SKU
    color = models.CharField(max_length=50, blank=True)
    ram_storage = models.CharField(max_length=50, blank=True)
    price_modifier = models.DecimalField(max_digits=10, decimal_places=2, default=0) 
    stock = models.PositiveIntegerField(default=0) 

    def __str__(self):
        return f"{self.product.name} - {self.color} - {self.ram_storage}"

class ProductImage(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='products/')
    is_thumbnail = models.BooleanField(default=False) 

    def __str__(self):
        return f"Image for {self.product.name}"

class Review(models.Model):
    product = models.ForeignKey(Product, related_name='reviews', on_delete=models.CASCADE)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    rating = models.IntegerField(default=5)
    comment = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} - {self.product.name} - {self.rating} Sao"

class Wishlist(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='wishlist')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='favored_by')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'product')