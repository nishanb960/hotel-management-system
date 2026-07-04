from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Customer

@login_required
def customer_list(request):
    customers = Customer.objects.all()
    return render(request, 'customers/customer_list.html', {'customers': customers})

@login_required
def customer_detail(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    return render(request, 'customers/customer_detail.html', {'customer': customer})

@login_required
def customer_create(request):
    if request.method == 'POST':
        messages.success(request, 'Customer created successfully!')
        return redirect('customers:customer_list')
    return render(request, 'customers/customer_form.html')

@login_required
def customer_edit(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    if request.method == 'POST':
        messages.success(request, 'Customer updated successfully!')
        return redirect('customers:customer_list')
    return render(request, 'customers/customer_form.html', {'customer': customer})

@login_required
def customer_delete(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    if request.method == 'POST':
        customer.delete()
        messages.success(request, 'Customer deleted successfully!')
        return redirect('customers:customer_list')
    return render(request, 'customers/customer_confirm_delete.html', {'customer': customer})

@login_required
def customer_bookings(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    return render(request, 'customers/customer_bookings.html', {'customer': customer})

@login_required
def add_document(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    return render(request, 'customers/add_document.html', {'customer': customer})

@login_required
def add_feedback(request, pk=None):
    return render(request, 'customers/add_feedback.html')

@login_required
def customer_analytics(request):
    return render(request, 'customers/customer_analytics.html')

@login_required
def customer_search(request):
    query = request.GET.get('q', '')
    if query:
        customers = Customer.objects.filter(
            first_name__icontains=query
        ) | Customer.objects.filter(
            last_name__icontains=query
        ) | Customer.objects.filter(
            email__icontains=query
        )
    else:
        customers = Customer.objects.all()
    return render(request, 'customers/customer_list.html', {'customers': customers, 'search_query': query})

@login_required
def export_customers(request):
    import csv
    from django.http import HttpResponse
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="customers.csv"'
    
    return response