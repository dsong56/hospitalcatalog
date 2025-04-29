from django.shortcuts import redirect, render, HttpResponseRedirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.mixins import LoginRequiredMixin
from django.utils.decorators import method_decorator
from django.core.exceptions import PermissionDenied
from django.contrib.auth.models import Group
from django.urls import reverse, reverse_lazy
from django.contrib import messages
from django.views import generic
from django.contrib.auth.models import Group, User
from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages
from . import forms
from django import forms
from .forms import EquipmentForm, LocationForm, TypeForm, DepartmentForm, CollectionForm, ItemReviewForm, ProfileUpdateForm, AddEquipmentToCollectionForm, AddUserToCollectionForm
from .models import UsageHistory, Equipment, Department, Type, Location, Upload, UserProfile, ItemReview, CleanStatus, Collection, UserProfile
from .settings import *
from .utils import sortby_distance
from django.http import HttpResponseBadRequest
import boto3
from django.conf import settings
from django.core.files.storage import default_storage
from django.http import JsonResponse, HttpResponseForbidden
from django.core import serializers
from django.views.decorators.csrf import csrf_protect
from .forms import ProfileUpdateForm
from django.shortcuts import render, redirect
from .forms import EquipmentUsageRequestForm
from django.contrib.auth.decorators import login_required
from django.contrib.auth.decorators import user_passes_test
from django.contrib.auth.models import User
from .models import EquipmentUsageRequest
from django.shortcuts import get_object_or_404
from .models import UsageHistory
from django.shortcuts import render
from .models import EquipmentUsageRequest, UserProfile
from django.shortcuts import get_object_or_404, redirect
from django.http import HttpResponseNotFound
from .models import EquipmentUsageRequest
from functools import wraps
from django.db.models import Q



import logging
logger = logging.getLogger(__name__)

# Create your views here.

def home(request):
    return redirect('account_login')

def medicalequipment(request):
    if request.user.is_authenticated:
        return redirect('role_redirect')
    return render(request, "medicalEquipment.html")

def success(request):
    # Pass the user's username or email to the template
    user = request.user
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
    return render(request, "fail.html")

def is_librarian(user):
    if user.groups.filter(name="Librarian").exists():
        return True
    raise PermissionDenied



def can_user_access_collection(collection, user):
    return collection.shared_users.filter(id=user.id).exists() or collection.is_public or user.groups.filter(name="Librarian").exists()

class UserCanAccessCollectionMixin:
    def dispatch(self, request, *args, **kwargs):
        collection = self.get_object()
        if can_user_access_collection(collection, request.user):
            return super().dispatch(request, *args, **kwargs)
        raise PermissionDenied

def can_user_edit_collection(collection, user):
    return collection.creator == user or user.groups.filter(name="Librarian").exists()

# created with healthy input from chatgpt
def user_can_edit_collection_test(pk_kwarg='pk'):
    def decorator(func):
        @wraps(func)
        def _wrapped(request, *args, **kwargs):
            collection = get_object_or_404(Collection, pk=kwargs[pk_kwarg])
            if can_user_edit_collection(collection, request.user):
                return func(request, *args, **kwargs)
            raise PermissionDenied
        return _wrapped
    return decorator

@login_required
@user_passes_test(is_librarian, login_url='/role-redirect/')
def librarian_dashboard(request):
    user_profile, created = UserProfile.objects.get_or_create(user=request.user)
    usage_history = EquipmentUsageRequest.objects.filter(status='pending')
    patrons = User.objects.filter(groups__name='Patron').exclude(groups__name='Librarian')
    return render(request, "medicalequipment/librarian_dashboard.html", {
        'user_profile': user_profile,
        'usage_history': usage_history,
        'patrons' : patrons,
    })



def is_patron(user):
    if user.groups.filter(name="Patron").exists():
        return True
    raise PermissionDenied

def guest_dashboard(request):
    unassigned = Equipment.objects.filter(collections=None)
    public_collections = Collection.objects.filter(is_public=True)
    public_equipment = Equipment.objects.filter(collections__in=public_collections)
    guest_visible = (unassigned | public_equipment).distinct()

    return render(request, 'medicalequipment/guest_dashboard.html', {
        'equipment': guest_visible
    })


