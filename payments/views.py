from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Sum
from .models import Payment
from .forms import PaymentForm
from bookings.models import Booking
from accounts.decorators import admin_required, receptionist_required
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
import io
from django.http import HttpResponse
from django.utils import timezone
from .esewa_helper import EsewaHelper
import csv
from datetime import datetime
from django.db.models import Q

@login_required
def payment_list(request):
    payments = Payment.objects.all()
    
    if request.user.role == 'customer':  
        payments = payments.filter(user=request.user)
    
    paginator = Paginator(payments, 20)
    page_number = request.GET.get('page')
    payments_page = paginator.get_page(page_number)
    
    total_payments = payments.filter(status='completed').aggregate(Sum('amount'))['amount__sum'] or 0
    
    pending_count = payments.filter(status='pending').count()
    completed_count = payments.filter(status='completed').count()
    monthly_revenue = payments.filter(
        status='completed',
        payment_date__month=timezone.now().month
    ).aggregate(Sum('amount'))['amount__sum'] or 0
    
    context = {
        'payments': payments_page,
        'total_payments': total_payments,
        'pending_count': pending_count,
        'completed_count': completed_count,
        'monthly_revenue': monthly_revenue,
    }
    return render(request, 'payments/payment_list.html', context)



@login_required
def create_payment(request, booking_id):
   
    booking = get_object_or_404(Booking, id=booking_id)
    
    
    if request.user.role == 'customer' and booking.user != request.user:
        messages.error(request, "You don't have permission to make payment for this booking")
        return redirect('bookings:booking_list')
    
    if request.method == 'POST':
        form = PaymentForm(request.POST)
        if form.is_valid():
            payment = form.save(commit=False)
            payment.booking = booking
            payment.user = request.user
            payment.save()
            
            if payment.status == 'completed':
                payment.mark_as_completed()
            
            
            if booking.pending_amount <= 0:
                booking.status = 'confirmed'
                booking.save()
            
            messages.success(request, f'Payment of रु {payment.amount} recorded successfully!')
            
            
            if request.user.role == 'customer':
                return redirect('bookings:booking_detail', pk=booking.id)
            elif request.user.role == 'receptionist':
                return redirect('dashboard:reception_dashboard')
            else:
                return redirect('payments:payment_list')
    else:
        initial_amount = float(booking.pending_amount)
        form = PaymentForm(initial={'amount': initial_amount})
    
    context = {
        'form': form,
        'booking': booking,
    }
    return render(request, 'payments/payment_form.html', context)


@login_required
@admin_required
def generate_receipt(request, pk):
    payment = get_object_or_404(Payment, pk=pk)
    
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    story = []
    styles = getSampleStyleSheet()
    
    
    title = Paragraph(f"Payment Receipt - {payment.payment_id}", styles['Title'])
    story.append(title)
    story.append(Spacer(1, 20))
    
    
    data = [
        ['Payment ID:', payment.payment_id],
        ['Booking ID:', payment.booking.booking_id],
        ['Customer:', payment.user.get_full_name()],
        ['Amount:', f"रु {payment.amount}"],
        ['Payment Method:', payment.get_payment_method_display()],
        ['Status:', payment.get_status_display()],
        ['Date:', payment.payment_date.strftime('%Y-%m-%d %H:%M:%S')],
        ['Transaction ID:', payment.transaction_id or 'N/A'],
    ]
    
    if payment.notes:
        data.append(['Notes:', payment.notes])
    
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
    
    doc.build(story)
    buffer.seek(0)
    
    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="receipt_{payment.payment_id}.pdf"'
    return response


def esewa_payment(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id)
    
    
    total_amount = str(int(booking.pending_amount))
    transaction_uuid = booking.booking_id
    product_code = "EPAYTEST"
    secret_key = "8gBm/:&EnhH.1,q"  
    
    signature = EsewaHelper.generate_signature(
        total_amount, 
        transaction_uuid, 
        product_code, 
        secret_key
    )
    
    context = {
        'booking': booking,
        'amount': booking.pending_amount,
        'signature': signature,
        'transaction_uuid': transaction_uuid,
        'product_code': product_code,
    }
    return render(request, 'payments/esewa_payment.html', context)


