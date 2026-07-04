from django import forms
from .models import Booking
from rooms.models import Room
from datetime import date


class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ['room', 'number_of_guests', 'check_in', 'check_out', 'special_requests']
        widgets = {
            'room': forms.Select(attrs={'class': 'form-control'}),
            'number_of_guests': forms.NumberInput(attrs={'class': 'form-control', 'min': 1}),
            'check_in': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'check_out': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'special_requests': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        rooms = Room.objects.filter(status='available')
        
        
        choices = []
        for room in rooms:
            choices.append((
                room.id, 
                f"Room {room.room_number} - {room.get_room_type_display()} (रु {room.price_per_night}/night)"
            ))
        self.fields['room'].choices = choices

        
        def clean(self):
            cleaned_data = super().clean()
            check_in = cleaned_data.get('check_in')
            check_out = cleaned_data.get('check_out')
            room = cleaned_data.get('room')
            if check_in and check_out:
                if check_in >= check_out:
                    raise forms.ValidationError("Check-out date must be after check-in date")
            
            if check_in < date.today():
                raise forms.ValidationError("Check-in date cannot be in the past")
            
            if room and not room.is_available(check_in, check_out):
                raise forms.ValidationError("Room is not available for selected dates")
        
            return cleaned_data
        
class BookingFilterForm(forms.Form):
        status = forms.ChoiceField(choices=[('', 'All')] + list(Booking.BOOKING_STATUS), required=False, widget=forms.Select(attrs={'class': 'form-control'}))
        date_from = forms.DateField(required=False, widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}))
        date_to = forms.DateField(required=False, widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}))
        booking_id = forms.CharField(required=False, widget=forms.TextInput(attrs={'class': 'form-control'}))
            
            

        