@login_required
def role_based_redirect(request):
    if request.user.is_authenticated:
        if request.user.groups.filter(name='Librarian').exists():
            return redirect('librarian_dashboard')
        elif request.user.groups.filter(name='Patron').exists():
            return redirect('patron_dashboard')
        else:
            patron_group, _ = Group.objects.get_or_create(name='Patron')
            request.user.groups.add(patron_group)
            print(f"User {request.user.username} auto-added to Patron group (Fallback)")
            return redirect('patron_dashboard')
    else:
        return redirect('guest_dashboard')

@login_required
@user_passes_test(is_patron)
def request_usage(request):
    if request.method == 'POST':
        form = EquipmentUsageRequestForm(request.POST)
        if form.is_valid():
            usage_request = form.save(commit=False)
            usage_request.user = request.user
            usage_request.status = 'pending'
            usage_request.save()
            return redirect('view_usage')
    else:
        equipment_id = request.GET.get('equipment_id')
        if equipment_id:
            form = EquipmentUsageRequestForm(initial={'equipment': equipment_id})
        else:
            form = EquipmentUsageRequestForm()
    
    return render(request, 'request_usage.html', {'form': form})



# @login_required
# @user_passes_test(is_patron)
# def add_usage(request):
#     if request.method == 'POST':
#         form = EquipmentUsageRequestForm(request.POST)
#         if form.is_valid():
#             usage = form.save(commit=False)
#             usage.user = request.user
#             usage.status = EquipmentUsageRequest.PENDING
#             usage.save()
#             return redirect('view_usage')
#     else:
#         form = EquipmentUsageRequestForm()
#     return render(request, 'add_usage.html', {'form': form})


def get_unique_filename(s3_client, bucket_name, filename):
    """
    Checks if the filename exists in S3 and modifies it to be unique.
    """
    base, ext = os.path.splitext(filename)
    counter = 1
    new_filename = filename

    while True:
        try:
            s3_client.head_object(Bucket=bucket_name, Key=f"profile-pictures/{new_filename}")
            new_filename = f"{base}_{counter}{ext}"  # Modify filename
            counter += 1
        except s3_client.exceptions.ClientError as e:
            if e.response['Error']['Code'] == "404":
                # File does not exist, safe to use this filename
                return new_filename
            else:
                raise  # Some other error occurred

def upload_file_to_s3(file, filename):
    """
    Uploads a file to S3, ensuring the filename is unique.
    """
    s3_client = boto3.client(
        "s3",
        aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
        aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
        region_name=settings.AWS_S3_REGION_NAME,
    )

    bucket_name = settings.AWS_STORAGE_BUCKET_NAME
    unique_filename = get_unique_filename(s3_client, bucket_name, filename)
    s3_key = f"profile-pictures/{unique_filename}"

    try:
        s3_client.upload_fileobj(file, bucket_name, s3_key)
        file_url = f"https://{bucket_name}.s3.{settings.AWS_S3_REGION_NAME}.amazonaws.com/{s3_key}"
        return file_url

    except Exception as e:
        print("Upload failed:", e)
        return None

# ✅ View Equipment Usage History
@login_required
@user_passes_test(is_patron)
def view_usage(request):
    usage_history = EquipmentUsageRequest.objects.filter(user=request.user)
    return render(request, 'view_usage.html', {'usage_history': usage_history})


@login_required
@user_passes_test(is_patron)
def patron_dashboard(request):
    user_profile, created = UserProfile.objects.get_or_create(user=request.user)
    usage_history = EquipmentUsageRequest.objects.filter(user=request.user)
    return render(request, "medicalequipment/patron_dashboard.html", {
        'user': request.user,
        'user_profile': user_profile,
        'usage_history': usage_history,
    })

def scan_qr(request):
    return render(request, "scan_qr.html")

def UploadPfp(request):
    user_profile, created = UserProfile.objects.get_or_create(user=request.user)
    if request.method == "POST" and request.FILES.get("image_file"):
        image_file = request.FILES["image_file"]
        filename = image_file.name

        # Upload the file
        file_url = upload_file_to_s3(image_file, filename)

        if file_url:
            user_profile.image = file_url
            user_profile.save()
            return role_based_redirect(request)
        else:
            return JsonResponse({"error": "Upload failed"}, status=500)

    return render(request, "upload_profile_picture.html")

@login_required
# def update_profile(request):
#     user = request.user
#     if request.method == 'POST':
#         # Handling the form submission
#         form = ProfileUpdateForm(request.POST, request.FILES, instance=user)
        
#         if form.is_valid():
#             # if profile picture is updated, save it
#             form.save()

