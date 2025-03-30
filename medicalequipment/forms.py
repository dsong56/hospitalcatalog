from django import forms
from .models import UsageHistory, Equipment, Department, Type, Location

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
        fields = ['equipment', 'start_time', 'end_time']
        widgets = {
            'equipment': forms.Select(attrs={'class': 'form-control', 'id': 'id_equipment'}),
            'start_time': forms.DateTimeInput(attrs={'class': 'form-control', 'id': 'id_start_time', 'type': 'datetime-local'}),
            'end_time': forms.DateTimeInput(attrs={'class': 'form-control', 'id': 'id_end_time', 'type': 'datetime-local'}),
        }
        
class EquipmentForm(forms.ModelForm):
    class Meta:
        model = Equipment
        fields = ['type', 'department', 'location', 'dropoff_location', 'is_checked_out']

class DepartmentForm(forms.ModelForm):
    class Meta:
        model = Department
        fields = ['name']

class TypeForm(forms.ModelForm):
    class Meta:
        model = Type
        fields = ['name', 'description']