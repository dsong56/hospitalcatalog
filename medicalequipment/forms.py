from django import forms
# from gunicorn.config import User

from . import models
from .models import UsageHistory, Equipment, Department, Type, Location, Collection, ItemReview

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

class LocationForm(forms.ModelForm):
    class Meta:
        model = Location
        fields = ['name', 'longitude', 'latitude', 'floor']

class UsageHistoryForm(forms.ModelForm):
    class Meta:
        model = UsageHistory
        fields = ['equipment', 'start_time', 'end_time', 'returned_condition']
        widgets = {
            'equipment': forms.Select(attrs={'class': 'form-control', 'id': 'id_equipment'}),
            'start_time': forms.DateTimeInput(attrs={'class': 'form-control', 'id': 'id_start_time', 'type': 'datetime-local'}),
            'end_time': forms.DateTimeInput(attrs={'class': 'form-control', 'id': 'id_end_time', 'type': 'datetime-local'}),
            'returned_condition': forms.Select(attrs={'class': 'form-control', 'id': 'id_returned_condition'}),  # Dropdown for condition
        }

        
class EquipmentForm(forms.ModelForm):
    file = forms.FileField()
    class Meta:
        model = Equipment
        fields = ['type', 'department', 'location', 'dropoff_location', 'is_checked_out', 'clean_status']

class DepartmentForm(forms.ModelForm):
    class Meta:
        model = Department
        fields = ['name']

class TypeForm(forms.ModelForm):
    class Meta:
        model = Type
        fields = ['name', 'description']

class CollectionForm(forms.ModelForm):
    class Meta:
        model = Collection
        fields = ['name', 'description']

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)

    def save(self, commit=True):
        instance = super().save(commit=False)
        if self.user:
            instance.creator = self.user
        if commit:
            instance.save()
        return instance
    
class AddUserToCollectionForm(forms.Form):
    collection = forms.ModelChoiceField(queryset=Collection.objects.all())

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

class ItemReviewForm(forms.ModelForm):
    class Meta:
        model = ItemReview
        fields = ['rating', 'comment']