#             # if there is a UserProfile model to save other profile details like image
#             profile = UserProfile.objects.get(user=user)
#             if 'profile_picture' in request.FILES:
#                 profile.image = request.FILES['profile_picture']
#                 profile.save()

#             messages.success(request, 'Your profile has been updated!')
#             return redirect('profile_page')  # redirect to profile page after successful update
#     else:
#         form = ProfileUpdateForm(instance=user)

#     return render(request, 'update_profile.html', {'form': form})
def update_profile(request):
    user_profile = UserProfile.objects.get(user=request.user)
    
    if request.method == 'POST':
        form = ProfileUpdateForm(request.POST, request.FILES, instance=user_profile)
        if form.is_valid():
            form.save()
            return render(request, 'profile_page.html', {'user_profile': user_profile})
    else:
        form = ProfileUpdateForm(instance=user_profile)

    return render(request, 'update_profile.html', {'form': form, 'user_profile': user_profile})

@login_required
def image_upload(request):
    if request.method == 'POST':
        image_file = request.FILES['image_file']
        image_type = request.POST['image_type']
        upload = Upload(file=image_file)
        upload.save()
        image_url = upload.file.url
        return render(request, 'upload.html', {
            'image_url': image_url
        })
    return render(request, 'upload.html')


class EquipmentDetailView(generic.detail.DetailView):
    model = Equipment
    template_name = "equipment_detail.html"

class EquipmentListView(generic.ListView):
    model = Equipment
    template_name = 'equipment_list.html'
    context_object_name = 'equipments'

    def get_queryset(self):
        # Filtering
        logger.warning(self.request.user.groups.all())
        queryset = Equipment.objects.all()
        department_id = self.request.GET.get('department', None)
        search_query = self.request.GET.get('search', None)
        location_id = self.request.GET.get('location', None)
        clean_id = self.request.GET.get('clean', None)

        if department_id:
            queryset = queryset.filter(department_id=department_id)
        
        if search_query:
            queryset = queryset.filter(type__name__icontains=search_query)

        if location_id:
            queryset = queryset.filter(location_id=location_id)
        
        if clean_id:
            queryset = queryset.filter(clean_id=clean_id)

        # Filter out private collections
        user = self.request.user
        if not user.is_authenticated or not user.groups.filter(name="Librarian").exists():
            is_public = Q(collections__isnull=True)
            shared_with = Q(collections__shared_users__id__in=[user.id])
            queryset = queryset.filter(is_public | shared_with)

        # Sorting
        sortby = self.request.GET.get('sortby', None)
        self.sortby = sortby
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
        
        # sortby == 'alphabetic'
        else:
            return queryset.order_by('type__name')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['departments'] = Department.objects.all()
        context['locations'] = Location.objects.all()
        context['error_message'] = self.error_message
        context['sortby'] = self.sortby
        return context

def save_and_add_form_to_post_if_new(new_or_existing, form, post_data, post_name):
    if new_or_existing == 'new':
        instance = form.save()
        post_data[post_name] = instance

