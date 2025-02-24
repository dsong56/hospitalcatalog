lfrom django.urls import path
from .views import EquipmentListView, EquipmentCreateView, DepartmentCreateView

urlpatterns = [
    path('medicalequipment/search/', EquipmentListView.as_view(), name='equipment_list'),
    path('medicalequipment/new/', EquipmentCreateView.as_view(), name='equipment_create'),
    path('medicalequipment/department/new/', DepartmentCreateView.as_view(), name='department_create')
]
