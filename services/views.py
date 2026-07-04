
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from .models import Service, ServiceBooking
from .forms import ServiceBookingForm
from django.utils import timezone

@login_required
def service_list(request):
    
    services = Service.objects.filter(is_active=True)
    
    
    service_type = request.GET.get('type', '')
    if service_type:
        services = services.filter(service_type=service_type)
    
    
    search_query = request.GET.get('search', '')
    if search_query:
        services = services.filter(
            Q(name__icontains=search_query) |
            Q(description__icontains=search_query)
        )
    
    
    paginator = Paginator(services, 12)
    page_number = request.GET.get('page')
    services_page = paginator.get_page(page_number)
    
    service_types = Service.SERVICE_TYPES
    
    context = {
        'services': services_page,
        'service_types': service_types,
        'current_type': service_type,
        'search_query': search_query,
    }
    
    return render(request, 'services/service_list.html', context)

@login_required
def service_detail(request, pk):
    
    service = get_object_or_404(Service, pk=pk)
    
    if request.method == 'POST':
        form = ServiceBookingForm(request.POST)
        if form.is_valid():
            booking = form.save(commit=False)
            booking.service = service
            booking.user = request.user
            booking.total_price = service.price * booking.quantity
            booking.save()
            
            messages.success(request, f'Service "{service.name}" booked successfully!')
            return redirect('services:my_bookings')
    else:
        form = ServiceBookingForm(initial={'booking_date': timezone.now()})
    
    context = {
        'service': service,
        'form': form,
    }
    
    return render(request, 'services/service_detail.html', context)

@login_required
def my_service_bookings(request):
    
    bookings = ServiceBooking.objects.filter(user=request.user).order_by('-booking_date')
    
    
    status_filter = request.GET.get('status', '')
    if status_filter:
        bookings = bookings.filter(status=status_filter)
    
    paginator = Paginator(bookings, 10)
    page_number = request.GET.get('page')
    bookings_page = paginator.get_page(page_number)
    
    context = {
        'bookings': bookings_page,
        'status_filter': status_filter,
    }
    
    return render(request, 'services/my_bookings.html', context)

@login_required
def cancel_service_booking(request, pk):
    
    booking = get_object_or_404(ServiceBooking, pk=pk, user=request.user)
    
    if booking.status in ['pending', 'confirmed']:
        booking.status = 'cancelled'
        booking.save()
        messages.success(request, 'Service booking cancelled successfully.')
    else:
        messages.error(request, 'This booking cannot be cancelled.')
    
    return redirect('services:my_bookings')