@login_required
@user_passes_test(is_librarian, login_url='/role-redirect/')
def equipment_create(request):
    if request.method == 'POST':
        # set up forms
        equipment_form = EquipmentForm(request.POST, request.FILES, prefix='equipment')
        type_form = TypeForm(request.POST, prefix='type')
        station_form = LocationForm(request.POST, prefix='station') # bit of a misnomer, station=curr_location
        dropoff_form = LocationForm(request.POST, prefix=('dropoff'))
        department_form = DepartmentForm(request.POST, prefix='department')
        # get whether user wants a new or existing model
        new_or_existing_type = request.POST['new-or-existing-type']
        new_or_existing_station = request.POST['new-or-existing-station']
        new_or_existing_dropoff = request.POST['new-or-existing-dropoff']
        new_or_existing_department = request.POST['new-or-existing-department']
        context = {
            'equipment_form' : equipment_form,
            'type_form' : type_form,
            'station_form' : station_form,
            'dropoff_form' : dropoff_form,
            'department_form' : department_form,
            'new_or_existing_type' : new_or_existing_type,
            'new_or_existing_station' : new_or_existing_station,
            'new_or_existing_dropoff' : new_or_existing_dropoff,
            'new_or_existing_department' : new_or_existing_department,
        }

        # check if any new models are invalid
        if ((new_or_existing_type == 'new' and not type_form.is_valid()) or
            (new_or_existing_station == 'new' and not station_form.is_valid()) or
            (new_or_existing_dropoff == 'new' and not dropoff_form.is_valid()) or
            (new_or_existing_department == 'new' and not department_form.is_valid())):
            return render(request, 'equipment_form.html', context)
        # for every model, if it is new, save it and add it to the post_data (which will be passed into a new equipment_form)
        post_data = request.POST.copy()
        save_and_add_form_to_post_if_new(new_or_existing_type, type_form, post_data, 'equipment-type')
        save_and_add_form_to_post_if_new(new_or_existing_station, station_form, post_data, 'equipment-location')
        save_and_add_form_to_post_if_new(new_or_existing_dropoff, dropoff_form, post_data, 'equipment-dropoff_location')
        save_and_add_form_to_post_if_new(new_or_existing_department, department_form, post_data, 'equipment-department')

        # recreate equipment form with new data. the original equipment_form is still created, since having that saves user progress
        equipment_form = EquipmentForm(post_data, request.FILES, prefix='equipment')
        context['equipment_form'] = equipment_form
        context['new_or_existing_type'] = 'existing'
        context['new_or_existing_station'] = 'existing'
        context['new_or_existing_dropoff'] = 'existing'
        context['new_or_existing_department'] = 'existing'
        if not equipment_form.is_valid():
            return render(request, 'equipment_form.html', context)
        
        equipment = equipment_form.save(commit=False)

        # upload image 
        image_file = equipment_form.cleaned_data['file']
        if image_file:
            filename = image_file.name
            file_url = upload_file_to_s3(image_file, filename)
            if not file_url:
                equipment_form.add_error('file', 'Was not able to upload file')
                return render(request, 'equipment_form.html', context)
            equipment.image = file_url
        
        equipment.save()
        return redirect('equipment_detail', pk=equipment.pk)  # redirect to the equipment list after successful save
    
    context = {
        'equipment_form' : EquipmentForm(prefix='equipment'),
        'type_form' : TypeForm(prefix='type'),
        'station_form' : LocationForm(prefix='station'),
        'dropoff_form' : LocationForm(prefix='dropoff'),
        'department_form' : DepartmentForm(prefix='department'),
        'new_or_existing_type' : 'existing',
        'new_or_existing_station' : 'existing',
        'new_or_existing_dropoff' : 'existing',
        'new_or_existing_department' : 'existing',
    }
    return render(request, 'equipment_form.html', context)

