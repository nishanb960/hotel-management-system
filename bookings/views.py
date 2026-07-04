from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Sum, Q
from django.utils import timezone
from django.http import HttpResponse
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
import io
from .models import Booking, BookingHistory
from .forms import BookingForm, BookingFilterForm
from rooms.models import Room
from customers.models import Customer
from accounts.decorators import admin_required, receptionist_required
from payments.models import Payment
from django.http import JsonResponse
from datetime import datetime

@login_required
def booking_list(request):
    bookings = Booking.objects.all()

    filter_form = BookingFilterForm(request.GET)

    
    if hasattr(request.user, 'role') and request.user.role == 'customer':
        bookings = bookings.filter(user=request.user)

    if filter_form.is_valid():
        status = filter_form.cleaned_data.get('status')
        date_from = filter_form.cleaned_data.get('date_from')
        date_to = filter_form.cleaned_data.get('date_to')
        booking_id = filter_form.cleaned_data.get('booking_id')

        if status:
            bookings = bookings.filter(status=status)
        if date_from:
            bookings = bookings.filter(check_in__gte=date_from)
        if date_to:
            bookings = bookings.filter(check_out__lte=date_to)
        if booking_id:
            bookings = bookings.filter(booking_id__icontains=booking_id)

    paginator = Paginator(bookings, 15)
    page_number = request.GET.get('page')
    bookings_page = paginator.get_page(page_number)
    
    context = {
        'bookings': bookings_page,
        'filter_form': filter_form,
        'status_choices': Booking.BOOKING_STATUS,
    }
    return render(request, 'bookings/booking_list.html', context)


@login_required
def booking_detail(request, pk):
    booking = get_object_or_404(Booking, pk=pk)
    
    # Check permission
    if hasattr(request.user, 'role') and request.user.role == 'customer' and booking.user != request.user:
        messages.error(request, "You don't have permission to view this booking")
        return redirect('bookings:booking_list')
    
    payments = Payment.objects.filter(booking=booking)
    
    context = {
        'booking': booking,
        'payments': payments,
        'total_paid': payments.filter(status='completed').aggregate(Sum('amount'))['amount__sum'] or 0,
    }
    return render(request, 'bookings/booking_detail.html', context)


@login_required
def booking_create(request):
    
    
    
    all_rooms = Room.objects.all().order_by('room_number')
    
    if request.method == 'POST':
        room_id = request.POST.get('room')
        guests = request.POST.get('guests', 1)
        check_in = request.POST.get('check_in')
        check_out = request.POST.get('check_out')
        guest_name = request.POST.get('guest_name')
        guest_email = request.POST.get('guest_email')
        guest_phone = request.POST.get('guest_phone')
        id_proof = request.POST.get('id_proof')
        special_requests = request.POST.get('special_requests')
        
        if not room_id:
            messages.error(request, 'Please select a room.')
            return redirect('bookings:booking_create')
        
        if not check_in or not check_out:
            messages.error(request, 'Please select check-in and check-out dates.')
            return redirect('bookings:booking_create')
        
        room = get_object_or_404(Room, id=room_id)
        
        # Check availability
        check_in_date = datetime.strptime(check_in, '%Y-%m-%d').date()
        check_out_date = datetime.strptime(check_out, '%Y-%m-%d').date()
        
        overlapping = Booking.objects.filter(
            room=room,
            status__in=['confirmed', 'checked_in', 'pending'],
            check_in__lt=check_out_date,
            check_out__gt=check_in_date
        ).exists()
        
        if overlapping:
            messages.error(request, 'Room is no longer available for selected dates.')
            return redirect('bookings:booking_create')
        
        # Calculate total price
        nights = (check_out_date - check_in_date).days
        if nights <= 0:
            messages.error(request, 'Check-out date must be after check-in date.')
            return redirect('bookings:booking_create')
        
        total_price = nights * room.price_per_night
        
        
        try:
            booking = Booking.objects.create(
                user=request.user,
                room=room,
                check_in=check_in_date,
                check_out=check_out_date,
                total_price=total_price,
                status='pending',
                number_of_guests=guests,
                guest_name=guest_name or '',
                guest_email=guest_email or '',
                guest_phone=guest_phone or '',
                id_proof=id_proof or '',
                special_requests=special_requests or ''
            )
            
            messages.success(request, f'Booking created successfully! Total: रु {total_price}')
            return redirect('payments:create_payment', booking_id=booking.id)
            
        except Exception as e:
            messages.error(request, f'Error creating booking: {str(e)}')
            return redirect('bookings:booking_create')
    
    context = {
        'available_rooms': all_rooms,
    }
    return render(request, 'bookings/booking_form.html', context)


