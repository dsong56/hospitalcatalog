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
from django.urls import reverse, reverse_lazy
from django.views import generic
from . import forms
from .models import UsageHistory
from .utils import TestEquipment, Point, sort_equipment_by_distance
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.exceptions import PermissionDenied
from django.contrib.auth.models import Group
from django.shortcuts import render, redirect
from .forms import UsageHistoryForm
from .models import Equipment, Department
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


class EquipmentListView(generic.ListView):
    model = Equipment
    template_name = 'equipment_list.html'
    context_object_name = 'equipments'

    def get_queryset(self):
        queryset = Equipment.objects.all()
        department_id = self.request.GET.get('department', None)
        search_query = self.request.GET.get('search', None)
        location_query = self.request.GET.get('location', None)

        if department_id:
            queryset = queryset.filter(department_id=department_id)
        
        if search_query:
            queryset = queryset.filter(name__icontains=search_query)

        if location_query:
            queryset = queryset.filter(location__icontains=location_query)

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['departments'] = Department.objects.all()
        return context

class EquipmentCreateView(generic.CreateView):
    model = Equipment
    template_name = 'equipment_form.html'
    fields = ['make', 'department', 'location', 'dropoff_location', 'is_checked_out']
    success_url = reverse_lazy('equipment_list')

class DepartmentCreateView(generic.CreateView):
    model = Department
    template_name = 'department_form.html'
    fields = ['name']
    success_url = reverse_lazy('equipment_list')