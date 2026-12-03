from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth import update_session_auth_hash
from django.core.mail import send_mail
from django.conf import settings
from random import randint
from .models import *

# Create your views here.

def home(request):
    return render(request, 'home.html')



def register(request):
    if request.method == 'POST':
        password = request.POST['password']
        password2 = request.POST['password2']

        if password != password2:
            return render(request, 'register.html', {'error': 'Пароли не совпадают'})
        
        if CustomUser.objects.filter(username=request.POST['username']):
            return render(request, 'register.html', {'error': 'Имя пользователя уже занято'})
        
        if CustomUser.objects.filter(email__iexact=request.POST['email']):
            return render(request, 'register.html', {'error': 'Email уже используется'})
        user = CustomUser.objects.create_user(
            username=request.POST['username'],
            first_name=request.POST['first_name'],
            last_name=request.POST['last_name'],
            email=request.POST['email'],
            phone=request.POST['phone'],
            photo=request.FILES.get('photo'),
            password=password,
            is_active=False
        )
        code = str(randint(100000, 999999))
        EmailConfirm.objects.create(user=user, code=code)
        send_mail('Factory', f'Your code: {code}', settings.DEFAULT_FROM_EMAIL, [user.email])
        return redirect('confirm_email')
    return render(request, 'register.html')