@login_required
def booking_update_status(request, pk):
    booking = get_object_or_404(Booking, pk=pk)
    
    if request.method == 'POST':
        new_status = request.POST.get('status')
        comment = request.POST.get('comment', '')
        
        if new_status in dict(Booking.BOOKING_STATUS).keys():
            old_status = booking.status
            booking.status = new_status
            
            if new_status == 'checked_in':
                booking.checked_in_at = timezone.now()
                if booking.room.status != 'maintenance':
                    booking.room.status = 'occupied'
                    booking.room.save()
            elif new_status == 'checked_out':
                booking.checked_out_at = timezone.now()
                booking.room.status = 'available'
                booking.room.save()
            elif new_status == 'cancelled':
                booking.room.status = 'available'
                booking.room.save()
            elif new_status == 'confirmed':
                booking.room.status = 'booked'
                booking.room.save()
            
            booking.save()
            
            BookingHistory.objects.create(
                booking=booking,
                status=new_status,
                comment=comment,
                changed_by=request.user
            )
            
            messages.success(request, f'Booking {booking.booking_id} status updated to {booking.get_status_display()}')
        else:
            messages.error(request, 'Invalid status')
    
    return redirect('bookings:booking_detail', pk=booking.id)


@login_required
def booking_cancel(request, pk):
    booking = get_object_or_404(Booking, pk=pk)
    
    
    if request.user != booking.user and not request.user.is_superuser:
        messages.error(request, "You don't have permission to cancel this booking")
        return redirect('bookings:booking_detail', pk=booking.id)
    
    if booking.can_cancel():
        booking.status = 'cancelled'
        booking.save()
        
        
        booking.room.status = 'available'
        booking.room.save()
        
        BookingHistory.objects.create(
            booking=booking,
            status='cancelled',
            comment='Cancelled by customer' if request.user == booking.user else 'Cancelled by staff',
            changed_by=request.user
        )
        
        messages.success(request, f'Booking {booking.booking_id} cancelled successfully')
    else:
        messages.error(request, 'This booking cannot be cancelled')
    
    return redirect('bookings:booking_detail', pk=booking.id)


@login_required
def generate_invoice(request, pk):
    booking = get_object_or_404(Booking, pk=pk)
    
    if hasattr(request.user, 'role') and request.user.role == 'customer' and booking.user != request.user:
        messages.error(request, "You don't have permission to download this invoice")
        return redirect('bookings:booking_list')
    
    # Create PDF
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    story = []
    styles = getSampleStyleSheet()
    
    # Title
    title = Paragraph(f"Booking Invoice - {booking.booking_id}", styles['Title'])
    story.append(title)
    story.append(Spacer(1, 20))
    
    
    data = [
        ['Booking ID:', booking.booking_id],
        ['Customer:', booking.user.get_full_name() or booking.user.username],
        ['Room:', f"{booking.room.room_number} - {booking.room.get_room_type_display()}"],
        ['Check-in:', booking.check_in.strftime('%Y-%m-%d')],
        ['Check-out:', booking.check_out.strftime('%Y-%m-%d')],
        ['Nights:', str(booking.nights)],
        ['Price per night:', f"रु {booking.room.price_per_night}"],
        ['Total Price:', f"रु {booking.total_price}"],
        ['Advance Payment:', f"रु {booking.advance_payment or 0}"],
        ['Pending Amount:', f"रु {booking.pending_amount or 0}"],
        ['Status:', booking.get_status_display()],
    ]
    
    table = Table(data, colWidths=[150, 300])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.white),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey),
    ]))
    
    story.append(table)
    
    # Build PDF
    doc.build(story)
    buffer.seek(0)
    
    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="invoice_{booking.booking_id}.pdf"'
    return response


@login_required
def check_room(request):
    
    if request.method == 'GET':
        room_id = request.GET.get('room')
        check_in = request.GET.get('check_in')
        check_out = request.GET.get('check_out')
        
        if room_id:
            room = get_object_or_404(Room, id=room_id)
            
            if check_in and check_out:
                check_in_date = datetime.strptime(check_in, '%Y-%m-%d').date()
                check_out_date = datetime.strptime(check_out, '%Y-%m-%d').date()
                
                overlapping = Booking.objects.filter(
                    room=room,
                    status__in=['confirmed', 'checked_in', 'pending'],
                    check_in__lt=check_out_date,
                    check_out__gt=check_in_date
                ).exists()
                
                return JsonResponse({
                    'status': room.status,
                    'available': not overlapping,
                    'room_number': room.room_number,
                    'price': float(room.price_per_night),
                    'capacity': room.capacity,
                })
            
            return JsonResponse({
                'status': room.status,
                'available': room.status == 'available',
                'room_number': room.room_number,
                'price': float(room.price_per_night),
                'capacity': room.capacity,
            })
    
    return JsonResponse({'error': 'Invalid request'}, status=400)