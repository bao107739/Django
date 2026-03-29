from django.db import models
from accounts.models import CustomUser
from django.conf import settings


class Store(models.Model):
    owner = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='owned_stores')
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    logo = models.ImageField(upload_to='stores/logos/', null=True, blank=True)
    is_active = models.BooleanField(default=False) # Mặc định False, Admin duyệt mới được lên sàn
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name
    
    
class FollowStore(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='following_stores')
    store = models.ForeignKey(Store, on_delete=models.CASCADE, related_name='followers')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'store')