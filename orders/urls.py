from django.urls import path
from . import views

app_name = 'orders'

urlpatterns = [
    path('checkout/', views.checkout, name='checkout'),
    path('success/<int:order_id>/', views.order_success, name='success'),
    
    # --- THÊM 2 DÒNG NÀY CHO USER ---
    path('my-orders/', views.customer_order_list, name='my_orders'),
    path('my-orders/<int:order_id>/', views.customer_order_detail, name='my_order_detail'),
    
    path('apply-coupon/', views.apply_coupon, name='apply_coupon'),
]