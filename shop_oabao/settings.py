"""
Django settings for shop_oabao project.
"""

from pathlib import Path
import os
from dotenv import load_dotenv

# Yêu cầu Django đọc file .env
load_dotenv()

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent


# Quick-start development settings - unsuitable for production
# SECURITY WARNING: keep the secret key used in production secret!
# Rút SECRET_KEY từ két sắt (.env) ra
SECRET_KEY = os.getenv('SECRET_KEY', 'khoa-du-phong-tam-thoi')

# SECURITY WARNING: don't run with debug turned on in production!
# Rút trạng thái DEBUG từ két sắt
DEBUG = os.getenv('DEBUG', 'True') == 'True'

# Mở cửa cho mọi tên miền (Tạm thời để test localhost)
ALLOWED_HOSTS = ['*']


# Application definition
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    
    'django.contrib.humanize', # <--- THÊM DÒNG NÀY ĐỂ ĐỊNH DẠNG TIỀN
    
    # custom apps
    'core',
    'accounts',
    'stores',
    'products',
    'cart',
    'orders',
    'payments',
    'dashboard',
]

# QUAN TRỌNG: Ghi đè User model mặc định
AUTH_USER_MODEL = 'accounts.CustomUser'

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'shop_oabao.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'shop_oabao.wsgi.application'


# Database
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'shop_oabao',
        'USER': 'root',
        'PASSWORD': '', # Điền mật khẩu DB của bạn
        'HOST': '127.0.0.1',
        'PORT': '3306',
    }
}

# Password validation
AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]


# Internationalization
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_L10N = True
USE_TZ = True


# Static files (CSS, JavaScript, Images)
STATIC_URL = '/static/'
STATICFILES_DIRS = [BASE_DIR / 'static']
MEDIA_URL = '/media/'  # Thêm dấu / ở đầu để đường dẫn tuyệt đối
MEDIA_ROOT = BASE_DIR / 'media'

# Chuyển hướng sau khi đăng nhập/đăng xuất
LOGIN_REDIRECT_URL = '/'
LOGOUT_REDIRECT_URL = '/accounts/login/'
LOGIN_URL = '/accounts/login/'


# CẤU HÌNH BỘ NHỚ ĐỆM (CACHE)
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.locmem.LocMemCache',
        'LOCATION': 'unique-snowflake',
    }
}

# Default primary key field type
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# ==========================================
# CẤU HÌNH THANH TOÁN (LẤY TỪ FILE .env)
# ==========================================
VIETQR_ACCOUNT = os.getenv('VIETQR_ACCOUNT')
VIETQR_ACCOUNT_NAME = os.getenv('VIETQR_ACCOUNT_NAME')