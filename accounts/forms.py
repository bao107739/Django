from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import CustomUser
from .models import Profile
from django.core.validators import RegexValidator

class CustomUserCreationForm(UserCreationForm):
    email = forms.EmailField(required=True, help_text='Bắt buộc nhập email để nhận thông báo.')

    class Meta(UserCreationForm.Meta):
        model = CustomUser
        fields = ('username', 'email')

    def save(self, commit=True):
        user = super().save(commit=False)
        user.is_buyer = True # Cứng hóa quy tắc đăng ký mới luôn là người mua
        if commit:
            user.save()
        return user
    
class ProfileUpdateForm(forms.ModelForm):
    # Áp dụng RegexValidator chuẩn Việt Nam cho số điện thoại (Task 4)
    phone_regex = RegexValidator(
        regex=r'^(\+84|0)\d{9,10}$',
        message='Số điện thoại không hợp lệ. Vui lòng nhập định dạng Việt Nam (VD: 0912345678).'
    )
    phone = forms.CharField(validators=[phone_regex], required=False, label="Số điện thoại")

    class Meta:
        model = Profile
        fields = ['avatar', 'phone', 'dob', 'address']
        labels = {
            'avatar': 'Ảnh đại diện',
            'dob': 'Ngày sinh',
            'address': 'Địa chỉ giao hàng mặc định',
        }
        widgets = {
            'avatar': forms.FileInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'VD: 09... ghép với đầu số'}),
            'dob': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Nhập số nhà, tên đường, phường/xã...'}),
        }