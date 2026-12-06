from django.shortcuts import render

# Create your views here.
def test_config(request):
    return render(request, 'test-config.html')