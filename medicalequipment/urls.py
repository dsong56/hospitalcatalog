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
from django.urls import path
from . import views
from .views import (medicalequipment, success, fail,
                    role_based_redirect, patron_dashboard,
                    librarian_dashboard, add_usage, view_usage,
                    EquipmentListView, equipment_create,
                    DepartmentCreateView, TypeCreateView,
                    LocationCreateView, EquipmentDetailView,
                    search_equipment_by_qr, UploadPfp)


urlpatterns = [
    path('', medicalequipment, name='home'),
    path('medicalequipment/', medicalequipment, name='medicalequipment'),
    path('accounts/', include('allauth.urls')),
    path('admin/', admin.site.urls),
    path('fail/', fail, name='fail'),
    path('success/', success, name='success'),
    path("patron/", patron_dashboard, name="patron_dashboard"),
    path("librarian/", librarian_dashboard, name="librarian_dashboard"),
    path("role-redirect/", role_based_redirect, name="role_redirect"),
    path('add-usage/', add_usage, name='add_usage'),
    path('view-usage/', view_usage, name='view_usage'),
    path('search/', EquipmentListView.as_view(), name='equipment_list'),
    path('new/', equipment_create, name='equipment_create'),
    path('department/new/', DepartmentCreateView.as_view(), name='department_create'),
<<<<<<< HEAD
    path('make/new/', MakeCreateView.as_view(), name='make_create'),
    path('collections/create/', views.create_collection, name='create_collection'),
    path('collections/<int:pk>/edit/', views.edit_collection, name='edit_collection'),
    path('collections/', views.collection_list, name='collection_list'),
    path('collections/<int:pk>/delete/', views.delete_collection, name='delete_collection'),
=======
    path('type/new/', TypeCreateView.as_view(), name='type_create'),
>>>>>>> 6ce9e1cbc10941d229ff5fb769c961dd5d4d1203
    path('location/new/', LocationCreateView.as_view(), name='location_create'),
    path('<int:pk>/', EquipmentDetailView.as_view(), name="equipment_detail"), 
    path('scanqr/', search_equipment_by_qr, name="search_equipment_by_qr"),
    path("upload/", UploadPfp, name="upload")
]

