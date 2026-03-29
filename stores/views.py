from django.shortcuts import render
from .models import Store
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages
from .models import FollowStore

def store_list(request):
    # Lấy toàn bộ danh sách cửa hàng (có thể thêm filter is_active=True nếu model có)
    stores = Store.objects.all()
    
    context = {
        'stores': stores,
    }
    return render(request, 'stores/store_list.html', context)

@login_required
def toggle_follow(request, store_id):
    store = get_object_or_404(Store, id=store_id)
    follow, created = FollowStore.objects.get_or_create(user=request.user, store=store)
    
    if not created:
        follow.delete()
        messages.info(request, f"Đã bỏ theo dõi cửa hàng {store.name}.")
    else:
        messages.success(request, f"Đang theo dõi cửa hàng {store.name}!")
        
    return redirect('stores:list')