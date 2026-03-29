from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.dashboard_index, name='index'),
    
    # QUẢN LÝ SẢN PHẨM
    path('products/', views.product_list, name='product_list'),
    path('product/create/', views.product_create, name='product_create'),
    
    # 3 ĐƯỜNG DẪN MỚI CHO CỘT THAO TÁC:
    path('product/<int:pk>/update/', views.product_update, name='product_update'),
    path('product/<int:pk>/delete/', views.product_delete, name='product_delete'),
    # Tạm để link biến thể trỏ về trang danh sách, lát ta làm sau
   path('product/<int:pk>/variants/', views.product_variants, name='product_variants'),
   path('variant/<int:variant_id>/delete/', views.variant_delete, name='variant_delete'),
    
    # QUẢN LÝ ĐƠN HÀNG
    path('orders/', views.order_list, name='order_list'),
    path('orders/<int:order_id>/update/', views.order_update, name='order_update'),
    
    path('banners/', views.banner_list, name='banner_list'),
    path('banners/add/', views.banner_add, name='banner_add'),
]