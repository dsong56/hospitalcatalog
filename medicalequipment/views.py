from django.shortcuts import render

def medicalequipment(request):
    return render(request, "medicalEquipment.html");

def success(request):
    return render(request, "success.html");

def fail(request):
    return render(request, "fail.html");