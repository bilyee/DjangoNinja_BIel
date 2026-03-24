from ninja import NinjaAPI, Schema
from typing import List, Optional
from datetime import date
from employees.models import *
from django.shortcuts import get_object_or_404
from ninja.security import HttpBasicAuth, HttpBearer
from django.contrib.auth import authenticate as django_authenticate
import secrets

api = NinjaAPI()

# Autenticació bàsica
class BasicAuth(HttpBasicAuth):
    def authenticate(self, request, username, password):
        user = django_authenticate(username=username, password=password)
        if user:
            # Genera un token simple
            token = secrets.token_hex(16)
            user.auth_token = token
            user.save()
            return token
        return None
        
class AuthBearer(HttpBearer):
    def authenticate(self, request, token):
        try:
            user = Usuari.objects.get(auth_token=token)
            return user
        except Usuari.DoesNotExist:
            return None
 
# Endpoint per obtenir un token, accés amb BasicAuth
# amb o sense "trailing slash"
@api.get("/token", auth=BasicAuth())
@api.get("/token/", auth=BasicAuth())
def obtenir_token(request):
    return {"token": request.auth}


@api.get("/hello")
def hello(request):
    return "Hello world"

class EmployeeIn(Schema):
    first_name: str
    last_name: str
    department_id: int = None
    # birthdate: Optional[date] = None

class EmployeeOut(Schema):
    id: int
    first_name: str
    last_name: str
    department_id: int = None
    birthdate: Optional[date] = None

@api.get("/employees", response=List[EmployeeOut], auth=AuthBearer())
def list_employees(request):
    qs = Employee.objects.all()
    return qs

@api.get("/employees/{employee_id}", response=EmployeeOut)
def get_employee(request, employee_id: int):
    employee = get_object_or_404(Employee, id=employee_id)
    return employee

@api.get("/employees")
def list_employees(request, payload: EmployeeIn):
    qs = Employee.objects.create(**payload.dict())
    return {"id": employee.id}
