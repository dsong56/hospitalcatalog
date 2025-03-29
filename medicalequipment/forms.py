from django import forms
from .models import UsageHistory, Equipment, Department, Collection


class CollectionForm(forms.ModelForm):
    class Meta:
        model = Collection
        fields = ['name', 'description', 'is_public']

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        if user and hasattr(user, 'userprofile') and user.userprofile.role == 'patron':
            self.fields['is_public'].disabled = True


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
        fields = ['make', 'department', 'location', 'dropoff_location', 'is_checked_out']

class DepartmentForm(forms.ModelForm):
    class Meta:
        model = Department
        fields = ['name']