def confrim_email(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        code = request.POST.get('code')
        user = CustomUser.objects.filter(username=username, is_active=False).first()
        code_obj = EmailConfirm.objects.filter(user=user, code=code).first()
        if user and code_obj:
            user.is_active = True
            user.save()
            login(request, user)
            return redirect('profile')
        else:
            return redirect('confirm_email')
    return render(request, 'confirm_email.html')



def login_user(request):
    if request.method == 'POST':
        data = request.POST
        user = authenticate(request, username=data['username'], password=data['password'])
        if user is not None:
            login(request, user)
            return redirect('profile')
        else:
            return redirect('login')
    return render(request, 'login.html')



@login_required
def change_password(request):
    form = PasswordChangeForm(request.user)
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            return redirect('profile')
    return render(request, 'change_password.html', {'form': form})



@login_required
def logout_user(request):
    if request.method == 'POST':
        logout(request)
        return redirect('home')
    return redirect('profile')


@login_required
def profile(request):
    return render(request, 'profile.html')



@login_required
def update_profile(request):
    user = request.user
    if request.method == 'POST':
        data = request.POST
        user.first_name = data['first_name']
        user.last_name = data['last_name']
        user.phone = data['phone']
        user.photo = request.FILES.get('photo', user.photo)
        user.save()
        return redirect('profile')
    return render(request, 'update_profile.html')


@login_required
def dashboard(request):
    return render(request, 'dashboard.html')



@login_required
def factory_dashboard(request):
    if request.user.has_perms(['Factory.view_material', 'Factory.view_furnituremodel', 'Factory.view_furnitureset']):
        materials = Material.objects.all()
        furniture = FurnitureModel.objects.all()
        furniture_sets = FurnitureSet.objects.all()
        return render(request, 'factory_dashboard.html', {'materials': materials, 'furniture': furniture, 'furniture_sets': furniture_sets})
    return redirect('profile')


@login_required
def trade_dashboard(request):
    if request.user.has_perms(['Factory.view_customer', 'Factory.view_sale', 'Factory.view_shipment']):
        customers = Customer.objects.all()
        sales = Sale.objects.all()
        shipments = Shipment.objects.filter(is_received=False)
        return render(request, 'trade_dashboard.html', {'customers': customers, 'sales': sales, 'shipments': shipments})
    return redirect('profile')



@login_required
def get_materials(request):
    if request.user.has_perm('Factory.view_material'):
        q = request.GET.get('q', '')
        materials = Material.objects.filter(name__icontains=q).select_related('category')
        categories = MaterialCategory.objects.all()
        return render(request, 'get_materials.html', {'materials': materials, 'categories': categories, 'q': q})
    return redirect('profile')



@login_required
def show_material(request, pk):
    if request.user.has_perm('Factory.view_material'):
        material = get_object_or_404(Material.objects.select_related('category'), pk=pk)
        return render(request, 'show_material.html', {'material': material})
    return redirect('profile')


@login_required
def create_material(request):
    if request.user.has_perm('Factory.add_material'):
        categories = MaterialCategory.objects.all()
        if request.method == 'POST':
            Material.objects.create(
                name=request.POST['name'],
                category_id=request.POST['category'],
                length=request.POST.get('length') or 0,
                width=request.POST.get('width') or 0,
                thickness=request.POST.get('thickness') or 0,
                unit=request.POST['unit'],
                quantity=request.POST['quantity'],
                price=request.POST['price'],
                photo=request.FILES.get('photo')
            )
            return redirect('get_materials')
        return render(request, 'create_materials.html', {'categories': categories})
    return redirect('profile')



@login_required
def update_material(request, pk):
    if request.user.has_perm('Factory.change_material'):
        material = get_object_or_404(Material, pk=pk)
        categories = MaterialCategory.objects.all()
        
        if request.method == 'POST':
            data = request.POST
            material.name = data['name']
            material.category_id = data['category']
            material.length = data.get('length') or 0
            material.width = data.get('width') or 0
            material.thickness = data.get('thickness') or 0
            material.unit = data['unit']
            material.quantity = data['quantity']
            material.price = data['price']
            material.photo = request.FILES.get('photo', material.photo)
            material.save()
            return redirect('get_materials')
        return render(request, 'update_materials.html', {'materials': material, 'categories': categories})
    return redirect('profile')


@login_required
def delete_material(request, pk):
    if request.user.has_perm('Factory.delete_material'):
        material = get_object_or_404(Material, pk=pk)

        if request.method == 'POST':
            material.delete()
            return redirect('get_materials')
        return render(request, 'delete_materials.html', {'material': material})
    return redirect('profile')



@login_required
def get_furniture(request):
    if request.user.has_perm('Factory.view_furnituremodel'):
        q = request.GET.get('q', '')
        furniture = FurnitureModel.objects.filter(name__icontains=q).select_related('category')
        categories = FurnitureCategory.objects.all()
        return render(request, 'get_furniture.html', {'furniture': furniture, 'categories': categories, 'q': q})
    return redirect('profile')




@login_required
def show_furniture(request, pk):
    if request.user.has_perms(['Factory.view_furnituremodel', 'Factory.view_furniturematerials']):
        furniture = get_object_or_404(FurnitureModel.objects.select_related('category'), pk=pk)
        materials = FurnitureMaterials.objects.filter(furniture=furniture).select_related('material')
        total_price = 0

        for mat in materials:
            total_price += mat.quantity * mat.material.price
        return render(request, 'show_furniture.html', {'furniture': furniture, 'materials': materials, 'total_price': total_price})
    return redirect('profile')




@login_required
def create_furniture(request):
    if request.user.has_perm('Factory.add_furnituremodel'):
        categories = FurnitureCategory.objects.all()

        if request.method == 'POST':
            furniture = FurnitureModel.objects.create(
                name=request.POST['name'],
                category_id=request.POST['category'],
                description=request.POST['description'],
                color=request.POST['color'],
                photo=request.FILES.get('photo'),
                packages_count=request.POST['packages_count'],
                min_stock=request.POST['min_stock']
            )
            return redirect('show_furniture', pk=furniture.id)
        return render(request, 'create_furniture.html', {'categories': categories})
    return redirect('profile')




@login_required
def update_furniture(request, pk):
    if request.user.has_perm('Factory.change_furnituremodel'):
        furniture = get_object_or_404(FurnitureModel, pk=pk)
        categories = FurnitureCategory.objects.all()
        sets = FurnitureSet.objects.filter(furniture=furniture)

        if request.method == 'POST':
            data = request.POST
            furniture.name = data['name']
            furniture.category_id = data['category']
            furniture.description = data['description']
            furniture.color = data['color']
            furniture.photo = request.FILES.get('photo', furniture.photo)
            furniture.min_stock = data['min_stock']
            furniture.save()
            FurnitureModel.objects.filter(pk=pk, furnitureset__isnull=True).update(packages_count=data['packages_count'])
            return redirect('show_furniture', pk=pk)
        return render(request, 'update_furniture.html', {'furniture': furniture, 'categories': categories, 'sets': sets})
    return redirect('profile')




@login_required
def delete_furniture(request, pk):
    if request.user.has_perm('Factory.delete_furnituremodel'):
        furniture = get_object_or_404(FurnitureModel, pk=pk)

        if request.method == 'POST':
            furniture.delete()
            return redirect('get_furniture')
        return render(request, 'delete_furniture.html', {'furniture': furniture})
    return redirect('profile')





@login_required
def add_material(request, pk):
    if request.user.has_perm('Factory.add_furniturematerials'):
        furniture = get_object_or_404(FurnitureModel, pk=pk)
        materials = Material.objects.all()

        if request.method == 'POST':
            FurnitureMaterials.objects.get_or_create(
                furniture=furniture,
                material_id=request.POST['material'],
                defaults={'quantity': request.POST['quantity']}
            )
            return redirect('show_furniture', pk=pk)
        return render(request, 'add_material.html', {'furniture': furniture, 'materials': materials})
    return redirect('profile')



@login_required
def update_furniture_material(request, pk):
    if request.user.has_perm('Factory.change_furniturematerials'):
        material = get_object_or_404(FurnitureMaterials.objects.select_related('material', 'furniture'), pk=pk)

        if request.method == 'POST':
            material.quantity = request.POST['quantity']
            material.save()
            return redirect('show_furniture', pk=material.furniture_id)
        return render(request, 'update_furniture_material.html', {'material': material})
    return redirect('profile')



@login_required
def delete_furniture_material(request, pk):
    if request.user.has_perm('Factory.delete_furniturematerials'):
        material = get_object_or_404(FurnitureMaterials.objects.select_related('material', 'furniture'), pk=pk)

        if request.method == 'POST':
            furniture_id = material.furniture_id
            material.delete()
            return redirect('show_furniture', pk=furniture_id)
        return render(request, 'delete_furniture_material.html', {'material': material})
    return redirect('profile')




@login_required
def get_furniture_sets(request):
    if request.user.has_perm('Factory.view_furnitureset'):
        q = request.GET.get('q', '')
        furniture_sets = FurnitureSet.objects.filter(number__icontains=q).select_related('furniture')
        return render(request, 'get_furniture_sets.html', {'furniture_sets': furniture_sets, 'q': q})
    return redirect('profile')




@login_required
def create_furniture_set(request, pk):
    if request.user.has_perm('Factory.add_furnitureset'):
        furniture = get_object_or_404(FurnitureModel, pk=pk, is_external=False)
        materials = FurnitureMaterials.objects.filter(furniture=furniture).select_related('material')

        if request.method == 'POST':
            material_cost = 0

            if not materials.exists():
                return redirect('create_furniture_set', pk=pk)
            
            for i in materials:
                if i.quantity <= 0 or i.quantity > i.material.quantity:
                    return redirect('create_furniture_set', pk=pk)
                material_cost += i.quantity * i.material.price
                
            furniture_set = FurnitureSet.objects.create(furniture=furniture, number=request.POST['number'], material_cost=material_cost)

            for i in materials:
                material = i.material
                material.quantity -= i.quantity
                material.save()
            return redirect('show_furniture_set', pk=furniture_set.id)
        return render(request, 'create_furniture_set.html', {'furniture': furniture, 'materials': materials})
    return redirect('profile')



@login_required
def show_furniture_set(request, pk):
    if request.user.has_perm('Factory.view_furnitureset'):
        furniture_set = get_object_or_404(FurnitureSet.objects.select_related('furniture'), pk=pk)
        packages = Package.objects.filter(furniture_set=furniture_set)
        cost_price = furniture_set.material_cost + furniture_set.workers_cost + furniture_set.extrs_cost
        return render(request, 'show_furniture_set.html', {'furniture_set': furniture_set, 'packages': packages, 'cost_price': cost_price})
    return redirect('profile')




@login_required
def approve_price(request, pk):
    if request.user.has_perm('Factory.change_furnitureset'):
        furniture_set = get_object_or_404(FurnitureSet.objects.select_related('furniture'), pk=pk, is_approvid=False)

        if request.method == 'POST':
            data = request.POST
            workers_cost = float(data['workers_cost'])
            extrs_cost = float(data['extrs_cost'])
            uncle_profit = float(data['uncle_profit'])

            if min(workers_cost, extrs_cost, uncle_profit) < 0:
                return redirect('approve_price', pk=pk)

            furniture_set.workers_cost = workers_cost
            furniture_set.extrs_cost = extrs_cost
            furniture_set.uncle_profit = uncle_profit
            furniture_set.price = round(float(furniture_set.material_cost) + workers_cost + extrs_cost + uncle_profit, 2)
            furniture_set.is_approvid = True
            furniture_set.save()
            return redirect('show_furniture_set', pk=pk)
        return render(request, 'approve_price.html', {'furniture_set': furniture_set})
    return redirect('profile')




@login_required
def create_package(request, pk):
    if request.user.has_perm('Factory.add_package'):
        furniture_set = get_object_or_404(FurnitureSet.objects.select_related('furniture'), pk=pk)
        packages = Package.objects.filter(furniture_set=furniture_set)

        if request.method == 'POST' and len(packages) < furniture_set.furniture.packages_count:
            Package.objects.create(
                furniture_set=furniture_set,
                number=f'{furniture_set.number}-{len(packages) + 1}',
                name=request.POST['name']
            )

            packages = Package.objects.filter(furniture_set=furniture_set)
            furniture_set.is_packed = len(packages) == furniture_set.furniture.packages_count
            furniture_set.save()

            return redirect('show_furniture_set', pk=pk)
        return render(request, 'create_package.html', {'furniture_set': furniture_set, 'packages': packages})
    return redirect('profile')



@login_required
def create_shipment(request):
    if request.user.has_perm('Factory.add_shipment'):
        furniture_sets = FurnitureSet.objects.filter(is_packed=True, is_approvid=True, is_sold=False, shipment__isnull=True).select_related('furniture')
        if request.method == 'POST':
            data = request.POST
            sets = furniture_sets.filter(id__in=data.getlist('furniture_sets'))

            if sets:
                shipment = Shipment.objects.create(
                    driver=data['driver'],
                    phone=data['phone'],
                    car_number=data['car_number'],
                    delivary_price=data['delivary_price']
                )
                shipment.furniture_sets.set(sets)
                return redirect('get_shipments')
        return render(request, 'create_shipment.html', {'furniture_sets': furniture_sets})
    return redirect('profile')



@login_required
def get_shipments(request):
    if request.user.has_perm('Factory.view_shipment'):
        shipments = Shipment.objects.all()
        return render(request, 'get_shipments.html', {'shipments': shipments})
    return redirect('profile')



@login_required
def show_shipment(request, pk):
    if request.user.has_perm('Factory.view_shipment'):
        shipment = get_object_or_404(Shipment, pk=pk)
        furniture_sets = shipment.furniture_sets.select_related('furniture')
        packages = Package.objects.filter(furniture_set__in=furniture_sets)
        return render(request, 'show_shipment.html', {'shipment': shipment, 'furniture_sets': furniture_sets, 'packages': packages})
    return redirect('profile')




@login_required
def receive_package(request, pk):
    if request.user.has_perm('Factory.change_package'):
        package = get_object_or_404(Package.objects.select_related('furniture_set'), pk=pk)
        furniture_set = package.furniture_set
        shipment = get_object_or_404(Shipment, furniture_sets=furniture_set)

        if request.method == 'POST':
            package.is_received = True
            package.save()

            furniture_set.is_received = not Package.objects.filter(furniture_set=furniture_set, is_received=False)
            furniture_set.save()

            shipment.is_received = not shipment.furniture_sets.filter(is_received=False)
            shipment.save()

        return redirect('show_shipment', pk=shipment.id)
    return redirect('profile')




@login_required
def get_stock(request):
    if request.user.has_perms(['Factory.view_shipment', 'Factory.view_package']):
        furniture = FurnitureModel.objects.all()
        stock = []

        for i in furniture:
            sets = FurnitureSet.objects.filter(furniture=i, is_sold=False, is_received=True)
            stock.append({
                'name': i.name,
                'photo': i.photo,
                'quantity': len(sets),
                'min_stock': i.min_stock,
                'missing': max(i.min_stock - len(sets), 0)
            })
        return render(request, 'get_stock.html', {'stock': stock})
    return redirect('profile')




@login_required
def get_postavshiki(request):
    if request.user.has_perm('Factory.view_postavshik'):
        q = request.GET.get('q', '')
        postavshiki = Postavshik.objects.filter(name__icontains=q)
        return render(request, 'get_postavshiki.html', {'postavshiki': postavshiki, 'q': q})
    return redirect('profile')




@login_required
def create_postavshik(request):
    if request.user.has_perm('Factory.add_postavshik'):
        if request.method == 'POST':
            Postavshik.objects.create(
                name=request.POST['name'],
                phone=request.POST['phone'],
                address=request.POST['address']
            )
            return redirect('get_postavshiki')
        return render(request, 'create_postavshik.html')
    return redirect('profile')



@login_required
def get_purchases(request):
    if request.user.has_perms(['Factory.view_purchase', 'Factory.view_material']):
        purchases = Purchase.objects.filter(material__isnull=False)
        if request.method == 'POST' and request.user.has_perm('Factory.change_purchase'):
            purchase = get_object_or_404(purchases, pk=request.POST['purchase'])
            paid = float(request.POST['paid'])
            if 0 < paid <= float(purchase.total_price - purchase.paid):
                purchase.paid = float(purchase.paid) + paid
                purchase.save()
            return redirect('get_purchases')
        debts = {}
        total_debt = 0
        
        for i in purchases:
            i.debt = i.total_price - i.paid
            total_debt += i.debt
            debts[i.postavshik] = debts.get(i.postavshik, 0) + i.debt
        return render(request, 'get_purchases.html', {'purchases': purchases, 'debts': debts, 'total_debt': total_debt})
    return redirect('profile')




@login_required
def create_purchase(request):
    if request.user.has_perms(['Factory.add_purchase', 'Factory.change_material']):
        materials = Material.objects.all()
        postavshiki = Postavshik.objects.all()

        if request.method == 'POST':
            data = request.POST
            material = get_object_or_404(Material, pk=data['material'])
            quantity = float(data['quantity'])
            price = float(data['price'])
            paid = float(data['paid'])
            total_price = round(quantity * price, 2)

            if quantity > 0 and price > 0 and 0 <= paid <= total_price:
                Purchase.objects.create(
                    material=material,
                    postavshik_id=data['postavshik'],
                    quantity=quantity,
                    price=price,
                    total_price=total_price,
                    paid=paid
                )
                material.quantity = round(float(material.quantity) + quantity, 3)
                material.price = price
                material.save()
                return redirect('get_purchases')
        return render(request, 'create_purchase.html', {'materials': materials, 'postavshiki': postavshiki})
    return redirect('profile')



@login_required
def get_customers(request):
    if request.user.has_perm('Factory.view_customer'):
        q = request.GET.get('q', '')
        customers = Customer.objects.filter(name__icontains=q)
        return render(request, 'get_customers.html', {'customers': customers, 'q': q})
    return redirect('profile')


@login_required
def create_customer(request):
    if request.user.has_perm('Factory.add_customer'):
        if request.method == 'POST':
            Customer.objects.create(
                name=request.POST['name'],
                phone=request.POST['phone'],
                address=request.POST['address'],
                is_optaviy=request.POST.get('is_optaviy') == 'on'
            )
            return redirect('get_customers')
        return render(request, 'create_customer.html')
    return redirect('profile')



@login_required
def update_customer(request, pk):
    if request.user.has_perm('Factory.change_customer'):
        customer = get_object_or_404(Customer, pk=pk)

        if request.method == 'POST':
            customer.name = request.POST['name']
            customer.phone = request.POST['phone']
            customer.address = request.POST['address']
            customer.is_optaviy = request.POST.get('is_optaviy') == 'on'
            customer.save()
            return redirect('get_customers')
        return render(request, 'update_customer.html', {'customer': customer})
    return redirect('profile')



@login_required
def get_sales(request):
    if request.user.has_perm('Factory.view_sale'):
        sales = Sale.objects.select_related('customer', 'furniture_set__furniture')
        return render(request, 'get_sales.html', {'sales': sales})
    return redirect('profile')


@login_required
def create_sale(request):
    if request.user.has_perm('Factory.add_sale'):
        customers = Customer.objects.all()
        furniture_sets = FurnitureSet.objects.filter(is_received=True, is_approvid=True, is_sold=False).select_related('furniture')

        if request.method == 'POST':
            data = request.POST
            furniture_set = get_object_or_404(furniture_sets, pk=data['furniture_set'])
            price = float(data['price'])
            paid = float(data['paid'])

            if price > 0 and 0 <= paid <= price:
                Sale.objects.create(
                    customer_id=data['customer'],
                    furniture_set=furniture_set,
                    price=price,
                    paid=paid
                )
                furniture_set.is_sold = True
                furniture_set.save()
                return redirect('get_sales')
        return render(request, 'create_sale.html', {'customers': customers, 'furniture_sets': furniture_sets})
    return redirect('profile')



@login_required
def show_sale(request, pk):
    if request.user.has_perm('Factory.view_sale'):
        sale = get_object_or_404(Sale.objects.select_related('customer', 'furniture_set__furniture'), pk=pk)
        debt = sale.price - sale.paid
        profit = sale.price - sale.furniture_set.price
        return render(request, 'show_sale.html', {'sale': sale, 'debt': debt, 'profit': profit})
    return redirect('profile')



@login_required
def pay_debt(request, pk):
    if request.user.has_perm('Factory.change_sale'):
        sale = get_object_or_404(Sale.objects.select_related('customer'), pk=pk)
        debt = sale.price - sale.paid

        if request.method == 'POST':
            paid = float(request.POST['paid'])
            
            if 0 < paid <= float(debt):
                sale.paid = round(float(sale.paid) + paid, 2)
                sale.save()
                return redirect('show_sale', pk=pk)
        return render(request, 'pay_debt.html', {'sale': sale, 'debt': debt})
    return redirect('profile')



@login_required
def get_employees(request):
    if request.user.has_perm('Factory.view_employee'):
        employees = Employee.objects.filter(is_active=True)
        return render(request, 'get_employees.html', {'employees': employees})
    return redirect('profile')




@login_required
def create_employee(request):
    if request.user.has_perm('Factory.add_employee'):
        if request.method == 'POST':
            Employee.objects.create(
                name=request.POST['name'],
                phone=request.POST['phone'],
                position=request.POST['position'],
                salary=request.POST['salary'],
                photo=request.FILES.get('photo')
            )
            return redirect('get_employees')
        return render(request, 'create_employee.html')
    return redirect('profile')



@login_required
def update_employee(request, pk):
    if request.user.has_perm('Factory.change_employee'):
        employee = get_object_or_404(Employee, pk=pk)

        if request.method == 'POST':
            employee.name = request.POST['name']
            employee.phone = request.POST['phone']
            employee.position = request.POST['position']
            employee.salary = request.POST['salary']
            employee.photo = request.FILES.get('photo', employee.photo)
            employee.save()
            return redirect('get_employees')
        return render(request, 'update_employee.html', {'employee': employee})
    return redirect('profile')



@login_required
def delete_employee(request, pk):
    if request.user.has_perm('Factory.delete_employee'):
        employee = get_object_or_404(Employee, pk=pk)

        if request.method == 'POST':
            employee.is_active = False
            employee.save()
        return redirect('get_employees')
    return redirect('profile')



@login_required
def get_expenses(request):
    if request.user.has_perm('Factory.view_expense'):
        if request.user.has_perm('Factory.view_material'):
            expenses = Expense.objects.filter(department='factory')
            return render(request, 'get_expenses.html', {'expenses': expenses})

        if request.user.has_perm('Factory.view_sale'):
            expenses = Expense.objects.filter(department='trade')
            return render(request, 'get_expenses.html', {'expenses': expenses})
    return redirect('profile')



@login_required
def create_expense(request):
    if request.user.has_perm('Factory.add_expense'):
        departments = []

        if request.user.has_perm('Factory.view_material'):
            departments.append('factory')

        if request.user.has_perm('Factory.view_sale'):
            departments.append('trade')

        if request.method == 'POST':
            data = request.POST

            if data['department'] in departments and float(data['price']) > 0:
                Expense.objects.create(
                    name=data['name'],
                    price=data['price'],
                    department=data['department'],
                    description=data['description']
                )
                return redirect('get_expenses')
        return render(request, 'create_expense.html')
    return redirect('profile')




@login_required
def report(request):
    if request.user.has_perms(['Factory.view_sale', 'Factory.view_expense']):
        sales = Sale.objects.select_related('furniture_set')
        expenses = Expense.objects.filter(department='trade')

        start = request.GET.get('start', '')
        end = request.GET.get('end', '')

        if start and end:
            sales = sales.filter(created_at__date__range=[start, end])
            expenses = expenses.filter(created_at__date__range=[start, end])

        total_sales = 0
        total_paid = 0
        total_cost = 0
        total_expenses = 0

        for i in sales:
            total_sales += i.price
            total_paid += i.paid
            total_cost += i.furniture_set.price

        for i in expenses:
            total_expenses += i.price

        debt = total_sales - total_paid
        profit = total_sales - total_cost - total_expenses

        return render(request, 'report.html', {
            'total_sales': total_sales,
            'total_paid': total_paid,
            'total_cost': total_cost,
            'total_expenses': total_expenses,
            'debt': debt,
            'profit': profit,
            'start': start,
            'end': end
        })
    return redirect('profile')





@login_required
def factory_report(request):
    if request.user.has_perms(['Factory.view_employee', 'Factory.view_expense']):
        furniture_sets = FurnitureSet.objects.filter(is_approvid=True) 
        expenses = Expense.objects.filter(department='factory')
        start = request.GET.get('start', '')
        end = request.GET.get('end', '')

        if start and end:
            furniture_sets = furniture_sets.filter(created_at__date__range=[start, end])
            expenses = expenses.filter(created_at__date__range=[start, end])

        materials = 0
        workers = 0
        extras = 0
        total_price = 0
        total_expenses = 0

        for i in furniture_sets:
            materials += i.material_cost
            workers += i.workers_cost
            extras += i.extrs_cost
            total_price += i.price

        for i in expenses:
            total_expenses += i.price

        cost = materials + workers + extras
        profit = total_price - cost

        return render(request, 'factory_report.html', {
            'quantity': len(furniture_sets),
            'materials': materials,
            'workers': workers,
            'extras': extras,
            'total_price': total_price,
            'total_expenses': total_expenses,
            'cost': cost,
            'profit': profit,
            'start': start,
            'end': end
        })
    return redirect('profile')