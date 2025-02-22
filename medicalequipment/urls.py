from django.urls import path
from . import views

app_name = 'medicalequipment'
urlpatterns = [
    path('testlocationsort/', views.testlocationsort, name='testlocationsort'),
]