def esewa_success(request):
    
    transaction_uuid = request.GET.get("transaction_uuid")
    total_amount = request.GET.get("total_amount")
    signature = request.GET.get("signature")
    
    
    if EsewaHelper.verify_signature(signature, total_amount, transaction_uuid, "EPAYTEST"):
        try:
            booking = Booking.objects.get(booking_id=transaction_uuid)
            
            
            payment = Payment.objects.create(
                booking=booking,
                user=booking.user,
                amount=total_amount or booking.pending_amount,
                payment_method='esewa',
                status='completed',
                transaction_id=transaction_uuid
            )
            
            
            payment.mark_as_completed()
            booking.status = 'confirmed'
            booking.save()
            
            messages.success(request, 'Payment successful! Your booking is confirmed.')
            return redirect('bookings:booking_detail', pk=booking.id)
            
        except Booking.DoesNotExist:
            messages.error(request, 'Booking not found')
            return redirect('bookings:booking_list')
    else:
        messages.error(request, 'Invalid payment signature')
        return redirect('bookings:booking_list')


def esewa_failure(request):
   
    messages.error(request, 'Payment failed. Please try again or use another payment method.')
    
    transaction_uuid = request.GET.get("transaction_uuid")
    if transaction_uuid:
        try:
            booking = Booking.objects.get(booking_id=transaction_uuid)
            return redirect('payments:create_payment', booking_id=booking.id)
        except Booking.DoesNotExist:
            pass
    
    return redirect('bookings:booking_list')
@login_required
def export_payments(request):
    import csv
    from django.http import HttpResponse
    
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="payments_export.csv"'
    
    writer = csv.writer(response)
    writer.writerow(['ID', 'Booking ID', 'Guest', 'Amount', 'Method', 'Status', 'Date'])
    
    payments = Payment.objects.select_related('booking__user').filter(status='completed')
    
    for payment in payments:
        
        guest_name = 'N/A'
        if payment.booking:
            if payment.booking.user:
                # Handle CustomUser fields
                first_name = getattr(payment.booking.user, 'first_name', '')
                last_name = getattr(payment.booking.user, 'last_name', '')
                if first_name or last_name:
                    guest_name = f"{first_name} {last_name}".strip()
                elif hasattr(payment.booking.user, 'username'):
                    guest_name = payment.booking.user.username
                else:
                    guest_name = str(payment.booking.user)
        
        writer.writerow([
            payment.id,
            payment.booking.id if payment.booking else 'N/A',
            guest_name,
            payment.amount,
            payment.method,
            payment.status,
            payment.payment_date.strftime('%Y-%m-%d %H:%M') if payment.payment_date else ''
        ])
    
    return response
@login_required
def select_booking_for_payment(request):
    
    bookings = Booking.objects.filter(
        status__in=['pending', 'confirmed', 'checked_in']
    ).exclude(
        pending_amount=0
    )
    
    
    if request.user.role == 'customer':
        bookings = bookings.filter(user=request.user)
    
    
    search_query = request.GET.get('search', '')
    if search_query:
        bookings = bookings.filter(
            Q(booking_id__icontains=search_query) |
            Q(user__first_name__icontains=search_query) |
            Q(user__last_name__icontains=search_query) |
            Q(user__username__icontains=search_query)
        )
    
    context = {
        'bookings': bookings,
        'search_query': search_query,
    }
    
    return render(request, 'payments/select_booking.html', context)

@login_required
def payment_detail(request, pk):

    payment = get_object_or_404(Payment, pk=pk)
    
    
    if hasattr(request.user, 'role') and request.user.role == 'customer':
        if payment.booking and payment.booking.user != request.user:
            messages.error(request, "You don't have permission to view this payment")
            return redirect('payments:payment_list')
    
    context = {
        'payment': payment,
    }
    return render(request, 'payments/payment_detail.html', context)
@login_required
def payment_edit(request, pk):
    
    if not request.user.is_superuser:
        messages.error(request, "You don't have permission to edit payments")
        return redirect('payments:payment_list')
    
    payment = get_object_or_404(Payment, pk=pk)
    
    if request.method == 'POST':
        form = PaymentForm(request.POST, instance=payment)
        if form.is_valid():
            payment = form.save()
            messages.success(request, f'Payment updated successfully!')
            return redirect('payments:payment_detail', pk=payment.pk)
    else:
        form = PaymentForm(instance=payment)
    
    context = {
        'form': form,
        'payment': payment,
    }
    return render(request, 'payments/payment_edit.html', context)

@login_required
def payment_delete(request, pk):
    
    if not request.user.is_superuser:
        messages.error(request, "You don't have permission to delete payments")
        return redirect('payments:payment_list')
    
    payment = get_object_or_404(Payment, pk=pk)
    
    if request.method == 'POST':
        payment.delete()
        messages.success(request, 'Payment deleted successfully!')
        return redirect('payments:payment_list')
    
    context = {
        'payment': payment,
    }
    return render(request, 'payments/payment_delete.html', context)

