from django.urls import path
from . import views

app_name = 'core'

urlpatterns = [
    # Đường dẫn trống '' tương ứng với trang chủ
    path('', views.index, name='index'), 
]