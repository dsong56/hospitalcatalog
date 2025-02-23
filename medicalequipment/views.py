from django.views import generic
from django.urls import reverse_lazy
from django.shortcuts import render
from .models import Equipment, Department

class EquipmentListView(generic.ListView):
    model = Equipment
    template_name = 'equipment_list.html'
    context_object_name = 'equipments'

    def get_queryset(self):
        queryset = Equipment.objects.all()
        department_id = self.request.GET.get('department', None)
        search_query = self.request.GET.get('search', None)
        location_query = self.request.GET.get('location', None)

        if department_id:
            queryset = queryset.filter(department_id=department_id)
        
        if search_query:
            queryset = queryset.filter(name__icontains=search_query)

        if location_query:
            queryset = queryset.filter(location__icontains=location_query)

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['departments'] = Department.objects.all()
        return context

class EquipmentCreateView(generic.CreateView):
    model = Equipment
    template_name = 'equipment_form.html'
    fields = ['name', 'department', 'location', 'is_checked_out']
    success_url = reverse_lazy('equipment_list')

class DepartmentCreateView(generic.CreateView):
    model = Department
    template_name = 'department_form.html'
    fields = ['name']
    success_url = reverse_lazy('equipment_list')