@login_required
@user_passes_test(is_librarian, login_url='/role-redirect/')
def equipment_edit(request, equipment_id):
    # this is mostly copied from equipment_create
    # TODO: find a way to avoid repeating
    equipment = get_object_or_404(Equipment, pk=equipment_id)
    if request.method == 'POST':
        # set up forms
        equipment_form = EquipmentForm(request.POST, request.FILES, prefix='equipment', instance=equipment)
        type_form = TypeForm(request.POST, prefix='type')
        station_form = LocationForm(request.POST, prefix='station') # bit of a misnomer, station=curr_location
        dropoff_form = LocationForm(request.POST, prefix=('dropoff'))
        department_form = DepartmentForm(request.POST, prefix='department')
        # get whether user wants a new or existing model
        new_or_existing_type = request.POST['new-or-existing-type']
        new_or_existing_station = request.POST['new-or-existing-station']
        new_or_existing_dropoff = request.POST['new-or-existing-dropoff']
        new_or_existing_department = request.POST['new-or-existing-department']
        context = {
            'equipment_form' : equipment_form,
            'type_form' : type_form,
            'station_form' : station_form,
            'dropoff_form' : dropoff_form,
            'department_form' : department_form,
            'new_or_existing_type' : new_or_existing_type,
            'new_or_existing_station' : new_or_existing_station,
            'new_or_existing_dropoff' : new_or_existing_dropoff,
            'new_or_existing_department' : new_or_existing_department,
            'equipment': equipment,
        }

        # check if any new models are invalid
        if ((new_or_existing_type == 'new' and not type_form.is_valid()) or
            (new_or_existing_station == 'new' and not station_form.is_valid()) or
            (new_or_existing_dropoff == 'new' and not dropoff_form.is_valid()) or
            (new_or_existing_department == 'new' and not department_form.is_valid())):
            return render(request, 'equipment_form.html', context)
        # for every model, if it is new, save it and add it to the post_data (which will be passed into a new equipment_form)
        post_data = request.POST.copy()
        save_and_add_form_to_post_if_new(new_or_existing_type, type_form, post_data, 'equipment-type')
        save_and_add_form_to_post_if_new(new_or_existing_station, station_form, post_data, 'equipment-location')
        save_and_add_form_to_post_if_new(new_or_existing_dropoff, dropoff_form, post_data, 'equipment-dropoff_location')
        save_and_add_form_to_post_if_new(new_or_existing_department, department_form, post_data, 'equipment-department')

        # recreate equipment form with new data. the original equipment_form is still created, since having that saves user progress
        equipment_form = EquipmentForm(post_data, request.FILES, prefix='equipment', instance=equipment)
        context['equipment_form'] = equipment_form
        context['new_or_existing_type'] = 'existing'
        context['new_or_existing_station'] = 'existing'
        context['new_or_existing_dropoff'] = 'existing'
        context['new_or_existing_department'] = 'existing'
        if not equipment_form.is_valid():
            return render(request, 'equipment_form.html', context)
        
        equipment = equipment_form.save(commit=False)

        # upload image 
        image_file = equipment_form.cleaned_data['file']
        if image_file:
            filename = image_file.name
            file_url = upload_file_to_s3(image_file, filename)
            if not file_url:
                equipment_form.add_error('file', 'Was not able to upload file')
                return render(request, 'equipment_form.html', context)
            equipment.image = file_url
        
        equipment.save()
        return redirect('equipment_detail', pk=equipment.pk)  # redirect to the equipment list after successful save
    
    equipment_form = EquipmentForm(prefix='equipment', instance=equipment)
    context = {
        'equipment_form' : equipment_form,
        'type_form' : TypeForm(prefix='type'),
        'station_form' : LocationForm(prefix='station'),
        'dropoff_form' : LocationForm(prefix='dropoff'),
        'department_form' : DepartmentForm(prefix='department'),
        'new_or_existing_type' : 'existing',
        'new_or_existing_station' : 'existing',
        'new_or_existing_dropoff' : 'existing',
        'new_or_existing_department' : 'existing',
        'equipment': equipment,
    }
    return render(request, 'equipment_form.html', context)

@login_required
@user_passes_test(is_librarian, login_url='/role-redirect/')
def equipment_delete(request, equipment_id):
    # much of this is copied from collection_delete
    # this design is maybe not that RESTful, but I think it is ok for now 
    equipment = get_object_or_404(Equipment, pk=equipment_id)
    if request.method == 'POST':
        equipment.delete()
        messages.success(request, "Equipment deleted successfully.")
        return redirect('equipment_list')
    return render(request, 'equipment_delete.html', {'equipment': equipment})

class DepartmentCreateView(generic.CreateView):
    model = Department
    template_name = 'department_form.html'
    fields = ['name']
    success_url = reverse_lazy('librarian_dashboard')

class TypeCreateView(generic.CreateView):
    model = Type
    template_name = 'type_form.html'
    fields = ['name', 'description']
    success_url = reverse_lazy('librarian_dashboard')

class LocationCreateView(generic.CreateView):
    model = Location
    template_name = 'location_form.html'
    fields = ['name', 'latitude', 'longitude', 'floor']
    success_url = reverse_lazy('librarian_dashboard')

@login_required
def create_collection(request):
    if request.method == 'POST':
        form = CollectionForm(request.POST, user=request.user)
        logger.warning('hi', form.is_valid(), form.cleaned_data.keys())
        if form.is_valid():
            logger.warning('hi2')
            collection = form.save(commit=False)
            collection.creator = request.user
            collection.save()
            return redirect('collection_list')
    else:
        form = CollectionForm(user=request.user)
    return render(request, 'collection_form.html', {'form': form})

@login_required
@user_can_edit_collection_test()
def edit_collection(request, pk):
    collection = get_object_or_404(Collection, pk=pk)
    form = CollectionForm(request.POST or None, instance=collection, user=request.user)
    if form.is_valid():
        form.save()
        return redirect('collection_list')
    return render(request, 'collection_form.html', {'form': form})

@login_required
@user_can_edit_collection_test()
def delete_collection(request, pk):
    collection = get_object_or_404(Collection, pk=pk)
    if request.method == 'POST':
        collection.delete()
        messages.success(request, "Collection deleted successfully.")
        return redirect('collection_list')
    return render(request, 'confirm_delete.html', {'collection': collection})

