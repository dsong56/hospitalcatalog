from django.urls import path
from .views import EquipmentListView, EquipmentCreateView, DepartmentCreateView

urlpatterns = [
    path('search/', EquipmentListView.as_view(), name='equipment_list'),
    path('new/', EquipmentCreateView.as_view(), name='equipment_create'),
    path('department/new/', DepartmentCreateView.as_view(), name='department_create')
]
