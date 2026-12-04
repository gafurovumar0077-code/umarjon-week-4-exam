from django.db import models
from django.contrib.auth.models import AbstractUser

class CustomUser(AbstractUser):
    phone = models.CharField(max_length=13)
    photo = models.ImageField(upload_to='users/', blank=True)

class EmailConfirm(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.PROTECT)
    code = models.CharField(max_length=6)
    
class MaterialCategory(models.Model):
    name = models.CharField(max_length=100)
    photo = models.ImageField(upload_to='material_categories/')
    def __str__(self):
        return self.name
    

class Material(models.Model):
    name = models.CharField(max_length=100)
    category = models.ForeignKey(MaterialCategory, on_delete=models.PROTECT)
    length = models.PositiveIntegerField(default=0)
    width = models.PositiveIntegerField(default=0)
    thickness = models.PositiveIntegerField(default=0)
    unit = models.CharField(max_length=20)
    quantity = models.DecimalField(max_digits=20, decimal_places=3)
    price = models.DecimalField(max_digits=30, decimal_places=2)
    photo = models.ImageField(upload_to='materials/', blank=True)
    def __str__(self):
        return self.name
    
    

class FurnitureCategory(models.Model):
    name = models.CharField(max_length=100)
    photo = models.ImageField(upload_to='furniture_categories/', blank=True)
    def __str__(self):
        return self.name



class FurnitureModel(models.Model):
    name = models.CharField(max_length=100)
    category = models.ForeignKey(FurnitureCategory, on_delete=models.PROTECT)
    description = models.TextField()
    color = models.CharField(max_length=50)
    photo = models.ImageField(upload_to='furniture/')
    packages_count = models.PositiveIntegerField()
    min_stock = models.PositiveIntegerField(default=0)
    is_external = models.BooleanField(default=False)
    def __str__(self):
        return self.name
    


class FurnitureMaterials(models.Model):
    furniture = models.ForeignKey(FurnitureModel, on_delete=models.PROTECT)
    material = models.ForeignKey(Material, on_delete=models.PROTECT)
    quantity = models.DecimalField(max_digits=10, decimal_places=3)
    is_other_factory = models.BooleanField(default=False)



class FurnitureSet(models.Model):
    furniture = models.ForeignKey(FurnitureModel, on_delete=models.PROTECT)
    number = models.CharField(max_length=50, unique=True)
    material_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    workers_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    extrs_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    uncle_profit = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    is_approvid = models.BooleanField(default=False)
    is_sold = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    is_packed = models.BooleanField(default=False)
    is_received = models.BooleanField(default=False)
    def __str__(self):
        return self.furniture.name
    


class Package(models.Model):
    furniture_set = models.ForeignKey(FurnitureSet, on_delete=models.PROTECT)
    number = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=100)
    is_received = models.BooleanField(default=False)
    def __str__(self):
        return self.number



class Shipment(models.Model):
    furniture_sets = models.ManyToManyField(FurnitureSet)
    driver = models.CharField(max_length=100)
    phone = models.CharField(max_length=13)
    car_number = models.CharField(max_length=15)
    delivary_price = models.DecimalField(max_digits=15, decimal_places=2)
    is_received = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    

class Postavshik(models.Model):
    name = models.CharField(max_length=100)
    phone = models.CharField(max_length=13)
    address = models.CharField(max_length=200)
    def __str__(self):
        return self.name
    


class Purchase(models.Model):
    postavshik = models.ForeignKey(Postavshik, on_delete=models.PROTECT)
    material = models.ForeignKey(Material, on_delete=models.PROTECT, null=True, blank=True)
    furniture = models.ForeignKey(FurnitureModel, on_delete=models.PROTECT, null=True, blank=True)
    quantity = models.DecimalField(max_digits=10, decimal_places=3)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    paid = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    created_at = models.DateTimeField(auto_now_add=True)


class Customer(models.Model):
    name = models.CharField(max_length=100)
    phone = models.CharField(max_length=100)
    address = models.CharField(max_length=200)
    is_optaviy = models.BooleanField(default=False)
    def __str__(self):
        return self.name



class Sale(models.Model):
    customer = models.ForeignKey(Customer, on_delete=models.PROTECT)
    furniture_set = models.OneToOneField(FurnitureSet, on_delete=models.PROTECT)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    paid = models.DecimalField(max_digits=10, decimal_places=3, default=0)
    created_at = models.DateTimeField(auto_now_add=True)



class Employee(models.Model):
    name = models.CharField(max_length=100)
    phone = models.CharField(max_length=13)
    position = models.CharField(max_length=100)
    salary = models.DecimalField(max_digits=10, decimal_places=2)
    photo = models.ImageField(upload_to='employees/', blank=True)
    is_active = models.BooleanField(default=True)
    def __str__(self):
        return self.name



class Expense(models.Model):
    DEPARTMENT = [('factory', 'Цех'), ('trade', 'Магазин')]
    name = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    department = models.CharField(max_length=20, choices=DEPARTMENT)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return self.name
    
    
    
class PackageTemplate(models.Model):
    furniture = models.ForeignKey(FurnitureModel,on_delete=models.PROTECT)
    name = models.CharField(max_length=100)