from django.shortcuts import render
from django.shortcuts import redirect

# Create your views here.
def home_redirect(request):
    return redirect('home')
def test_config(request):
    return render(request, 'test-config.html')