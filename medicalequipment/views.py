from django.shortcuts import render, redirect
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse
from django.contrib.auth.signals import user_logged_in
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth import login
from django.contrib.auth.forms import AuthenticationForm

User = get_user_model()

def medicalequipment(request):
    return render(request, "medicalEquipment.html")

def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('home')
    else:
        form = AuthenticationForm()
    return render(request, 'login.html', {'form': form})

def oauth_callback(request):
    if request.user.is_authenticated:
        user_profile = request.user.profile 

        if user_profile.role == 'librarian':
            return redirect('librarian_dashboard')
        elif user_profile.role == 'patron':
            return redirect('patron_dashboard')
        else:
            messages.error(request, "Role not set for the user.")
            return redirect('home')
    else:
        messages.error(request, "Authentication failed. Please try again.")
        return redirect('login')

def librarian_dashboard(request):
    return render(request, 'librarian_dashboard.html')

def patron_dashboard(request):
    return render(request, 'patron_dashboard.html')

@receiver(user_logged_in)
def create_or_update_user_profile(sender, request, user, **kwargs):
    social_account = user.socialaccount_set.filter(provider='google').first()
    if social_account:
        user.first_name = social_account.extra_data.get('given_name', user.first_name)
        user.last_name = social_account.extra_data.get('family_name', user.last_name)
        user.email = social_account.extra_data.get('email', user.email)
        user.profile_picture = social_account.extra_data.get('picture', '')
        user.save()
