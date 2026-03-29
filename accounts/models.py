from django.contrib.auth.models import AbstractUser
from django.db import models
from django.conf import settings

class CustomUser(AbstractUser):
    # Theo yêu cầu: Khách đăng ký mặc định là người mua
    is_buyer = models.BooleanField(default=True)
    # Cờ để kiểm tra user có bị Admin khóa hay không
    is_locked = models.BooleanField(default=False)
    
    def __str__(self):
        return self.username

class Profile(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name='profile')
    avatar = models.ImageField(upload_to='avatars/', null=True, blank=True)
    cover_image = models.ImageField(upload_to='covers/', null=True, blank=True)
    phone = models.CharField(max_length=15, blank=True, null=True)
    dob = models.DateField(null=True, blank=True)
    address = models.CharField(max_length=255, blank=True, null=True)

    def __str__(self):
        return f"Hồ sơ của {self.user.username}"
    
    
class Address(models.Model):
    ADDRESS_TYPE = (('home', 'Nhà riêng'), ('office', 'Văn phòng'))
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    full_name = models.CharField(max_length=100)
    phone = models.CharField(max_length=15)
    city = models.CharField(max_length=100)
    district = models.CharField(max_length=100)
    ward = models.CharField(max_length=100)
    detail_address = models.CharField(max_length=255)
    address_type = models.CharField(max_length=10, choices=ADDRESS_TYPE, default='home')
    is_default = models.BooleanField(default=False)

    def save(self, *args, **kwargs):
        if self.is_default:
            # Nếu địa chỉ này là mặc định, bỏ mặc định các địa chỉ khác của user
            Address.objects.filter(user=self.user).update(is_default=False)
        super().save(*args, **kwargs)