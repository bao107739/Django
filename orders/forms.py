from django import forms
from .models import Order
from payments.models import Payment

class OrderCreateForm(forms.ModelForm):
    # Khai báo thêm trường payment_method vì nó không nằm trong model Order (nó nằm ở Payment)
    payment_method = forms.ChoiceField(
        choices=Payment.METHOD_CHOICES,
        widget=forms.RadioSelect(attrs={'class': 'form-check-input ms-1'}),
        initial='cod'
    )

    class Meta:
        model = Order
        fields = ['full_name', 'phone', 'shipping_address', 'note']
        widgets = {
            'full_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nhập họ và tên...'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nhập số điện thoại...'}),
            'shipping_address': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Số nhà, đường, phường/xã, quận/huyện, tỉnh/TP'}),
            'note': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Ví dụ: Giao giờ hành chính...'}),
        }