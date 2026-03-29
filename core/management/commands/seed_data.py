import random
from django.core.management.base import BaseCommand
from django.utils.text import slugify
from accounts.models import CustomUser, Profile
from stores.models import Store
from products.models import Category, Product, ProductVariant

class Command(BaseCommand):
    help = 'Tự động tạo dữ liệu mẫu (Seed Data) cho hệ thống ShopOaBao'

    def handle(self, *args, **kwargs):
        self.stdout.write("Bắt đầu khởi tạo dữ liệu mẫu...")

        # ==========================================
        # 1. TẠO TÀI KHOẢN ADMIN & NGƯỜI MUA
        # ==========================================
        admin_user, created = CustomUser.objects.get_or_create(username='admin', email='admin@shopoabao.com')
        if created:
            admin_user.set_password('123456')
            admin_user.is_staff = True
            admin_user.is_superuser = True
            admin_user.is_buyer = False
            admin_user.save()
            Profile.objects.get_or_create(user=admin_user)
            self.stdout.write(" Đã tạo tài khoản Admin (user: admin, pass: 123456)")

        buyer_user, created = CustomUser.objects.get_or_create(username='khachhang', email='khach@gmail.com')
        if created:
            buyer_user.set_password('123456')
            buyer_user.is_buyer = True
            buyer_user.save()
            Profile.objects.get_or_create(user=buyer_user)
            self.stdout.write(" Đã tạo tài khoản Người mua (user: khachhang, pass: 123456)")

        # ==========================================
        # 2. TẠO CỬA HÀNG (DO ADMIN QUẢN LÝ)
        # ==========================================
        store, created = Store.objects.get_or_create(
            name='ShopOaBao Official', 
            owner=admin_user
        )
        if created:
            store.is_active = True
            store.description = 'Cửa hàng phân phối đồ công nghệ chính hãng cao cấp.'
            store.save()
            self.stdout.write(" Đã tạo Cửa hàng: ShopOaBao Official")

        # ==========================================
        # 3. TẠO DANH MỤC SẢN PHẨM
        # ==========================================
        categories = ['Điện thoại di động', 'Laptop & MacBook', 'Phụ kiện công nghệ', 'Đồng hồ thông minh']
        cat_objects = {}
        for cat_name in categories:
            cat, created = Category.objects.get_or_create(
                name=cat_name, 
                slug=slugify(cat_name)
            )
            cat_objects[cat_name] = cat
        self.stdout.write(" Đã tạo các Danh mục sản phẩm")

        # ==========================================
        # 4. TẠO SẢN PHẨM & BIẾN THỂ (VARIANTS)
        # ==========================================
        products_data = [
            {
                'name': 'iPhone 15 Pro Max',
                'brand': 'Apple',
                'category': cat_objects['Điện thoại di động'],
                'base_price': 28990000,
                'description': 'Smartphone cao cấp nhất của Apple với khung Titanium siêu nhẹ.',
                'variants': [
                    {'color': 'Titan Tự nhiên', 'ram': '256GB', 'price_mod': 0, 'stock': 50},
                    {'color': 'Titan Đen', 'ram': '512GB', 'price_mod': 6000000, 'stock': 20},
                ]
            },
            {
                'name': 'Samsung Galaxy S24 Ultra',
                'brand': 'Samsung',
                'category': cat_objects['Điện thoại di động'],
                'base_price': 25500000,
                'description': 'Điện thoại AI đỉnh cao từ Samsung, tích hợp bút S-Pen.',
                'variants': [
                    {'color': 'Xám Titan', 'ram': '12GB - 256GB', 'price_mod': 0, 'stock': 35},
                    {'color': 'Đen Titan', 'ram': '12GB - 512GB', 'price_mod': 4000000, 'stock': 15},
                ]
            },
            {
                'name': 'MacBook Air M3',
                'brand': 'Apple',
                'category': cat_objects['Laptop & MacBook'],
                'base_price': 27500000,
                'description': 'Laptop mỏng nhẹ, pin trâu với sức mạnh từ chip Apple M3 thế hệ mới.',
                'variants': [
                    {'color': 'Midnight', 'ram': '8GB - 256GB', 'price_mod': 0, 'stock': 10},
                    {'color': 'Starlight', 'ram': '16GB - 512GB', 'price_mod': 5000000, 'stock': 5},
                ]
            },
            {
                'name': 'Tai nghe AirPods Pro 2',
                'brand': 'Apple',
                'category': cat_objects['Phụ kiện công nghệ'],
                'base_price': 5800000,
                'description': 'Tai nghe chống ồn chủ động xuất sắc nhất.',
                'variants': [
                    {'color': 'Trắng', 'ram': 'Bản Type-C', 'price_mod': 0, 'stock': 100},
                ]
            }
        ]

        for p_data in products_data:
            product, created = Product.objects.get_or_create(
                slug=slugify(p_data['name']),
                defaults={
                    'name': p_data['name'],
                    'store': store,
                    'category': p_data['category'],
                    'brand': p_data['brand'],
                    'base_price': p_data['base_price'],
                    'description': p_data['description'],
                    'is_active': True,
                }
            )
            
            if created:
                for v_data in p_data['variants']:
                    ProductVariant.objects.create(
                        product=product,
                        sku=f"SKU-{slugify(p_data['name'])}-{slugify(v_data['color'])}-{slugify(v_data['ram'])}",
                        color=v_data['color'],
                        ram_storage=v_data['ram'],
                        price_modifier=v_data['price_mod'],
                        stock=v_data['stock']
                    )
        self.stdout.write(" Đã tạo Sản phẩm và Biến thể kèm Tồn kho")

        self.stdout.write(self.style.SUCCESS('\n=> HOÀN TẤT! Dữ liệu mẫu đã được nạp thành công!'))