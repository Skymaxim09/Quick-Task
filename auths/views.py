from django.shortcuts import render
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.shortcuts import redirect
from django.views.decorators.http import require_POST
from .forms import SignUpForms
# Create your views here.

def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        email = request.POST.get("email")
        password = request.POST.get("password")
        user = authenticate(request, username=email, password=password)
        if user is not None:
            login(request,user)
            return redirect('home') 
        
        messages.error(request, 'Sai email hoặc mật khẩu đăng nhập')
    
    return render(request, 'auth/login.html', {'email': request.POST.get('email', '')}) #keep email when password is wrong in login form
   
@require_POST
def logout_view(request):
    logout(request)
    return redirect('home')

def signup_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        form = SignUpForms(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        form = SignUpForms()
    return render(request, 'auth/signup.html', {'form': form})
        