class CollectionListView(LoginRequiredMixin, generic.ListView):
    model = Collection
    template_name = 'collection_list.html'
    context_object_name = 'collections'

    def get_queryset(self):
        queryset = Collection.objects.all()
        search_query = self.request.GET.get('search', None)
        if search_query:
            queryset = queryset.filter(name__icontains=search_query)
        return queryset
    
    def post(self, request, *args, **kwargs):
        requesting_user_id, collection_pk = request.POST['request_access'].split(',')
        requesting_user = get_object_or_404(User, id=requesting_user_id)
        collection = get_object_or_404(Collection, pk=collection_pk)
        if not requesting_user in collection.shared_users.all() and not requesting_user in collection.requesting_users.all():
            collection.requesting_users.add(requesting_user)
        return redirect('collection_list')

class CollectionDetailView(LoginRequiredMixin, UserCanAccessCollectionMixin, generic.DetailView):
    model = Collection
    template_name = 'collection_detail.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        queryset = self.get_object().items.all()
        search_query = self.request.GET.get('search', None)
        if search_query:
            queryset = queryset.filter(type__name__icontains=search_query)
        context['items'] = queryset
        return context
    
    def post(self, request, *args, **kwargs):
        pk = kwargs.get('pk')
        collection = self.get_object()
        item_pk = request.POST['delete_item']
        item = collection.items.get(id=item_pk)
        collection.items.remove(item) 
        return redirect('detail_collection', pk=pk)
            

@login_required
@user_can_edit_collection_test()
def collection_add_item(request, pk):
    collection = get_object_or_404(Collection, pk=pk)
    if request.method == 'POST':
        add_item_form = AddEquipmentToCollectionForm(request.POST, collection=collection, prefix='add')
        if add_item_form.is_valid():
            add_item_form.save()
            return redirect('detail_collection', pk=pk)
    else:
        add_item_form = AddEquipmentToCollectionForm(collection=collection, prefix='add')

    return render(request, 'collection_add_item.html', {
        'add_item_form': add_item_form,
        'collection': collection
    })

@login_required
@user_can_edit_collection_test()
def collection_add_users(request, pk):
    collection = get_object_or_404(Collection, pk=pk)
    if request.method == 'POST' and 'delete_user' in request.POST:
        user_pk = request.POST['delete_user']
        logger.warning(collection.shared_users.all())
        user = collection.shared_users.get(id=user_pk)
        collection.shared_users.remove(user)
        # this causes some problems with the back button; possibly use HttpResponseRedirect instead 
        return redirect('add_users_collection', pk=pk)
        
    if request.method == 'POST' and 'add_user_form' in request.POST:
        add_user_form = AddUserToCollectionForm(request.POST, collection=collection, prefix='add')
        if add_user_form.is_valid():
            add_user_form.save()
            return redirect('add_users_collection', pk=pk)
    else:
        add_user_form = AddUserToCollectionForm(collection=collection, prefix='add')

    if request.method == 'POST' and 'request_approve' in request.POST:
        user_pk = request.POST['request_approve']
        user = User.objects.get(id=user_pk)
        collection.shared_users.add(user)
        collection.requesting_users.remove(user)
        return redirect('add_users_collection', pk=pk)
    
    if request.method == 'POST' and 'request_deny' in request.POST:
        user_pk = request.POST['request_deny']
        user = User.objects.get(id=user_pk)
        collection.requesting_users.remove(user)
        return redirect('add_users_collection', pk=pk)

    return render(request, 'collection_add_users.html', {
        'add_user_form': add_user_form,
        'collection': collection
    })

@csrf_protect
def equipment_detail(request, pk):
    equipment = get_object_or_404(Equipment, pk=pk)
    reviews = equipment.reviews.order_by('-created_at')
    collections = equipment.collections.all()
    if request.method == 'POST':
        if not request.user.is_authenticated:
            return redirect('account_login')  # or return 403 if you prefer

        form = ItemReviewForm(request.POST, prefix='review')
        if form.is_valid():
            review = form.save(commit=False)
            review.equipment = equipment
            review.user = request.user
            review.save()
            return redirect('equipment_detail', pk=equipment.pk)
        
    else:
        form = ItemReviewForm(prefix='review')

    return render(request, 'equipment_detail.html', {
        'equipment': equipment,
        'reviews': reviews,
        'form': form,
        'collections': collections,
    })

