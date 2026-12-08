from django.db import models
from django.utils.timezone import now
import uuid
import qrcode
import os
from io import BytesIO
from django.core.files import File
from django.db import models
from django.utils.crypto import get_random_string
def generate_4_digit_code():
    return get_random_string(length=4, allowed_chars='0123456789')
class Public(models.Model):
    name = models.CharField(max_length=100)
    contact = models.CharField(max_length=100)
    login_id = models.OneToOneField('Login',on_delete=models.CASCADE,related_name='private_guide')
   

class Login(models.Model):
    email = models.EmailField()
    password = models.CharField(max_length=100)
    usertype = models.CharField(max_length=100)
    acceptstatus = models.IntegerField(default=0)
    
class Travel(models.Model):
    agencyname = models.CharField(max_length=100)
    address = models.CharField(max_length=100)
    district = models.CharField(max_length=100)
    city = models.CharField(max_length=100)
    contact = models.CharField(max_length=100)
    login_id = models.ForeignKey('Login',on_delete=models.CASCADE)

class Foreigners(models.Model):
    name = models.CharField(max_length=100)
    address = models.CharField(max_length=100)
    country = models.CharField(max_length=100)
    gender = models.CharField(max_length=100)
    dateofbirth = models.CharField(max_length=100)
    contact = models.CharField(max_length=100)
    login_id = models.ForeignKey('Login',on_delete=models.CASCADE)
    passport = models.FileField(max_length=100)
    
   
    temporary_id_pdf = models.FileField(upload_to='temp_ids/', blank=True, null=True)
    qr_code = models.ImageField(upload_to='qr_codes/', blank=True)
    def save(self, *args, **kwargs):
        # Plain text to encode in the QR code
        qr_text = f"""
        Name: {self.name}
        Country: {self.country}
        Gender: {self.gender}
        Date of Birth: {self.dateofbirth}
        Contact: {self.contact}
        """

        qr_img = qrcode.make(qr_text.strip())
        buffer = BytesIO()
        qr_img.save(buffer, format='PNG')
        filename = f'qr_{self.name.replace(" ", "_")}.png'
        self.qr_code.save(filename, File(buffer), save=False)

        super().save(*args, **kwargs)
    


class Travellog(models.Model):
    tname = models.CharField(max_length=100)
    timage = models.ImageField(upload_to='images')
    tlocation = models.CharField(max_length=100)
    login_id = models.ForeignKey('Public',on_delete=models.CASCADE)
    currentdate=models.DateField(auto_now_add=True)
    status = models.IntegerField(default=0)

class Package(models.Model):
    CATEGORY_CHOICES = [
        ('International', 'International'),
        ('National', 'National'),
    ]

    category = models.CharField(max_length=100, choices=CATEGORY_CHOICES)
    pname = models.CharField(max_length=100)
    amount = models.CharField(max_length=100)
    pdetails = models.CharField(max_length=100)
    image = models.ImageField(upload_to='images')
    login_id = models.ForeignKey('Travel', on_delete=models.CASCADE)



class Booking(models.Model):
    noofperson = models.CharField(max_length=100)
    date = models.CharField(max_length=100)
    login_id = models.ForeignKey('Login',on_delete=models.CASCADE,related_name='loginasdata')
    currentdate=models.DateField(auto_now_add=True)
    cancelstatus=models.IntegerField(default=0)
    refundstatus = models.IntegerField(default=0)
    packid = models.ForeignKey('Package',on_delete=models.CASCADE)
    guide_id = models.ForeignKey('Privateguide',on_delete=models.CASCADE,null=True,blank=True)

class Notifications(models.Model):
    notification = models.TextField()
    currentdate = models.DateTimeField(auto_now_add=True)

class Report(models.Model):
    reports = models.TextField()
    login_id = models.ForeignKey('Login',on_delete=models.CASCADE)
    packid = models.ForeignKey('Package',on_delete=models.CASCADE)
    currentdate = models.DateTimeField(auto_now_add=True)

class Privateguide(models.Model):
    name = models.CharField(max_length=100,null=True,blank=True)
    contact = models.CharField(max_length=100,null=True,blank=True)
    location = models.CharField(max_length=100)
    experience = models.CharField(max_length=100)
    amountperday = models.CharField(max_length=100)
    login_id = models.OneToOneField('Login', on_delete=models.CASCADE)

class Guidebooking(models.Model):
    noofdays = models.CharField(max_length=100)
    description = models.CharField(max_length=100)
    foreign_id = models.ForeignKey('Foreigners',on_delete=models.CASCADE,null=True)
    guide_id = models.ForeignKey('Privateguide',on_delete=models.CASCADE,null=True)
    currentdate = models.DateTimeField(auto_now_add=True)
    cancelstatus=models.IntegerField(default=0)
    paymentstatus = models.IntegerField(default=0)
    refundstatus = models.IntegerField(default=0)
    public_id = models.ForeignKey('Public',on_delete=models.CASCADE,null=True,related_name="publicguide")
    from_date =models.DateField(max_length=100,null=True)
    to_date =models.DateField(max_length=100,null=True)

def get_current_month_name():
    return now().strftime('%B')
def get_current_year():
    return now().year 

class Payment(models.Model):
    nameoncard = models.CharField(max_length=100)
    cardno = models.IntegerField()
    expirymonth = models.IntegerField()
    expiryyear = models.IntegerField()
    cvv = models.IntegerField()
    amount = models.IntegerField()
    login_id = models.ForeignKey('Guidebooking',on_delete=models.CASCADE,null=True,blank=True)
    guide_id = models.ForeignKey('Login',on_delete=models.CASCADE,null=True,blank=True)
    month = models.CharField(max_length=100, default=get_current_month_name)
    year = models.IntegerField(default=get_current_year) 
    bookid = models.ForeignKey('Booking',on_delete=models.CASCADE,null=True)

class Guidefeedback(models.Model):
    feedback = models.TextField()
    login_id = models.ForeignKey('Privateguide',on_delete=models.CASCADE)
    pu_id = models.ForeignKey('Login',on_delete=models.CASCADE)
    currentdate = models.DateTimeField(auto_now_add=True)

class Culturalart(models.Model):
    Culturalartname = models.CharField(max_length=100)
    discription = models.CharField(max_length=100)
    packid = models.ForeignKey('Package',on_delete=models.CASCADE)
    login_id = models.ForeignKey('Travel',on_delete=models.CASCADE)
    currentdate = models.DateTimeField(auto_now_add=True)

class Foodandaccomodation(models.Model):
    packid = models.ForeignKey('Package',on_delete=models.CASCADE)
    login_id = models.ForeignKey('Travel',on_delete=models.CASCADE)
    fooddetails = models.CharField(max_length=100)
    accomodation = models.CharField(max_length=100)
    currentdate = models.DateTimeField(auto_now_add=True)

class Visaandinformation(models.Model):
    visa_upload = models.FileField(max_length=100)
    login_id = models.ForeignKey('Foreigners',on_delete=models.CASCADE)
    currentdate = models.DateTimeField(auto_now_add=True)
    cancelstatus = models.IntegerField(default=0)

class Tourismspot(models.Model):
    country = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    district = models.CharField(max_length=100)
    location = models.CharField(max_length=100)
    image = models.ImageField(upload_to='images')

class Enquiry(models.Model):
    enquiry = models.TextField()
    login_id = models.ForeignKey('Foreigners',on_delete=models.CASCADE)
    currentdate = models.DateTimeField(auto_now_add=True)
    reply = models.TextField()







