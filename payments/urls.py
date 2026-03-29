from django.urls import path
from . import views

app_name = 'payments'

urlpatterns = [
    path('confirm-transfer/<int:order_id>/', views.confirm_qr_transfer, name='confirm_transfer'),
]