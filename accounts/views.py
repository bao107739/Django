from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages
from .forms import CustomUserCreationForm
from .models import Profile
from .forms import ProfileUpdateForm
from django.contrib.auth.decorators import login_required

def register_view(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Tự động tạo Profile rỗng khi user được tạo
            Profile.objects.create(user=user)
            messages.success(request, 'Đăng ký thành công! Vui lòng đăng nhập.')
            return redirect('accounts:login')
    else:
        form = CustomUserCreationForm()
    return render(request, 'accounts/register.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                if user.is_locked:
                    messages.error(request, 'Tài khoản của bạn đã bị khóa bởi Admin.')
                    return render(request, 'accounts/login.html', {'form': form})
                
                login(request, user)
                # Phân luồng: Nếu là Admin/Staff thì chuyển qua Dashboard, Khách thì về Trang chủ
                if user.is_staff or user.is_superuser:
                    return redirect('dashboard:index') # Sẽ code app dashboard sau
                return redirect('core:index')
        else:
            messages.error(request, 'Tên đăng nhập hoặc mật khẩu không đúng.')
    else:
        form = AuthenticationForm()
    return render(request, 'accounts/login.html', {'form': form})

def logout_view(request):
    logout(request)
    messages.info(request, 'Bạn đã đăng xuất thành công.')
    return redirect('accounts:login')


@login_required(login_url='/accounts/login/')
def profile_view(request):
    # Lấy profile của user đang đăng nhập (hoặc tự tạo nếu chưa có nhờ signals)
    profile = getattr(request.user, 'profile', None) 
    
    if request.method == 'POST':
        # Bắt buộc phải có request.FILES để xử lý ảnh Avatar
        form = ProfileUpdateForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Hồ sơ cá nhân của bạn đã được cập nhật thành công!')
            return redirect('accounts:profile')
        else:
            messages.error(request, 'Vui lòng kiểm tra lại thông tin nhập vào.')
    else:
        # Load thông tin cũ vào form khi user mới vào trang
        form = ProfileUpdateForm(instance=profile)

    context = {
        'form': form,
        'title': 'Hồ sơ cá nhân'
    }
    return render(request, 'accounts/profile.html', context)