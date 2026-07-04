from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.contrib import messages
from django.db.models import Q

# Use the custom user model
User = get_user_model()

def is_admin(user):
    return user.is_authenticated and user.is_superuser

@login_required
@user_passes_test(is_admin)
def staff_list(request):
    search_query = request.GET.get('search', '')
    
    if search_query:
        staff_users = User.objects.filter(
            Q(is_staff=True) & (
                Q(username__icontains=search_query) |
                Q(first_name__icontains=search_query) |
                Q(last_name__icontains=search_query) |
                Q(email__icontains=search_query)
            )
        ).order_by('-created_at')  # Changed from date_joined to created_at
    else:
        staff_users = User.objects.filter(is_staff=True).order_by('-created_at')  # Changed from date_joined to created_at
    
    context = {
        'staff_list': staff_users,
        'search_query': search_query,
        'total_staff': staff_users.count(),
    }
    return render(request, 'staff/staff_list.html', context)

@login_required
@user_passes_test(is_admin)
def staff_create(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        password = request.POST.get('password')
        password_confirm = request.POST.get('password_confirm')
        role = request.POST.get('role')
        phone = request.POST.get('phone', '')
        address = request.POST.get('address', '')
        
        if password != password_confirm:
            messages.error(request, 'Passwords do not match.')
            return render(request, 'staff/staff_create.html')
        
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists.')
            return render(request, 'staff/staff_create.html')
        
        if User.objects.filter(email=email).exists():
            messages.error(request, 'Email already exists.')
            return render(request, 'staff/staff_create.html')
        
        # Create user with CustomUser fields
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name,
            phone=phone,
            address=address,
            role=role if role else 'staff'
        )
        user.is_staff = True
        
        if role == 'admin':
            user.is_superuser = True
            user.is_staff = True
        elif role == 'manager':
            group, _ = Group.objects.get_or_create(name='Manager')
            user.groups.add(group)
        elif role == 'receptionist':
            group, _ = Group.objects.get_or_create(name='Receptionist')
            user.groups.add(group)
        elif role == 'staff':
            group, _ = Group.objects.get_or_create(name='Staff')
            user.groups.add(group)
        
        user.save()
        messages.success(request, f'Staff member {username} created successfully.')
        return redirect('staff:staff_list')
    
    return render(request, 'staff/staff_create.html')

@login_required
@user_passes_test(is_admin)
def staff_detail(request, pk):
    staff_member = get_object_or_404(User, pk=pk)
    
    user_groups = staff_member.groups.all()
    role = 'Staff'
    if staff_member.is_superuser:
        role = 'Administrator'
    elif user_groups.filter(name='Manager').exists():
        role = 'Manager'
    elif user_groups.filter(name='Receptionist').exists():
        role = 'Receptionist'
    
    context = {
        'staff': staff_member,
        'role': role,
        'groups': user_groups,
    }
    return render(request, 'staff/staff_detail.html', context)

@login_required
@user_passes_test(is_admin)
def staff_edit(request, pk):
    staff_member = get_object_or_404(User, pk=pk)
    
    if request.method == 'POST':
        staff_member.username = request.POST.get('username', staff_member.username)
        staff_member.email = request.POST.get('email', staff_member.email)
        staff_member.first_name = request.POST.get('first_name', staff_member.first_name)
        staff_member.last_name = request.POST.get('last_name', staff_member.last_name)
        staff_member.is_active = request.POST.get('is_active') == 'on'
        staff_member.phone = request.POST.get('phone', staff_member.phone)
        staff_member.address = request.POST.get('address', staff_member.address)
        
        role = request.POST.get('role')
        staff_member.groups.clear()
        
        if role == 'admin':
            staff_member.is_superuser = True
            staff_member.is_staff = True
        else:
            staff_member.is_superuser = False
            staff_member.is_staff = True
            if role == 'manager':
                group, _ = Group.objects.get_or_create(name='Manager')
                staff_member.groups.add(group)
            elif role == 'receptionist':
                group, _ = Group.objects.get_or_create(name='Receptionist')
                staff_member.groups.add(group)
            elif role == 'staff':
                group, _ = Group.objects.get_or_create(name='Staff')
                staff_member.groups.add(group)
        
        staff_member.save()
        messages.success(request, f'Staff member {staff_member.username} updated successfully.')
        return redirect('staff:staff_detail', pk=staff_member.pk)
    
    user_groups = staff_member.groups.all()
    current_role = 'staff'
    if staff_member.is_superuser:
        current_role = 'admin'
    elif user_groups.filter(name='Manager').exists():
        current_role = 'manager'
    elif user_groups.filter(name='Receptionist').exists():
        current_role = 'receptionist'
    
    context = {
        'staff': staff_member,
        'current_role': current_role,
    }
    return render(request, 'staff/staff_edit.html', context)

@login_required
@user_passes_test(is_admin)
def staff_delete(request, pk):
    staff_member = get_object_or_404(User, pk=pk)
    
    if request.method == 'POST':
        username = staff_member.username
        staff_member.delete()
        messages.success(request, f'Staff member {username} deleted successfully.')
        return redirect('staff:staff_list')
    
    context = {
        'staff': staff_member,
    }
    return render(request, 'staff/staff_confirm_delete.html', context)
