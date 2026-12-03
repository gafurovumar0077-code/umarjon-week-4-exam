from django.urls import path
from .views import *

urlpatterns = [
    # Авторизация и профиль
    path('', home, name='home'),
    path('register/', register, name='register'),
    path('confirm_email/', confrim_email, name='confirm_email'),
    path('login/', login_user, name='login'),
    path('logout/', logout_user, name='logout'),
    path('profile/', profile, name='profile'),
    path('update_profile/', update_profile, name='update_profile'),
    path('change_password/', change_password, name='change_password'),
    
    # Личные кабинеты
    path('dashboard/', dashboard, name='dashboard'),
    path('factory/', factory_dashboard, name='factory_dashboard'),
    path('trade/', trade_dashboard, name='trade_dashboard'),

    # Материалы
    path('get_materials/', get_materials, name='get_materials'),
    path('show_material/<int:pk>/', show_material, name='show_material'),
    path('create_material/', create_material, name='create_material'),
    path('update_material/<int:pk>/', update_material, name='update_material'),
    path('delete_material/<int:pk>/', delete_material, name='delete_material'),

    # Модели мебели
    path('get_furniture/', get_furniture, name='get_furniture'),
    path('show_furniture/<int:pk>/', show_furniture, name='show_furniture'),
    path('create_furniture/', create_furniture, name='create_furniture'),
    path('update_furniture/<int:pk>/', update_furniture, name='update_furniture'),
    path('delete_furniture/<int:pk>/', delete_furniture, name='delete_furniture'),

    # Материалы для мебели
    path('add_material/<int:pk>/', add_material, name='add_material'),
    path('update_furniture_material/<int:pk>/', update_furniture_material, name='update_furniture_material'),
    path('delete_furniture_material/<int:pk>/', delete_furniture_material, name='delete_furniture_material'),

    # Производство
    path('get_furniture_sets/', get_furniture_sets, name='get_furniture_sets'),
    path('create_furniture_set/<int:pk>/', create_furniture_set, name='create_furniture_set'),
    path('show_furniture_set/<int:pk>/', show_furniture_set, name='show_furniture_set'),
    path('approve_price/<int:pk>/', approve_price, name='approve_price'),
    path('create_package/<int:pk>/', create_package, name='create_package'),

    # Отправка и приёмка
    path('create_shipment/', create_shipment, name='create_shipment'),
    path('get_shipments/', get_shipments, name='get_shipments'),
    path('show_shipment/<int:pk>/', show_shipment, name='show_shipment'),
    path('receive_package/<int:pk>/', receive_package, name='receive_package'),

    # Склад
    path('get_stock/', get_stock, name='get_stock'),

    # Поставщики
    path('get_postavshiki/', get_postavshiki, name='get_postavshiki'),
    path('create_postavshik/', create_postavshik, name='create_postavshik'),

    # Закупки материалов
    path('get_purchases/', get_purchases, name='get_purchases'),
    path('create_purchase/', create_purchase, name='create_purchase'),

    # Клиенты
    path('get_customers/', get_customers, name='get_customers'),
    path('create_customer/', create_customer, name='create_customer'),
    path('update_customer/<int:pk>/', update_customer, name='update_customer'),

    # Продажи
    path('get_sales/', get_sales, name='get_sales'),
    path('create_sale/', create_sale, name='create_sale'),
    path('show_sale/<int:pk>/', show_sale, name='show_sale'),
    path('pay_debt/<int:pk>/', pay_debt, name='pay_debt'),

    # Сотрудники
    path('get_employees/', get_employees, name='get_employees'),
    path('create_employee/', create_employee, name='create_employee'),
    path('update_employee/<int:pk>/', update_employee, name='update_employee'),
    path('delete_employee/<int:pk>/', delete_employee, name='delete_employee'),

    # Расходы
    path('get_expenses/', get_expenses, name='get_expenses'),
    path('create_expense/', create_expense, name='create_expense'),

    # Финансовые отчёты
    path('report/', report, name='report'),
    path('factory_report/', factory_report, name='factory_report'),
]