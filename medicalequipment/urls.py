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
from medicalequipment import views
from . import views
from .views import (medicalequipment, success, fail,
                    role_based_redirect, patron_dashboard,
                    librarian_dashboard, request_usage, review_usage_requests, view_usage,
                    EquipmentListView, equipment_create,
                    DepartmentCreateView, TypeCreateView, delete_usage,
                    LocationCreateView, EquipmentDetailView, UsageHistory,
                    search_equipment_by_qr, UploadPfp, CollectionListView)


urlpatterns = [
    path('', medicalequipment, name='home'),
    path('medicalequipment/', medicalequipment, name='medicalequipment'),
    path('accounts/', include('allauth.urls')),
    path('admin/', admin.site.urls),
    path('fail/', fail, name='fail'),
    path('success/', success, name='success'),
    path("patron/", patron_dashboard, name="patron_dashboard"),
    path("librarian/", librarian_dashboard, name="librarian_dashboard"),
    path('guest', views.guest_dashboard, name='guest_dashboard'),
    path("role-redirect/", role_based_redirect, name="role_redirect"),
    path('view-usage/', view_usage, name='view_usage'),
    path('search/', EquipmentListView.as_view(), name='equipment_list'),
    path('new/', equipment_create, name='equipment_create'),
    path('department/new/', DepartmentCreateView.as_view(), name='department_create'),
    path('type/new/', TypeCreateView.as_view(), name='type_create'),
    path('location/new/', LocationCreateView.as_view(), name='location_create'),
    path('collections/', CollectionListView.as_view(), name='collection_list'),
    path('collections/create/', views.create_collection, name='create_collection'),
    path('collections/<int:pk>/edit/', views.edit_collection, name='edit_collection'),
    path('collections/<int:pk>/delete/', views.delete_collection, name='delete_collection'),
    path('equipment/<int:pk>/', views.equipment_detail, name="equipment_detail"), 
    path('guest/equipment/<int:pk>/', views.guest_equipment_detail, name='guest_equipment_detail'),
    path('scanqr/', search_equipment_by_qr, name="search_equipment_by_qr"),
    path("upload/", UploadPfp, name="upload"),
    path('review/delete/<int:review_id>/', views.delete_review, name='delete_review'),
    path('equipment/<int:equipment_id>/update_status/', views.update_equipment_status, name='update_equipment_status'),
    path('equipment/<int:equipment_id>/edit/', views.equipment_edit, name='equipment_edit'),
    path('equipment/<int:equipment_id>/delete/', views.equipment_delete, name='equipment_delete'),
    path('usage/delete/<int:usage_id>/', views.delete_usage, name='delete_usage'),
    path('collections/<int:pk>/', views.CollectionDetailView.as_view(), name='detail_collection'),
    path('collections/<int:pk>/items/', views.collection_add_item, name='add_item_collection'),
    path('collections/<int:pk>/users/', views.collection_add_users, name='add_users_collection'),
    path('profile/', views.profile_page, name='profile_page'),
    path('update-profile/', views.update_profile, name='update_profile'),
    path('request-usage/', views.request_usage, name='request_usage'),
   # path('review-usage-requests/', views.review_usage_requests, name='review_usage_requests'),
    path('approve-request/<int:request_id>/', views.approve_request, name='approve_request'),
    path('reject-request/<int:request_id>/', views.reject_request, name='reject_request'),
]
