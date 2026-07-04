from django.contrib.auth.decorators import user_passes_test
from django.core.exceptions import PermissionDenied


def admin_required(function=None):
    actual_decorator = user_passes_test(
        lambda u: u.is_authenticated and u.is_staff,
        login_url= 'accounts:login',
        redirect_field_name=None
    )
    
    if function:
        return actual_decorator(function)
    return actual_decorator

def receptionist_required(function=None):
    actual_decorator= user_passes_test(
    lambda u: u.is_authenticated and u.role == 'admin' or u.role == 'receptionist',
    login_url ='accounts:login',
    redirect_field_name =None
    )
    if function:
        return actual_decorator(function)
    return actual_decorator


def customer_required(function=None):
    actual_decorator = user_passes_test(
        lambda u: u.is_authenticated and u.role == 'customer',
        login_url='accounts:login',
        redirect_field_name=None
    )
    if function:
        return actual_decorator(function)
    return actual_decorator