@csrf_protect
def guest_equipment_detail(request, pk):
    equipment = get_object_or_404(Equipment, pk=pk)
    
    # Only show public collections this equipment is part of
    collections = equipment.collections.filter(is_public=True)

    return render(request, 'medicalequipment/guest_equipment_detail.html', {
        'equipment': equipment,
        'collections': collections,
    })

@login_required
def update_equipment_status(request, equipment_id):
    equipment = get_object_or_404(Equipment, id=equipment_id)

    logger.warning(request.POST)
    if not request.user.groups.filter(name="Librarian").exists():  # only librarians can update status of Clean/Unclean
        return redirect('equipment_detail', equipment_id=equipment.id)

    # if request.method == "POST":
    #     form = EquipmentForm(request.POST, instance=equipment)
    #     if form.is_valid():
    #         form.save()
    #         return redirect('equipment_detail', equipment_id=equipment.id)
    # else:
    #     form = EquipmentForm(instance=equipment)

    # do we need something like a form here for security or not?
    if request.method == "POST" and request.POST['clean_status']:
        if request.POST['clean_status'] == 'on':
            equipment.clean_status = True
        elif request.POST['clean_status'] == 'off':
            equipment.clean_status = False
        equipment.save()

    return redirect('equipment_detail', pk=equipment_id)

@login_required
def delete_review(request, review_id):
    review = get_object_or_404(ItemReview, pk=review_id)
    
    if review.user != request.user:
        return HttpResponseForbidden("You can only delete your own reviews.")

    equipment_id = review.equipment.id
    review.delete()
    return redirect('equipment_detail', pk=equipment_id)


@login_required
def delete_usage(request, usage_id):
    print(f"Attempting to delete usage with ID: {usage_id}")
    usage_request = get_object_or_404(EquipmentUsageRequest, id=usage_id, user=request.user)
    print(f"Found usage: {usage_request}")

    if request.method == 'POST':
        usage_request.delete()
        print(f"Usage with ID: {usage_id} deleted")
        return redirect('patron_dashboard')

    return render(request, 'confirm_delete_usage.html', {'usage_request': usage_request})

@login_required
def profile_page(request):
    user_profile = UserProfile.objects.get(user=request.user)
    return render(request, 'profile_page.html', {'user_profile': user_profile})
    
# provide user role context
def is_librarian(request):
    user = request.user
    is_librarian = False
    if user.is_authenticated and user.groups.filter(name="Librarian").exists():
        is_librarian = True
    return {'is_librarian': is_librarian}




@login_required
@user_passes_test(is_librarian)
def review_usage_requests(request):
    usage_requests = EquipmentUsageRequest.objects.filter(status=EquipmentUsageRequest.PENDING)

    if request.method == 'POST':
        request_id = request.POST.get('request_id')
        status = request.POST.get('status')
        usage_request = EquipmentUsageRequest.objects.get(id=request_id)
        usage_request.status = status
        if status == EquipmentUsageRequest.APPROVED:
            usage_request.librarian = request.user
        usage_request.save()
        return redirect('review_usage_requests')

    return render(request, 'review_usage_requests.html', {'usage_requests': usage_requests})


def approve_request(request, request_id):
    usage_request = get_object_or_404(EquipmentUsageRequest, id=request_id)
    if request.user.groups.filter(name='Librarian').exists():
        usage_request.status = 'approved'
        usage_request.librarian = request.user
        usage_request.save()
    return redirect('librarian_dashboard')

def reject_request(request, request_id):
    usage = get_object_or_404(EquipmentUsageRequest, id=request_id)
    if request.user.groups.filter(name='Librarian').exists():
        usage.status = 'rejected'
        usage.librarian = request.user
        usage.save()
    return redirect('librarian_dashboard')


def promote_user(request, user_id):
    target = get_object_or_404(User, id=user_id)
    print(f"Attempting to promote user: {target.username} (ID: {user_id})")

    librarian_group, _ = Group.objects.get_or_create(name='Librarian')
    print(f"Before promotion: {[g.name for g in target.groups.all()]}")

    if not target.groups.filter(name='Librarian').exists():
        target.groups.add(librarian_group)
        target.save()  # Not always required, but sometimes helps in dev
        print(f"After promotion: {[g.name for g in target.groups.all()]}")
        messages.success(request, f"{target.username} is now a Librarian.")
    else:
        print(f"{target.username} is already a Librarian.")

    return redirect('librarian_dashboard')
