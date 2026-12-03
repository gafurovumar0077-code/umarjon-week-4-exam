
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import *


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    list_display = ['id', 'username', 'first_name', 'last_name', 'email', 'phone', 'is_active']
    search_fields = ['username', 'first_name', 'last_name', 'phone']
    list_filter = ['is_active', 'is_staff', 'groups']


@admin.register(MaterialCategory)
class MaterialCategoryAdmin(admin.ModelAdmin):
    list_display = ['id', 'name']
    search_fields = ['name']


@admin.register(Material)
class MaterialAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'category', 'length', 'width', 'thickness', 'unit', 'quantity', 'price']
    search_fields = ['name']
    list_filter = ['category']


@admin.register(FurnitureCategory)
class FurnitureCategoryAdmin(admin.ModelAdmin):
    list_display = ['id', 'name']
    search_fields = ['name']


@admin.register(FurnitureModel)
class FurnitureModelAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'category', 'color', 'packages_count', 'min_stock', 'is_external']
    search_fields = ['name', 'color']
    list_filter = ['category', 'color', 'is_external']


@admin.register(FurnitureMaterials)
class FurnitureMaterialsAdmin(admin.ModelAdmin):
    list_display = ['id', 'furniture', 'material', 'quantity']
    search_fields = ['furniture__name', 'material__name']


@admin.register(FurnitureSet)
class FurnitureSetAdmin(admin.ModelAdmin):
    list_display = ['id', 'furniture', 'number', 'material_cost', 'workers_cost', 'extrs_cost', 'uncle_profit', 'price', 'is_approvid', 'is_sold']
    search_fields = ['number', 'furniture__name']
    list_filter = ['is_approvid', 'is_sold']


@admin.register(Package)
class PackageAdmin(admin.ModelAdmin):
    list_display = ['id', 'furniture_set', 'number', 'name', 'is_received']
    search_fields = ['number', 'name']
    list_filter = ['is_received']


@admin.register(Shipment)
class ShipmentAdmin(admin.ModelAdmin):
    list_display = ['id', 'driver', 'phone', 'car_number', 'delivary_price', 'is_received', 'created_at']
    search_fields = ['driver', 'phone', 'car_number']
    list_filter = ['is_received']


@admin.register(Postavshik)
class PostavshikAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'phone', 'address']
    search_fields = ['name', 'phone']


@admin.register(Purchase)
class PurchaseAdmin(admin.ModelAdmin):
    list_display = ['id', 'postavshik', 'material', 'furniture', 'quantity', 'price', 'total_price', 'paid', 'created_at']
    search_fields = ['postavshik__name', 'material__name', 'furniture__name']


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'phone', 'address', 'is_optaviy']
    search_fields = ['name', 'phone']
    list_filter = ['is_optaviy']


@admin.register(Sale)
class SaleAdmin(admin.ModelAdmin):
    list_display = ['id', 'customer', 'furniture_set', 'price', 'paid', 'created_at']
    search_fields = ['customer__name', 'furniture_set__number']


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'phone', 'position', 'salary', 'is_active']
    search_fields = ['name', 'phone']
    list_filter = ['is_active', 'position']


@admin.register(Expense)
class ExpenseAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'price', 'department', 'created_at']
    search_fields = ['name']
    list_filter = ['department']


admin.site.site_header = 'Velora ERP'
admin.site.site_title = 'Velora ERP'
admin.site.index_title = 'Administration'
