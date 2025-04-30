from django import forms
# from gunicorn.config import User

from . import models
from django.contrib.auth.models import User
from django import forms
from .models import UsageHistory, Equipment, Department, Type, Location, Collection, ItemReview, UserProfile, EquipmentUsageRequest
from django.core.exceptions import ValidationError

import logging
logger = logging.getLogger(__name__)

class EquipmentSelectWidget(forms.widgets.Select):
    template_name = "widgets/equipment_widget.html"
class SortForm(forms.Form):
    sort_type = forms.ChoiceField(
        label='Sort by',
        choices=[
            ('STK', 'Sort by greatest stock'),
            ('LOC', 'Sort by nearest'),
        ],
    )
    latitude = forms.FloatField()
    longitude = forms.FloatField()

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if 'sort_type' in self.data and self.data.get('sort_type') == 'LOC':
            self.fields['latitude'].required = True
            self.fields['longitude'].required = True

class EquipmentUsageRequestForm(forms.ModelForm):
    class Meta:
        model = EquipmentUsageRequest
        fields = ['equipment', 'start_time', 'end_time']
        widgets = {
            'equipment': EquipmentSelectWidget()
        }

    start_time = forms.DateTimeField(widget=forms.DateTimeInput(attrs={'type': 'datetime-local'}))
    end_time = forms.DateTimeField(widget=forms.DateTimeInput(attrs={'type': 'datetime-local'}))

    def save(self, commit=True):
        usage_request = super().save(commit=False)
        usage_request.status = EquipmentUsageRequest.PENDING
        if commit:
            usage_request.save()
        return usage_request


class LocationForm(forms.ModelForm):
    class Meta:
        model = Location
        fields = ['name', 'longitude', 'latitude', 'floor']

class UsageHistoryForm(forms.ModelForm):
    class Meta:
        model = UsageHistory
        fields = ['equipment', 'start_time', 'end_time']
        widgets = {
            'equipment': forms.Select(attrs={'class': 'form-control', 'id': 'id_equipment'}),
            'start_time': forms.DateTimeInput(attrs={'class': 'form-control', 'id': 'id_start_time', 'type': 'datetime-local'}),
            'end_time': forms.DateTimeInput(attrs={'class': 'form-control', 'id': 'id_end_time', 'type': 'datetime-local'}),
        }

        
class EquipmentForm(forms.ModelForm):
    file = forms.FileField(required=False, label='Image File', label_suffix='')
    class Meta:
        model = Equipment
        fields = ['type', 'department', 'location', 'dropoff_location', 'is_checked_out', 'clean_status']
        labels = {
            'clean_status': 'Clean'
        }

class DepartmentForm(forms.ModelForm):
    class Meta:
        model = Department
        fields = ['name']

class TypeForm(forms.ModelForm):
    class Meta:
        model = Type
        fields = ['name', 'description']
        widgets = {
            'description': forms.Textarea(attrs={'rows':3})
        }

class CollectionForm(forms.ModelForm):
    class Meta:
        model = Collection
        fields = ['name', 'description', 'is_public']

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        self.fields['is_public'].initial = True
        self.is_librarian = self.user and self.user.groups.filter(name="Librarian").exists()
        if not self.is_librarian:
            self.fields['is_public'].disabled = True

    def save(self, commit=True):
        instance = super().save(commit=False)
        if self.user:
            instance.creator = self.user
        if commit:
            instance.save()
        return instance
    
    def clean_is_public(self):
        is_public = self.cleaned_data['is_public']
        if not self.is_librarian and not is_public:
            raise ValidationError('Patrons are not allowed to create private collections')
        return is_public

    
def validate_in_no_other_private_collections(equipment):
    logger.warning(equipment.collections.all())
    if equipment.collections.filter(is_public=False).exists():
        raise ValidationError('This piece of equipment is already in a private collection')

class AddCollectionToEquipmentForm(forms.Form):
    collection = forms.ModelChoiceField(queryset=Collection.objects.all(), validators=[validate_in_no_other_private_collections])

    def __init__(self, *args, **kwargs):
        self.equipment = kwargs.pop('equipment', None)
        super().__init__(*args, **kwargs)

    def save(self, commit=True):
        instance = self.cleaned_data['collection']
        if self.equipment:
            instance.items.add(self.equipment)
        if commit:
            instance.save()
        return instance

class RemoveCollectionFromEquipmentForm(forms.Form):
    collection = forms.ModelChoiceField(queryset=Collection.objects.none())

    def __init__(self, *args, **kwargs):
        self.equipment = kwargs.pop('equipment', None)
        super().__init__(*args, **kwargs)
        if self.equipment:
            self.fields['collection'].queryset = self.equipment.collections.all()

    def save(self, commit=True):
        instance = self.cleaned_data['collection']
        if self.equipment:
            instance.items.remove(self.equipment)
        if commit:
            instance.save()
        return instance
    
class AddEquipmentToCollectionForm(forms.Form):
    equipment = forms.ModelChoiceField(queryset=Equipment.objects.all(), validators=[validate_in_no_other_private_collections], widget=EquipmentSelectWidget())

    def __init__(self, *args, **kwargs):
        self.collection = kwargs.pop('collection', None)
        super().__init__(*args, **kwargs)

    def save(self, commit=True):
        equipment = self.cleaned_data['equipment']
        if self.collection:
            self.collection.items.add(equipment)
        if commit:
            self.collection.save()
        return self.collection
    
class AddUserToCollectionForm(forms.Form):
    user = forms.ModelChoiceField(queryset=User.objects.all())

    def __init__(self, *args, **kwargs):
        self.collection = kwargs.pop('collection', None)
        super().__init__(*args, **kwargs)

    def save(self, commit=True):
        user = self.cleaned_data['user']
        if self.collection:
            self.collection.shared_users.add(user)
        if commit:
            self.collection.save()
        return self.collection

class ItemReviewForm(forms.ModelForm):
    class Meta:
        model = ItemReview
        fields = ['rating', 'comment']

class ProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name']

class UserProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ['image']