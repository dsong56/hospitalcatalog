from django.shortcuts import render, HttpResponseRedirect
from django.urls import reverse
from . import forms
from .utils import TestEquipment, Point, sort_equipment_by_distance
import logging
logger = logging.getLogger(__name__)
from django.shortcuts import redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import render
from django.core.exceptions import PermissionDenied
from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect
from django.contrib.auth.models import Group
from django.shortcuts import render, HttpResponseRedirect, redirect
from django.urls import reverse
from . import forms
from .models import UsageHistory, MedicalEquipment
from .utils import TestEquipment, Point, sort_equipment_by_distance
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.exceptions import PermissionDenied
from django.contrib.auth.models import Group
from django.shortcuts import render, redirect
from .forms import UsageHistoryForm
import logging





# Create your views here.

def testlocationsort(request):
    # TODO: Change this to put parameters in the url, rather than having sessions
    # TODO: Add real models!!!
    # Known Bug: Sometimes you have to refresh to get location
    item1 = TestEquipment(1, "Stethoscope", Point(38.04611330536238, -78.50676903179848)) # at JPJ
    item2 = TestEquipment(2, "Stretcher", Point(38.03179626640802, -78.51076006931363)) # at Rice hall
    item3 = TestEquipment(3, "DINAMAP", Point(38.03153699957678, -78.49849811586492)) # at Hospital
    equipment = [item1, item2, item3]

    if request.method == 'POST':
        locationform = forms.LocationForm(request.POST)
        if (locationform.is_valid()):
            request.session['latitude'] = locationform.cleaned_data['latitude']
            request.session['longitude'] = locationform.cleaned_data['longitude']
        return HttpResponseRedirect(request.path)
    
    if not 'latitude' in request.session or not 'longitude' in request.session:
        request.session['latitude'] = 0
        request.session['longitude'] = 0
    latitude = request.session['latitude']
    longitude = request.session['longitude']

    location = Point(latitude, longitude)
    sorted_equipment = sort_equipment_by_distance(location, equipment)
    return render(request, 'testlocationsort.html', {'latitude':latitude, 'longitude':longitude, 'equipment': sorted_equipment})
def medicalequipment(request):
    return render(request, "medicalEquipment.html");

def success(request):
    # Pass the user's username or email to the template
    user = request.user;
    print(f"User Information:\nUsername: {user.username}")
    print(f"Email: {user.email}")
    print(f"First Name: {user.first_name}")
    print(f"Last Name: {user.last_name}")
    print(f"Is Active: {user.is_active}")
    print(f"Is Superuser: {user.is_superuser}")
    print(f"Date Joined: {user.date_joined}")
    context = {
        'user' : request.user.username,
        'email' : request.user.email
    }
    return render(request, 'success.html', context)

def fail(request):
    return render(request, "fail.html");


def is_librarian(user):
    if user.groups.filter(name="Librarian").exists():
        return True
    raise PermissionDenied

@login_required
@user_passes_test(is_librarian, login_url='/role-redirect/')
def librarian_dashboard(request):
    return render(request, "medicalequipment/librarian_dashboard.html")


def is_patron(user):
    if user.groups.filter(name="Patron").exists():
        return True
    raise PermissionDenied

@login_required
def patron_dashboard(request):
    return render(request, "medicalequipment/patron_dashboard.html", {
        'user': request.user  # ✅ Pass the user object to the template
    })


@login_required
def role_based_redirect(request):
    # Direct all users to Patron Dashboard
    if request.user.groups.filter(name='Librarian').exists():
        return redirect('librarian_dashboard')
    elif request.user.groups.filter(name='Patron').exists():
        return redirect('patron_dashboard')
    else:
        # Automatically add Patron group if missing
        patron_group, _ = Group.objects.get_or_create(name='Patron')
        request.user.groups.add(patron_group)
        print(f"User {request.user.username} auto-added to Patron group (Fallback)")
        return redirect('patron_dashboard')

def is_patron(user):
    if user.groups.filter(name="Patron").exists():
        return True
    raise PermissionDenied

@login_required
@user_passes_test(is_patron)
def patron_dashboard(request):
    return render(request, "medicalequipment/patron_dashboard.html", {
        'user': request.user
    })

# ✅ Add Equipment Usage
@login_required
@user_passes_test(is_patron)
def add_usage(request):
    if request.method == 'POST':
        form = forms.UsageHistoryForm(request.POST)
        if form.is_valid():
            usage = form.save(commit=False)
            usage.user = request.user
            usage.save()
            return redirect('view_usage')
    else:
        form = forms.UsageHistoryForm()
    return render(request, 'add_usage.html', {'form': form})

# ✅ View Equipment Usage History
@login_required
@user_passes_test(is_patron)
def view_usage(request):
    usage_history = UsageHistory.objects.filter(user=request.user).order_by('-start_time')
    return render(request, 'view_usage.html', {'usage_history': usage_history})

@login_required
def patron_dashboard(request):
    usage_history = UsageHistory.objects.filter(user=request.user)
    return render(request, "medicalequipment/patron_dashboard.html", {
        'user': request.user,
        'usage_history': usage_history
    })