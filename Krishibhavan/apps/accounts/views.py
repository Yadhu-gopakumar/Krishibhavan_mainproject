from django.shortcuts import render
from django.contrib.auth.decorators import login_required
# Create your views here.
def login_view(request):
    return render(request, 'accounts/login.html') 
def logout_view(request):
    return render(request, 'accounts/logout.html')
def register_view(request):
    return render(request, 'accounts/register.html')
@login_required
def profile_view(request,id):
    return render(request, 'accounts/profile.html')
