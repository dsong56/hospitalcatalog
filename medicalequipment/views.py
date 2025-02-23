from django.shortcuts import render

def medicalequipment(request):
    return render(request, "medicalEquipment.html");

def success(request):
    # Pass the user's username or email to the template
    user = request.user;
    print(f"User Information:\nUsername: {user.username}")
    print(f"Email: {user.email}")
    print(f"First Name: {user.first_name}")
    print(f"Last Name: {user.last_name}")
    print(f"Is Active: {user.is_active}")
    print(f"Is Superuser: {user.is_superuser}")
    print(f"Date Joined: {user.date_joined}")
    context = {
        'user' : request.user.username,
        'email' : request.user.email
    }
    return render(request, 'success.html', context)

def fail(request):
    return render(request, "fail.html");