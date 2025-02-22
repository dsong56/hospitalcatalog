from django.shortcuts import render
from . import forms
import logging
logger = logging.getLogger(__name__)

# Create your views here.

def testlocationsort(request):
    latitude = 0
    longitude = 0
    if request.method == 'POST':
        logger.warning(request.POST)
        locationform = forms.LocationForm(request.POST)
        if (locationform.is_valid()):
            latitude = locationform.cleaned_data['latitude']
            longitude = locationform.cleaned_data['longitude']
    else:
        locationform = forms.LocationForm()
    return render(request, 'medicalequipment/testlocationsort.html', {'latitude':latitude, 'longitude':longitude, 'form':locationform})