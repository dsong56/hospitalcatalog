from django.contrib import admin
from django.urls import path
from . import views

urlpatterns = [
    path('medicalequipment/', views.medicalequipment, name='medicalequipment'),
    path('admin/', admin.site.urls),
    # path('oauth/callback/', views.oauth_callback, name='oauth_callback'),
    path('medicalequipment/oauth/callback/', views.oauth_callback, name='oauth_callback'),
    path('login/', views.login_view, name='login'),
    path('librarian_dashboard/', views.librarian_dashboard, name='librarian_dashboard'),
    path('patron_dashboard/', views.patron_dashboard, name='patron_dashboard'),
]