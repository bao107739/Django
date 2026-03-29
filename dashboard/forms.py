from django import forms
from orders.models import Order # Nhớ import model Order ở trên cùng
from products.models import Product, ProductVariant
from core.models import Banner
class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ['name', 'brand', 'category', 'base_price', 'description', 'is_active', 'is_featured', 'is_hot_sale']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'VD: iPhone 16 Pro Max'}),
            'brand': forms.Select(attrs={'class': 'form-select'}), # Đổi thành Select
            'category': forms.Select(attrs={'class': 'form-select'}),
            'base_price': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Nhập giá gốc...'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'is_featured': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'is_hot_sale': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
        
class OrderUpdateForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['status']
        labels = {
            'status': 'Trạng thái Đơn hàng'
        }
        widgets = {
            'status': forms.Select(attrs={'class': 'form-select border-primary-custom fw-bold'})
        }
        
class ProductVariantForm(forms.ModelForm):
    class Meta:
        model = ProductVariant
        fields = ['color', 'ram_storage', 'price_modifier', 'stock']
        labels = {
            'color': 'Màu sắc',
            'ram_storage': 'Dung lượng RAM/ROM (Tùy chọn)',
            'price_modifier': 'Giá cộng thêm (VNĐ)',
            'stock': 'Số lượng Tồn kho'
        }
        widgets = {
            'color': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'VD: Trắng, Titan, Đen...'}),
            'ram_storage': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'VD: 8GB - 256GB'}),
            'price_modifier': forms.NumberInput(attrs={'class': 'form-control', 'min': '0'}),
            'stock': forms.NumberInput(attrs={'class': 'form-control', 'min': '0'}),
        }
        
        
class BannerForm(forms.ModelForm):
    class Meta:
        model = Banner
        fields = ['title', 'image', 'link', 'position', 'is_active']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'VD: Khuyến mãi iPhone 16'}),
            'image': forms.FileInput(attrs={'class': 'form-control'}),
            'link': forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'https://...'}),
            'position': forms.Select(attrs={'class': 'form-select'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }