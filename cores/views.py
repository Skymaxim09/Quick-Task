from django.shortcuts import render
from django.shortcuts import redirect
from django.contrib.auth.decorators import login_required

def home_redirect(request): #change this to the landing page
    return redirect('home')

@login_required
def home(request):
    return render(request, 'core/home.html')