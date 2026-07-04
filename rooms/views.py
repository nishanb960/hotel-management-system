
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import JsonResponse
from .models import Room, RoomCategory
from .forms import RoomForm, RoomCategoryForm
from accounts.decorators import admin_required, receptionist_required


@login_required
def room_list(request):
    
    rooms = Room.objects.all().select_related('category')
    
    
    search_query = request.GET.get('search', '')
    room_type = request.GET.get('type', '')
    status = request.GET.get('status', '')
    min_price = request.GET.get('min_price', '')
    max_price = request.GET.get('max_price', '')
    
    
    if search_query:
        rooms = rooms.filter(
            Q(room_number__icontains=search_query) |
            Q(room_type__icontains=search_query) |
            Q(description__icontains=search_query)
        )
    
    if room_type:
        rooms = rooms.filter(room_type=room_type)
    
    if status:
        rooms = rooms.filter(status=status)
    
    if min_price:
        rooms = rooms.filter(price_per_night__gte=min_price)
    
    if max_price:
        rooms = rooms.filter(price_per_night__lte=max_price)
    
    
    paginator = Paginator(rooms, 12)
    page_number = request.GET.get('page')
    rooms_page = paginator.get_page(page_number)
    
    
    categories = RoomCategory.objects.all()
    
    context = {
        'rooms': rooms_page,
        'search_query': search_query,
        'room_type': room_type,
        'status': status,
        'min_price': min_price,
        'max_price': max_price,
        'room_types': Room.ROOM_TYPES,
        'status_choices': Room.ROOM_STATUS,
        'categories': categories,
        'total_rooms': Room.objects.count(),
    }
    return render(request, 'rooms/room_list.html', context)

@login_required
def room_detail(request, pk):
    
    room = get_object_or_404(Room, pk=pk)
    
    
    from bookings.models import Booking
    from django.utils import timezone
    
    today = timezone.now().date()
    upcoming_bookings = Booking.objects.filter(
        room=room,
        check_in__gte=today,
        status__in=['confirmed', 'pending']
    ).order_by('check_in')[:5]
    
    context = {
        'room': room,
        'upcoming_bookings': upcoming_bookings,
    }
    return render(request, 'rooms/room_detail.html', context)


@login_required
@admin_required
def room_create(request):
    
    if request.method == 'POST':
        form = RoomForm(request.POST, request.FILES)
        if form.is_valid():
            room = form.save()
            messages.success(request, f'Room {room.room_number} created successfully!')
            return redirect('rooms:room_list')
    else:
        form = RoomForm()
    
    return render(request, 'rooms/room_form.html', {'form': form, 'title': 'Add New Room'})

@login_required
@admin_required
def room_edit(request, pk):
    
    room = get_object_or_404(Room, pk=pk)
    if request.method == 'POST':
        form = RoomForm(request.POST, request.FILES, instance=room)
        if form.is_valid():
            form.save()
            messages.success(request, f'Room {room.room_number} updated successfully!')
            return redirect('rooms:room_list')
    else:
        form = RoomForm(instance=room)
    
    return render(request, 'rooms/room_form.html', {'form': form, 'title': 'Edit Room', 'room': room})

@login_required
@admin_required
def room_delete(request, pk):
    
    room = get_object_or_404(Room, pk=pk)
    if request.method == 'POST':
        room_number = room.room_number
        room.delete()
        messages.success(request, f'Room {room_number} deleted successfully!')
        return redirect('rooms:room_list')
    
    return render(request, 'rooms/room_delete.html', {'room': room})


@login_required
@receptionist_required
def room_status_update(request, pk):
    
    if request.method == 'POST':
        room = get_object_or_404(Room, pk=pk)
        new_status = request.POST.get('status')
        if new_status in dict(Room.ROOM_STATUS).keys():
            room.status = new_status
            room.save()
            messages.success(request, f'Room {room.room_number} status updated to {room.get_status_display()}')
        else:
            messages.error(request, 'Invalid status')
    
    return redirect(request.META.get('HTTP_REFERER', 'rooms:room_list'))


@login_required
def check_availability(request):
    
    if request.method == 'GET' and request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        room_id = request.GET.get('room_id')
        check_in = request.GET.get('check_in')
        check_out = request.GET.get('check_out')
        
        from datetime import datetime
        from bookings.models import Booking
        
        check_in_date = datetime.strptime(check_in, '%Y-%m-%d').date()
        check_out_date = datetime.strptime(check_out, '%Y-%m-%d').date()
        
        room = get_object_or_404(Room, id=room_id)
        
        # Check overlapping bookings
        overlapping_bookings = Booking.objects.filter(
            room=room,
            status__in=['confirmed', 'checked_in'],
            check_in__lt=check_out_date,
            check_out__gt=check_in_date
        )
        
        is_available = not overlapping_bookings.exists() and room.status == 'available'
        
        return JsonResponse({'available': is_available})
    
    return JsonResponse({'error': 'Invalid request'}, status=400)