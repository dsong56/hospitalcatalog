from django import forms
from django.db import models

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

class LocationForm(forms.Form):
    latitude = forms.FloatField()
    longitude = forms.FloatField()


from .models import Equipment, Department

class EquipmentForm(forms.ModelForm):
    class Meta:
        model = Equipment
        fields = ['name', 'department', 'location', 'is_checked_out']

class DepartmentForm(forms.ModelForm):
    class Meta:
        model = Department
        fields = ['name']
