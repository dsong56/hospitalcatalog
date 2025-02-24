"""
URL configuration for medicalequipment project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.contrib import admin
from django.urls import path, include
from .views import medicalequipment, success, fail, testlocationsort, role_based_redirect, patron_dashboard, librarian_dashboard, add_usage, view_usage, EquipmentListView, EquipmentCreateView, DepartmentCreateView


urlpatterns = [
    path('', medicalequipment, name='home'),
    path('medicalequipment/', medicalequipment, name='medicalequipment'),
    path('accounts/', include('allauth.urls')),
    path('admin/', admin.site.urls),
    path('medicalequipment/fail', fail, name='fail'),
    path('medicalequipment/success', success, name='success'),
    path('medicalequipment/testlocationsort', testlocationsort, name='testlocationsort'),
    path("patron/", patron_dashboard, name="patron_dashboard"),
    path("librarian/", librarian_dashboard, name="librarian_dashboard"),
    path("role-redirect/", role_based_redirect, name="role_redirect"),
    path('add-usage/', add_usage, name='add_usage'),
    path('view-usage/', view_usage, name='view_usage'),
    path('medicalequipment/search/', EquipmentListView.as_view(), name='equipment_list'),
    path('medicalequipment/new/', EquipmentCreateView.as_view(), name='equipment_create'),
    path('medicalequipment/department/new/', DepartmentCreateView.as_view(), name='department_create')
]

