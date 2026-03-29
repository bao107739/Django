# 🚀 QUICK ACTION PLAN - TOP 10 ĐIỀU CẦN FIX ĐỀU TIÊN

## Mục tiêu: Hoàn thiện hệ thống trong 3 tuần với 10 task quan trọng nhất

---

## 📋 TOP 10 PRIORITY TASKS

### 1. 🔴 [CRITICAL] Tạo Profile User Page

**Problem:** `accounts/profile.html` empty - Khách không thể view/edit thông tin cá nhân
**Solution:**

- Tạo ProfileUpdateForm (name, phone, address, avatar)
- View: `/accounts/profile/` GET/POST
- Template display profile info và form
  **Time:** 2-3 hours
  **Impact:** HIGH (User experience)

---

### 2. 🔴 [CRITICAL] Implement Order History & Tracking

**Problem:** Khách không thể xem lịch sử mua hàng, chỉ admin mới thấy
**Solution:**

- View customer_order_list: `/orders/my-orders/`
- View customer_order_detail: `/orders/<id>/`
- Show order timeline (pending → confirmed → shipping → delivered)
- Option to cancel pending orders
  **Time:** 3-4 hours
  **Impact:** HIGH (Core e-commerce feature)

---

### 3. 🔴 [CRITICAL] Fix ProductVariant Admin Management

**Problem:** Dashboard không thể create/edit/delete variants (màu, RAM)
**Solution:**

- Tạo ProductVariantForm
- Views: variant_create, variant_edit, variant_delete
- Template: variant management modal hoặc separate page
- Link "Quản lý biến thể" button ở product list
  **Time:** 3-4 hours
  **Impact:** HIGH (Cannot manage inventory properly)

---

### 4. 🔴 [CRITICAL] Input Validation & Security

**Problem:** Phone, quantity, price không validate → corrupt data
**Solution:**

```python
# models.py - add validators
phone = CharField(max_length=15, validators=[RegexValidator(...)])
quantity = PositiveIntegerField(validators=[MinValueValidator(1)])
base_price = DecimalField(validators=[MinValueValidator(0)])
# forms.py - validate in forms too
```

**Time:** 2 hours
**Impact:** MEDIUM (Data integrity)

---

### 5. 🟡 [IMPORTANT] Implement Stores Page

**Problem:** Store list template không hoàn thiện, link broken
**Solution:**

- Create `stores/store_list.html` template
- Show Store ảnh, name, số sản phẩm
- Link to store detail page
- Can filter products by store
  **Time:** 2 hours
  **Impact:** MEDIUM (Feature incomplete)

---

### 6. 🟡 [IMPORTANT] Fix N+1 Query Problem

**Problem:** Mỗi product list item = nhiều query (images, variants)
**Solution:**

```python
# products/views.py
products = Product.objects.prefetch_related('images', 'variants')

# dashboard/views.py
orders = Order.objects.prefetch_related('items', 'payment')
```

**Time:** 2-3 hours  
**Impact:** HIGH (Performance, reduce queries 12→3)

---

### 7. 🟡 [IMPORTANT] Add Caching Để Load Page Nhanh

**Problem:** Mỗi request categories lại query 1 lần
**Solution:**

```python
from django.views.decorators.cache import cache_page

@cache_page(60 * 5)  # Cache 5 minutes
def product_list(request):
    ...
```

**Time:** 1.5 hours
**Impact:** MEDIUM (Performance boost, page load -50%)

---

### 8. 🟡 [IMPORTANT] Advanced Search & Filter

**Problem:** Chỉ tìm theo name, không thể filter giá, sắp xếp
**Solution:**

- Add price range filter (min - max)
- Sort by: Newest, Price (low→high), Best sellers
- Search by: Name, Brand, Description
  **Time:** 3 hours
  **Impact:** MEDIUM (UX improvement)

---

### 9. 🟡 [IMPORTANT] Security: Move Hardcoded Data

**Problem:** QR code account info, SECRET_KEY cứng hóa
**Solution:**

