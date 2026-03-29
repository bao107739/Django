# core/models.py
from django.db import models

class Banner(models.Model):
    POSITION_CHOICES = (
        ('large', 'Banner chính (Trái - To)'),
        ('small_top', 'Banner nhỏ (Phải - Trên)'),
        ('small_bottom', 'Banner nhỏ (Phải - Dưới)'),
    )
    
    title = models.CharField(max_length=100, verbose_name="Tiêu đề")
    image = models.ImageField(upload_to='banners/', verbose_name="Hình ảnh")
    link = models.URLField(blank=True, null=True, verbose_name="Link liên kết")
    position = models.CharField(max_length=20, choices=POSITION_CHOICES, default='large')
    is_active = models.BooleanField(default=True, verbose_name="Đang hoạt động")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} - {self.get_position_display()}"