from django.shortcuts import render
from django.contrib.auth import authenticate, login, logout
from django.shortcuts import redirect
from django.views.decorators.http import require_POST
# Create your views here.
@require_POST
def login_view(request):
    email = request.POST.get("email")
    password = request.POST.get("password")
    user = authenticate(request,email=email, password=password)
    if user is not None:
       login(request,user)
       return redirect('home') 
    return redirect(login)
@require_POST
def logout_view(request):
    logout(request)
    return redirect('login')
