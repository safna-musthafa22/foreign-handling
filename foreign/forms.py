from django import forms
from .models import *
from datetime import date


class PublicForm(forms.ModelForm):
    class Meta:
        model=Public
        fields=['name','contact']

class LoginForm(forms.ModelForm):
    password=forms.CharField(widget=forms.PasswordInput())
    class Meta:
        model=Login
        fields=['email','password']

class TravelForm(forms.ModelForm):
    class Meta:
        model=Travel
        fields=['agencyname','address','district','city','contact']

class ForeignersForm(forms.ModelForm):
    class Meta:
        model=Foreigners
        fields=['name','address','country','gender','dateofbirth','contact','passport']

class LoginForm_check(forms.Form):
    email=forms.EmailField()
    password=forms.CharField(widget=forms.PasswordInput())

class EmailUpdate(forms.ModelForm):
    class Meta:
        model=Login
        fields=['email']

class TravellogForm(forms.ModelForm):
    class Meta:
        model=Travellog
        fields=['tname','timage','tlocation',]

class PackageForm(forms.ModelForm):
    CATEGORY_CHOICES = [
        ('International', 'International'),
        ('National', 'National'),
    ]

    category = forms.ChoiceField(choices=CATEGORY_CHOICES, widget=forms.Select(attrs={'class': 'form-control'}))

    class Meta:
        model = Package
        fields = ['category', 'pname', 'amount', 'pdetails', 'image']
class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ['noofperson', 'date']

    def __init__(self, *args, **kwargs):
        super(BookingForm, self).__init__(*args, **kwargs)
        today_str = date.today().strftime('%Y-%m-%d')
        self.fields['date'].widget = forms.DateInput(attrs={
            'type': 'date',
            'min': today_str
        })
class NotificationForm(forms.ModelForm):
    class Meta:
        model=Notifications
        fields=['notification']

class ReportForm(forms.ModelForm):
    class Meta:
        model=Report
        fields=['reports']

class PrivateguideForm(forms.ModelForm):
    class Meta:
        model=Privateguide
        fields=['name','contact','location','experience','amountperday']

from django import forms
from django.utils import timezone
from datetime import datetime

class GuidebookingForm(forms.ModelForm):
    class Meta:
        model = Guidebooking
        fields = ['from_date','to_date','noofdays', 'description']
        widgets = {
            'from_date': forms.DateInput(attrs={'type': 'text', 'id': 'from_date'}),
            'to_date': forms.DateInput(attrs={'type': 'text', 'id': 'to_date'}),
        }

    def __init__(self, *args, **kwargs):
        super(GuidebookingForm, self).__init__(*args, **kwargs)
        today = timezone.now().date().isoformat()
        self.fields['from_date'].widget.attrs['min'] = today
        self.fields['to_date'].widget.attrs['min'] = today

    def clean(self):
        from datetime import datetime, date
        cleaned_data = super().clean()
        from_date = cleaned_data.get('from_date')
        to_date = cleaned_data.get('to_date')

        if from_date and from_date < date.today():
            self.add_error('from_date', 'Start date cannot be in the past.')
        if from_date and to_date and to_date < from_date:
            self.add_error('to_date', 'End date cannot be before start date.')



class PaymentForm(forms.ModelForm):
    class Meta:
        model=Payment
        fields=['nameoncard','cardno','expirymonth','expiryyear','cvv']

class GuidefeedbackForm(forms.ModelForm):
    class Meta:
        model=Guidefeedback
        fields=['feedback']

class CulturalartForm(forms.ModelForm):
    class Meta:
        model=Culturalart
        fields=['Culturalartname','discription']

class FoodandaccomodationForm(forms.ModelForm):
    class Meta:
        model=Foodandaccomodation
        fields=['fooddetails','accomodation']

class VisaandinformationForm(forms.ModelForm):
    class Meta:
        model=Visaandinformation
        fields=['visa_upload']

class TourismspotForm(forms.ModelForm):
    class Meta:
        model=Tourismspot
        fields=['country','state','district','location','image']

class EnquiryForm(forms.ModelForm):
    class Meta:
        model=Enquiry
        fields=['enquiry']

class EnquiryreplyForm(forms.ModelForm):
    class Meta:
        model=Enquiry
        fields=['reply']
    
