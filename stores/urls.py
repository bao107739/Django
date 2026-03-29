from django.urls import path
from . import views

# Dòng này quyết định việc Django có tìm thấy 'stores:list' hay không
app_name = 'stores'

urlpatterns = [
    path('', views.store_list, name='list'),
]