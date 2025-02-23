from django.shortcuts import render, HttpResponseRedirect
from django.urls import reverse
from . import forms
from .utils import TestEquipment, Point, sort_equipment_by_distance
import logging
logger = logging.getLogger(__name__)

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