```python
# settings.py - add
VIETQR_ACCOUNT = os.getenv('VIETQR_ACCOUNT', '0123456789')
VIETQR_ACCOUNT_NAME = os.getenv('VIETQR_ACCOUNT_NAME', 'SHOP OA BAO')

# orders/success.html - use setting
<img src="...{{ settings.VIETQR_ACCOUNT }}...">
```

**Time:** 1.5 hours
**Impact:** MEDIUM (Security, production ready)

---

### 10. 🟢 [NICE] Add Cart Item Count Badge on Navbar

**Problem:** Khách tidak biết giỏ có mấy item không vào trang giỏ
**Solution:**

```html
<!-- base.html navbar -->
<a href="cart"
  >Giỏ hàng <span class="badge">{{ user.cart.items.count }}</span></a
>
```

**Time:** 1 hour
**Impact:** LOW (Minor UX)

---

## 📅 IMPLEMENTATION TIMELINE

### **Week 1:**

- Task 1: Profile page (2-3 hrs)
- Task 2: Order history (3-4 hrs)
- Task 3: Variant management (3-4 hrs)
- Task 4: Input validation (2 hrs)
- Task 10: Cart badge (1 hr)

### **Week 2:**

- Task 5: Stores page (2 hrs)
- Task 6: Fix N+1 queries (2-3 hrs)
- Task 7: Add caching (1.5 hrs)
- Task 9: Security hardcoded data (1.5 hrs)
- **Testing & Bug fixes (8 hrs)**

### **Week 3:**

- Task 8: Advanced search/filter (3 hrs)
- **Refine & optimize (5 hrs)**
- **Deploy to production (2 hrs)**
- **Performance testing (3 hrs)**

---

## 💻 CODE SKELETON - CÓ THỂ COPY & MODIFY

### Task 1: Profile View

```python
# accounts/views.py - ADD
from django.contrib.auth.decorators import login_required
from .forms import ProfileUpdateForm

@login_required
def profile_view(request):
    profile = request.user.profile
    if request.method == 'POST':
        form = ProfileUpdateForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated!')
            return redirect('accounts:profile')
    else:
        form = ProfileUpdateForm(instance=profile)
    return render(request, 'accounts/profile.html', {'form': form})

# accounts/urls.py - ADD
path('profile/', views.profile_view, name='profile'),
```

### Task 2: Order History View

```python
# orders/views.py - ADD
@login_required
def customer_order_list(request):
    orders = request.user.orders.all().order_by('-created_at')
    paginator = Paginator(orders, 10)
    page_obj = paginator.get_page(request.GET.get('page'))
    return render(request, 'orders/my_orders.html', {'page_obj': page_obj})

@login_required
def customer_order_detail(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, 'orders/order_detail.html', {'order': order})

# orders/urls.py - ADD
path('my-orders/', views.customer_order_list, name='my_orders'),
path('<int:order_id>/', views.customer_order_detail, name='detail'),
```

### Task 6: Fix N+1 Queries

```python
# products/views.py - CHANGE
products = Product.objects.filter(is_active=True).prefetch_related('images')
# ↓
products = Product.objects.filter(is_active=True).prefetch_related('images', 'variants')

# dashboard/views.py - CHANGE
orders = Order.objects.all().order_by('-created_at')
# ↓
orders = Order.objects.prefetch_related('items', 'payment').order_by('-created_at')
```

---

## ✅ TESTING CHECKLIST

After implementing each task:

- [ ] Access page normally
- [ ] Test with invalid inputs
- [ ] Check database queries (Django debug toolbar)
- [ ] Test on mobile view
- [ ] Check permission (unauthorized access rejected)

---

## 🔗 REFERENCE FILES

Main files to modify:

- [accounts/views.py](d:\Python2_UDA\shop_oabao\accounts\views.py)
- [accounts/forms.py](d:\Python2_UDA\shop_oabao\accounts\forms.py)
- [orders/views.py](d:\Python2_UDA\shop_oabao\orders\views.py)
- [products/views.py](d:\Python2_UDA\shop_oabao\products\views.py)
- [dashboard/views.py](d:\Python2_UDA\shop_oabao\dashboard\views.py)
- [settings.py](d:\Python2_UDA\shop_oabao\shop_oabao\settings.py)

---

**Bắt đầu từ Task #1 để hoàn thiện dần!**
