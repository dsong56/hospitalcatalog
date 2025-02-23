from django import forms
from .models import Equipment, Department

class EquipmentForm(forms.ModelForm):
    class Meta:
        model = Equipment
        fields = ['name', 'department', 'location', 'is_checked_out']

class DepartmentForm(forms.ModelForm):
    class Meta:
        model = Department
        fields = ['name']