from django.shortcuts import redirect, render, HttpResponseRedirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.exceptions import PermissionDenied
from django.contrib.auth.models import Group
from django.urls import reverse, reverse_lazy
from django.contrib import messages
from django.views import generic
from . import forms
from .models import UsageHistory, Equipment, Department, Make, Location, ProfilePictureForm, UserProfile
from .utils import sortby_distance, sortby_alphabetic
from django.core.files.storage import default_storage
import logging
logger = logging.getLogger(__name__)
# Create your views here.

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
    user_profile, created = UserProfile.objects.get_or_create(user=request.user)
    return render(request, "medicalequipment/librarian_dashboard.html", {
        'user_profile' : user_profile,
    })


def is_patron(user):
    if user.groups.filter(name="Patron").exists():
        return True
    raise PermissionDenied

@login_required
def patron_dashboard(request):
    user_profile, created = UserProfile.objects.get_or_create(user=request.user)
    return render(request, "medicalequipment/patron_dashboard.html", {
        'user': request.user,  # ✅ Pass the user object to the template
        'user_profile': user_profile,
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
    user_profile, created = UserProfile.objects.get_or_create(user=request.user)
    return render(request, "medicalequipment/patron_dashboard.html", {
        'user': request.user,
        'usage_history': usage_history,
        'user_profile': user_profile,
    })

def search_equipment_by_qr(request):
    return render(request, "search_equipment_by_qr.html")


@login_required
def UploadPfp(request):
    if request.method == 'POST':
        form = ProfilePictureForm(request.POST, request.FILES)

        if form.is_valid():
            # Get the uploaded file
            profile_picture = form.cleaned_data['profile_picture']

            # Save the file to S3 and get the URL
            file_name = default_storage.save(profile_picture.name, profile_picture)
            file_url = default_storage.url(file_name)  # This gives the S3 URL

            # Update the user's profile picture URL in the model
            request.user.image = file_url  # Assuming User has a 'profile_picture' field
            request.user.save()

            messages.success(request, 'Profile picture uploaded successfully!')
            return redirect('profile')  # Redirect to the profile page (or any page you prefer)

        else:
            messages.error(request, 'There was an error uploading your picture.')
    else:
        form = ProfilePictureForm()

    return render(request, 'upload_profile_picture.html', {'form': form})

class EquipmentDetailView(generic.detail.DetailView):
    model = Equipment
    template_name = "equipment_detail.html"

class EquipmentListView(generic.ListView):
    model = Equipment
    template_name = 'equipment_list.html'
    context_object_name = 'equipments'

    def get_queryset(self):
        # Filtering
        queryset = Equipment.objects.all()
        department_id = self.request.GET.get('department', None)
        search_query = self.request.GET.get('search', None)
        location_id = self.request.GET.get('location', None)

        if department_id:
            queryset = queryset.filter(department_id=department_id)
        
        if search_query:
            queryset = queryset.filter(make__name__icontains=search_query)

        if location_id:
            queryset = queryset.filter(location_id=location_id)

        # Sorting
        sortby = self.request.GET.get('sortby', None)
        latitude = self.request.GET.get('latitude', None)
        longitude = self.request.GET.get('longitude', None)
        self.error_message = None # is this a bad pattern? 

        if sortby == 'nearest' and (not latitude or not longitude):
            self.error_message = "Please enable location to sort by nearest"
            return []
        
        elif sortby == 'nearest':
            latitude = float(latitude) # bit gross to do this
            longitude = float(longitude)
            current_location = Location(name=None, latitude=latitude, longitude=longitude, floor=None)
            return sortby_distance(current_location, queryset)
        
        elif sortby == 'alphabetic':
            return sortby_alphabetic(queryset)
        
        elif sortby == None:
            return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['departments'] = Department.objects.all()
        context['locations'] = Location.objects.all()
        context['error_message'] = self.error_message
        return context

class EquipmentCreateView(generic.CreateView):
    model = Equipment
    template_name = 'equipment_form.html'
    fields = ['make', 'department', 'location', 'dropoff_location', 'is_checked_out']
    success_url = reverse_lazy('librarian_dashboard')

class DepartmentCreateView(generic.CreateView):
    model = Department
    template_name = 'department_form.html'
    fields = ['name']
    success_url = reverse_lazy('librarian_dashboard')

class MakeCreateView(generic.CreateView):
    model = Make
    template_name = 'make_form.html'
    fields = ['name', 'description']
    success_url = reverse_lazy('librarian_dashboard')

class LocationCreateView(generic.CreateView):
    model = Location
    template_name = 'location_form.html'
    fields = ['name', 'latitude', 'longitude', 'floor']
    success_url = reverse_lazy('librarian_dashboard')