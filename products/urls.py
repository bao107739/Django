from django.urls import path
from . import views

app_name = 'products'

urlpatterns = [
    path('', views.product_list, name='list'),
    
    # ĐƯA WISHLIST LÊN TRƯỚC SLUG
    path('wishlist/', views.wishlist_view, name='wishlist'), 
    path('wishlist/toggle/<int:product_id>/', views.toggle_wishlist, name='toggle_wishlist'),
    
    # ĐƯA SLUG XUỐNG DƯỚI CÙNG
    path('<slug:slug>/', views.product_detail, name='detail'),
]