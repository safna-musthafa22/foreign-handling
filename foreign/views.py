from django.shortcuts import render,redirect,get_object_or_404
from .forms import *
from django.contrib import messages
from django.db.models import Q,Prefetch, Sum
from datetime import timedelta
from django.utils import timezone


def index(request):
    return render(request,'index.html')
def adminindex(request):
    total_public =Public.objects.count()
    total_travel=Travel.objects.count()
    total_foreigners =Foreigners.objects.count()
    total_privateguide =Privateguide.objects.count()
    return render(request,'adminindex.html',{
        "total_public" : total_public,
        "total_travel" : total_travel,
        "total_foreigners" : total_foreigners,
        "total_privateguide" : total_privateguide,
    })

def loginindex(request):
    if request.method=='POST':
        form = LoginForm_check(request.POST)
        print(form)
        if form.is_valid():
            email = form.cleaned_data['email']
            password = form.cleaned_data['password']
            if email == "admin@gmail.com" and password == "11":
                request.session['admin_id'] = "admin"
                return redirect('adminindex')
            if email == "embassy@gmail.com" and password == "00":
                request.session['embassy_id'] = "indianembassy"
                return redirect('indianembassy')

            try:
                user=Login.objects.get(email=email)
                if user.password == password and user.usertype=='public':
                    request.session['public_id'] = user.id
                    request.session['email'] = user.email
                    return redirect('publichome')
                elif user.password==password and user.usertype=='travel':
                    request.session['travel_id'] = user.id
                    request.session['email'] = user.email
                    return redirect('travelhome')
                elif user.password==password and user.usertype=='foreign':
                    request.session['foreign_id'] = user.id
                    request.session['email'] = user.email
                    return redirect('foreignhome')
                elif user.password==password and user.usertype=='guide' and user.acceptstatus == 1:
                    request.session['guide_id']=user.id
                    request.session['email'] = user.email
                    return redirect('guide_home')
                else:
                    messages.error(request,'Invalid password')
            except Login.DoesNotExist:
                messages.error(request,'user does not exist')
    else:
        form=LoginForm_check()
    return render(request,'loginindex.html',{'form':form})
def pregister(request):
    if request.method == 'POST':
        form=PublicForm(request.POST)
        form2=LoginForm(request.POST)
        if form.is_valid() and form2.is_valid():
            b=form2.save(commit=False)
            b.usertype='public'
            b.save()
            a=form.save(commit=False)
            a.login_id=b
            a.save()


            return redirect('/')
    else:
        form = PublicForm()
        form2 = LoginForm()
    return render(request, 'publicregister.html', {'form': form,'form2':form2})

def tregister(request):
    if request.method == 'POST':
        form=TravelForm(request.POST)
        form2=LoginForm(request.POST)
        if form.is_valid() and form2.is_valid():
            b=form2.save(commit=False)
            b.usertype='travel'
            b.save()
            a=form.save(commit=False)
            a.login_id=b
            a.save()


            return redirect('/')
    else:
        form = TravelForm()
        form2 = LoginForm()
    return render(request, 'travelreg.html', {'form': form,'form2':form2})

def fregister(request):
    if request.method == 'POST':
        form=ForeignersForm(request.POST,request.FILES)
        form2=LoginForm(request.POST)
        if form.is_valid() and form2.is_valid():
            b=form2.save(commit=False)
            b.usertype='foreign'
            b.save()
            a=form.save(commit=False)
            a.login_id=b
            a.save()


            return redirect('/')
    else:
        form = ForeignersForm()
        form2 = LoginForm()
    return render(request, 'foreignreg.html', {'form': form,'form2':form2})

def aindex(request):
    users = Public.objects.all()
    return render(request,'adminview.html', {'users': users})

def travelview(request):
    user1 = Travel.objects.all()
    return render(request,'admintravelview.html', {'user1':user1})

def foreignview(request):
    user2 = Foreigners.objects.all()
    return render(request,'adminforeignview.html', {'user2':user2})

def phome(request):
    return render(request,'publichome.html')

def thome(request):
    return render(request,'travelhome.html')

def fhome(request):
    a = request.session.get('foreign_id')
    fdata = get_object_or_404(Foreigners,login_id = a)
    return render(request,'foreignhome.html',{'fdata':fdata})

def tprofile(request):
    if 'travel_id' in request.session:
        a=request.session.get('travel_id')
        a1=get_object_or_404(Login,id=a)
        loginindata=get_object_or_404(Login,id=a1.id)
        travel_data=get_object_or_404(Travel,login_id=a1.id)
        if request.method=='POST':
            form=TravelForm(request.POST,instance=travel_data)
            form1=EmailUpdate(request.POST,instance=loginindata)
            if form.is_valid() and form1.is_valid():
                form.save()
                form1.save()
                return redirect("travelhome")
        else:
            form = TravelForm(instance=travel_data)
            form1 = EmailUpdate(instance=loginindata)
        return render(request, 'profile.html',{'form': form,'form1':form1})
    else:
        return redirect('loginindex')

def pprofile(request):
    if 'public_id' in request.session:
        a=request.session.get('public_id')
        a1=get_object_or_404(Login,id=a)
        loginindata=get_object_or_404(Login,id=a1.id)
        public_data=get_object_or_404(Public,login_id=a1.id)
        if request.method=='POST':
            form=PublicForm(request.POST,instance=public_data)
            form1=EmailUpdate(request.POST,instance=loginindata)
            if form.is_valid() and form1.is_valid():
                form.save()
                form1.save()
                return redirect("publichome")
        else:
            form = PublicForm(instance=public_data)
            form1 = EmailUpdate(instance=loginindata)
        return render(request, 'publicprofile.html',{'form': form,'form1':form1})
    else:
        return redirect('loginindex')

def fprofile(request):
    if 'foreign_id' in request.session:
        a=request.session.get('foreign_id')
        a1=get_object_or_404(Login,id=a)
        loginindata=get_object_or_404(Login,id=a1.id)
        foreign_data=get_object_or_404(Foreigners,login_id=a1.id)
        if request.method=='POST':
            form=ForeignersForm(request.POST,request.FILES,instance=foreign_data)
            form1=EmailUpdate(request.POST,instance=loginindata)
            if form.is_valid() and form1.is_valid():
                form.save()
                form1.save()
                return redirect("foreignhome")
        else:
            form = ForeignersForm(instance=foreign_data)
            form1 = EmailUpdate(instance=loginindata)
        return render(request, 'foreignprofile.html',{'form': form,'form1':form1})
    else:
        return redirect('loginindex')

def publicsearch(request):
    if 'public_id' in request.session:
        view = Travel.objects.all()
        a=request.GET.get('search')
        if a:
            view=Travel.objects.filter(Q(agencyname__icontains=a)|Q(district__icontains=a)|Q(city__icontains=a))
        return render(request, 'publictravelsearch.html',{'view':view})
    else:
        return redirect('loginindex')

def ptlog(request):
    if 'public_id' in request.session:
        a=request.session.get('public_id')
        a1=get_object_or_404(Public,login_id=a)
        if request.method == 'POST':
            form=TravellogForm(request.POST,request.FILES)
            
        
            if form.is_valid() :
            
            
                a=form.save(commit=False)
                a.login_id=a1
                a.save()


                return redirect('trav')
        else:
            form = TravellogForm()
        
        return render(request, 'ptravellog.html', {'form': form})
    else:
        return redirect('loginindex')

def tdisplay(request):
    if 'public_id' in request.session:
        log=Travellog.objects.all()
        return render(request,'travellogdisplay.html',{'log':log})
    else:
        return redirect('loginindex')

def travel_edit(request,id):
    if 'public_id' in request.session:
        log=get_object_or_404(Travellog,id=id)
        if request.method=='POST':
            form = TravellogForm(request.POST,request.FILES, instance=log)
            if form.is_valid():
                form.save()
                return redirect('trav')
        else:
            form = TravellogForm(instance=log)
        return render(request, 'travellogedit.html',{'form': form})
    else:
        return redirect('loginindex')

def travel_delete(request,id):
    user = get_object_or_404(Travellog, id=id)
    user.delete()
    return redirect('publichome')

def publiclogview(request):
    if 'public_id' in request.session:
        logs=Travellog.objects.filter(status=1)
        return render(request,'ptravellogview.html',{'logs':logs})
    else:
        return redirect('loginindex')

def tpackage(request):
    if 'travel_id' in request.session:
        a=request.session.get('travel_id')
        a1=get_object_or_404(Travel,login_id=a)
        if request.method == 'POST':
            form=PackageForm(request.POST,request.FILES)
            
        
            if form.is_valid() :
            
            
                a=form.save(commit=False)
                a.login_id=a1
                a.save()


                return redirect('travelhome')
        else:
            form = PackageForm()
        
        
        return render(request,'travelpackage.html',{'form': form})
    else:
        return redirect('loginindex')

def pdisplay(request):
    if 'travel_id' in request.session:
        pack=Package.objects.all()
         # Get package IDs that have already been allocated a guide
        allocated_pack_ids = Booking.objects.filter(guide_id__isnull=False).values_list('packid_id', flat=True)
        return render(request,'packageview.html',{'pack':pack,'allocated_pack_ids': allocated_pack_ids})
    else:
        return redirect('loginindex')

def package_edit(request,id):
    if 'travel_id' in request.session:
        log=get_object_or_404(Package,id=id)
        if request.method=='POST':
            form = PackageForm(request.POST,request.FILES, instance=log)
            if form.is_valid():
                form.save()
                return redirect('pdisplay')
        else:
            form = PackageForm(instance=log)
        return render(request, 'packageedit.html',{'form': form})
    else:
        return redirect('loginindex')

def package_delete(request,id):
    user = get_object_or_404(Package, id=id)
    user.delete()
    return redirect('travelhome')

def publicpackage(request):
    if 'public_id' in request.session:
        pack1=Package.objects.all()
        return render(request,'publicpackageview.html',{'pack1':pack1})
    else:
        return redirect('loginindex')

def foreignpackage(request):
    if 'foreign_id' in request.session:
        pack2=Package.objects.all()
        return render(request,'foreignpackageview.html',{'pack2':pack2})
    else:
        return redirect('loginindex')

def publicpackagesearch(request):
    if 'public_id' in request.session:
        search_query = request.GET.get('search')
        
        if search_query:
            packages = Package.objects.filter(
                Q(category__icontains=search_query) | Q(pname__icontains=search_query)
            )
        else:
            packages = Package.objects.all()
        
        results = []
        for pack in packages:
            cultural_arts = Culturalart.objects.filter(packid=pack)
            food_accs = Foodandaccomodation.objects.filter(packid=pack)

            results.append({
                'package': pack,
                'cultural_arts': cultural_arts,
                'food_accs': food_accs
            })

        return render(request, 'publicpackagesearch.html', {'results': results})
    else:
        return redirect('loginindex')

def foreignpackagesearch(request):
    if 'foreign_id' in request.session:
        search_query = request.GET.get('search')
        
        if search_query:
            packages = Package.objects.filter(
                Q(category__icontains=search_query) | Q(pname__icontains=search_query)
            )
        else:
            packages = Package.objects.all()
        
        results = []
        for pack in packages:
            cultural_arts = Culturalart.objects.filter(packid=pack)
            food_accs = Foodandaccomodation.objects.filter(packid=pack)

            results.append({
                'package': pack,
                'cultural_arts': cultural_arts,
                'food_accs': food_accs
            })

        return render(request, 'foreignpackagesearch.html', {'results': results})
    else:
        return redirect('loginindex')
    
def booking_now(request,id,amount):
    if 'public_id' in request.session:
        a=request.session.get('public_id')
        a1=get_object_or_404(Login,id=a)
        a2=get_object_or_404(Package,id=id)
        if request.method == 'POST':
            form=BookingForm(request.POST)
            
        
            if form.is_valid() :
            
            
                a=form.save(commit=False)
                a.login_id=a1
                a.packid=a2
                a.save()


                return redirect('paymentt',a.id,amount)
        else:
            form = BookingForm()
        
        
        return render(request,'bookingnow.html',{'form': form})
    else:
        return redirect('loginindex')

def bdisplay(request):
    if 'public_id' in request.session:
        a=request.session.get('public_id')
        a1=get_object_or_404(Login,id=a)
        book=Booking.objects.filter(login_id=a1)
        return render(request,'publicbookingview.html',{'book':book})
    else:
        return redirect('loginindex')

def travelbook(request):
    if 'travel_id' in request.session:
        a=request.session.get('travel_id')
        a1=get_object_or_404(Travel,login_id=a)
        tbook=Booking.objects.filter(packid__login_id=a1).select_related('login_id')
        return render(request,'travelbookdetailsview.html',{'tbook':tbook})
    # else:
    #     return redirect('loginindex')

def booking_edit(request,id):
    if 'public_id' in request.session:
        log=get_object_or_404(Booking,id=id)
        if request.method=='POST':
            form = BookingForm(request.POST, instance=log)
            if form.is_valid():
                form.save()
                return redirect('publichome')
        else:
            form = BookingForm(instance=log)
        return render(request, 'publicbookviewedit.html',{'form': form})
    else:
        return redirect('loginindex')

def booking_cancel(request,id):
    c=get_object_or_404(Booking,id=id)
    c.cancelstatus=1
    c.save()
    return redirect('publichome')

def fbooking_now(request,id,amount):
    if 'foreign_id' in request.session:
        a=request.session.get('foreign_id')
        a1=get_object_or_404(Login,id=a)
        a2=get_object_or_404(Package,id=id)
        if request.method == 'POST':
            form=BookingForm(request.POST)
            
        
            if form.is_valid() :
            
                total=form.cleaned_data['noofperson']

                a=form.save(commit=False)
                totalamount = int(total) * int(amount)
                a.login_id=a1
                a.packid=a2
                a.save()


                return redirect('paymentt',a.id,totalamount)
        else:
            form = BookingForm()
        
        
        return render(request,'foreignbookingnow.html',{'form': form})
    else:
        return redirect('loginindex')

def fdisplay(request):
    if 'foreign_id' in request.session:
        a=request.session.get('foreign_id')
        a1=get_object_or_404(Login,id=a)
        book1=Booking.objects.filter(login_id=a1.id)
        return render(request,'foreignbookingview.html',{'book1':book1})
    else:
        return redirect('loginindex')

def fbooking_edit(request,id):
    if 'foreign_id' in request.session:
        log=get_object_or_404(Booking,id=id)
        if request.method=='POST':
            form = BookingForm(request.POST, instance=log)
            if form.is_valid():
                form.save()
                return redirect('foreignhome')
        else:
            form = BookingForm(instance=log)
        return render(request, 'foreignbookviewedit.html',{'form': form})
    else:
        return redirect('loginindex')

def fbooking_cancel(request,id):
    c=get_object_or_404(Booking,id=id)
    c.cancelstatus=1
    c.save()
    return redirect('foreignhome')

def addnotification(request):
    if 'admin_id' in request.session:
        if request.method=='POST':
            form3=NotificationForm(request.POST)
            if form3.is_valid():
                d=form3.save(commit=False)
                d.save()

                return redirect('adminindex')
        else:
        
            form3=NotificationForm()
            
        return render(request,'addnotification.html',{'form3':form3})
    else:
        return redirect('loginindex')

def adminnotificationview(request):
    if 'admin_id' in request.session:
        notify = Notifications.objects.all()
        return render(request,'adminnotificationview.html', {'notify': notify})
    else:
        return redirect('loginindex')

def editnotification(request,id):
    if 'admin_id' in request.session:
        log=get_object_or_404(Notifications,id=id)
        if request.method=='POST':
            form3= NotificationForm(request.POST, instance=log)
            if form3.is_valid():
                form3.save()
                return redirect('adminnotificationview')
        else:
            form3 = NotificationForm(instance=log)
        return render(request, 'editnotification.html',{'form3': form3})
    else:
        return redirect('loginindex')

def deletenotification(request,id):
    user = get_object_or_404(Notifications, id=id)
    user.delete()
    return redirect('adminnotificationview')

def publicnotificationview(request):
    if 'public_id' in request.session:
        pnotify = Notifications.objects.all()
        return render(request,'notificationpublicview.html', {'pnotify': pnotify})
    else:
        return redirect('loginindex')

def foreignnotificationview(request):
    if 'foreign_id' in request.session:
        fnotify = Notifications.objects.all()
        return render(request,'notificationforeignview.html', {'fnotify': fnotify})
    else:
        return redirect('loginindex')

def report(request,id):
    if 'foreign_id' in request.session:
        a1=request.session.get('foreign_id')
        login_id=get_object_or_404(Login,id=a1)
        rep=get_object_or_404(Package,id=id)
        if request.method=='POST':
            form3=ReportForm(request.POST)
            if form3.is_valid():
                d=form3.save(commit=False)
                d.login_id=login_id
                d.packid=rep
                d.save()

                return redirect('foreignhome')
        else:
        
            form3=ReportForm()
            
        return render(request,'dailysatisfication.html',{'form3':form3})
    else:
        return redirect('loginindex')


def foreignfeedback(request):
    if 'foreign_id' in request.session:
        feedb=Report.objects.all()
        return render(request,'foreignreportview.html',{'feedb':feedb})
    else:
        return redirect('loginindex')

def report_edit(request,id):
    if 'foreign_id' in request.session:
        log=get_object_or_404(Report,id=id)
        if request.method=='POST':
            form3= ReportForm(request.POST, instance=log)
            if form3.is_valid():
                form3.save()
                return redirect('foreignhome')
        else:
            form3 = ReportForm(instance=log)
        return render(request, 'editreport.html',{'form3': form3})
    else:
        return redirect('loginindex')

def report_delete(request,id):
    user = get_object_or_404(Report, id=id)
    user.delete()
    return redirect('foreignhome')

def travelreportview(request):
    if 'travel_id' in request.session:
        tfeedb = Report.objects.all()
        return render(request,'travelreport.html', {'tfeedb': tfeedb})
    else:
        return redirect('loginindex')

def privateguide(request):
    if request.method == 'POST':
        form=PrivateguideForm(request.POST)
        form2=LoginForm(request.POST)
        if form.is_valid() and form2.is_valid():
            b=form2.save(commit=False)
            b.usertype='guide'
            b.save()
            a=form.save(commit=False)
            a.login_id=b
            a.save()


            return redirect('/')
    else:
        form = PrivateguideForm()
        form2 = LoginForm()
    return render(request, 'privateguide.html', {'form': form,'form2':form2})

def privateguideview(request):
    if 'public_id' in request.session:
        a=request.session.get('public_id')
        a1=get_object_or_404(Public,login_id=a,guidestatus='guide')
        private=Privateguide.objects.all()
        return render(request,'privateguideview.html',{'private':private})
    else:
        return redirect('loginindex')

def privateguide_change(request,id):
    if 'public_id' in request.session:
        log=get_object_or_404(Privateguide,id=id)
        if request.method=='POST':
            form= PrivateguideForm(request.POST, instance=log)
            if form.is_valid():
                form.save()
                return redirect('publichome')
        else:
            form = PrivateguideForm(instance=log)
        return render(request, 'privateguidechange.html',{'form': form})
    else:
        return redirect('loginindex')

def privateguide_remove(request,id):
    user = get_object_or_404(Privateguide, id=id)
    user.delete()
    return redirect('publichome')

def publicprivateguide(request):
    if 'public_id' in request.session:
        
        a=request.GET.get('search')
        
        guide=Privateguide.objects.filter(login_id__acceptstatus=1)
        if a:
            guide =guide.filter(location__icontains=a)
        return render(request, 'publicprivateguidesearch.html',{'guide':guide})
    else:
        return redirect('loginindex')

def foreignprivateguide(request):
    if 'foreign_id' in request.session:
        a = request.GET.get('search')
        # Start with all Privateguides whose login has acceptstatus=1
        pguide = Privateguide.objects.filter(login_id__acceptstatus=1)
        
        # Apply search filter if any
        if a:
            pguide = pguide.filter(location__icontains=a)

        return render(request, 'foreignprivateguidesearch.html', {'pguide': pguide})
    else:
        return redirect('loginindex')

from django.shortcuts import render, redirect, get_object_or_404
from .models import Guidebooking, Foreigners, Privateguide
from .forms import GuidebookingForm
from datetime import timedelta

def guidebooking(request, id, amount):
    if 'foreign_id' not in request.session:
        return redirect('loginindex')

    foreign_id = request.session.get('foreign_id')
    foreigner = get_object_or_404(Foreigners, login_id=foreign_id)
    guide = get_object_or_404(Privateguide, login_id=id)

    # Fetch all booked date ranges for the guide
    bookings = Guidebooking.objects.filter(guide_id=guide)
    unavailable_dates = []
    for booking in bookings:
        if booking.from_date and booking.to_date:
            current = booking.from_date
            while current <= booking.to_date:
                unavailable_dates.append(current.strftime('%Y-%m-%d'))
                current += timedelta(days=1)


    if request.method == 'POST':
        form = GuidebookingForm(request.POST)
        if form.is_valid():
            booking = form.save(commit=False)
            booking.foreign_id = foreigner
            booking.guide_id = guide
            from_date = form.cleaned_data['from_date']
            to_date = form.cleaned_data['to_date']
            duration = (to_date - from_date).days + 1
            booking.noofdays = duration
            total_amount = duration * int(amount)
            booking.save()
            return redirect('payment', booking.id, total_amount)
    else:
        form = GuidebookingForm()

    return render(request, 'guidebooking.html', {
        'form': form,
        'unavailable_dates': unavailable_dates
    })


def guidebookingview(request):
    if 'foreign_id' in request.session:
        foreign_id = request.session.get('foreign_id')
        foreigner = get_object_or_404(Foreigners, login_id=foreign_id)

        guideview = Guidebooking.objects.filter(foreign_id=foreigner).select_related(
            'guide_id'  # follow to Privateguide through Guide (Public)
        )

        return render(request, 'guidebookingview.html', {'guideview': guideview})
    else:
        return redirect('loginindex')

def guide_edit(request,id):
    if 'foreign_id' in request.session:
        log=get_object_or_404(Guidebooking,id=id)
        if request.method=='POST':
            form= GuidebookingForm(request.POST, instance=log)
            if form.is_valid():
                form.save()
                return redirect('foreignhome')
        else:
            form = GuidebookingForm(instance=log)
        return render(request, 'guidebookingedit.html',{'form': form})
    else:
        return redirect('loginindex')

def guide_cancel(request,id):
    c=get_object_or_404(Guidebooking,id=id)
    c.cancelstatus=1
    c.save()
    return redirect('foreignhome')

def guideview(request):
    if 'guide_id' in request.session:
        a=request.session.get('guide_id')
        a1=get_object_or_404(Privateguide,login_id=a)
        gviews=Guidebooking.objects.all()
        return render(request,'guideview.html',{'gviews':gviews})
    else:
        return redirect('loginindex')

# def payment(request,id,amount):
#     return render(request,'payment.html')

def guidebookpayment(request,id,amount):
    guide_id = None
    redirect_url = 'publichome'  # Default redirect
    user_type = None  # To identify which user is logged in

    # Determine which user is logged in
    if 'foreign_id' in request.session:
        guide_id = request.session.get('foreign_id')
        user_type = 'foreign'
        redirect_url = 'foreignhome'
    elif 'public_id' in request.session:
        guide_id = request.session.get('public_id')
        user_type = 'public'

    if guide_id is None:
        # User not logged in properly
        return redirect('login')  # or return an error page

    a1 = get_object_or_404(Login, id=guide_id)
    a2 = get_object_or_404(Guidebooking, id=id)

    if request.method == 'POST':
        form = PaymentForm(request.POST)
        if form.is_valid():
            p = form.save(commit=False)
            p.login_id = a2       # booking
            p.amount = amount
            p.guide_id = a1       # logged-in user
            p.bookid=None

            a2.paymentstatus = 1
            a2.save()
            p.save()

            return redirect(redirect_url)
    else:
        form = PaymentForm()

    return render(request, 'payment.html', {'form': form,'amount':amount})

def guidepaymentview(request):
    if 'public_id' in request.session:
        a=request.session.get('public_id')
        a1=get_object_or_404(Public,login_id=a,guidestatus='guide')
        payments=Payment.objects.all()
        return render(request,'guidepaymentview.html',{'payments':payments})
    else:
        return redirect('loginindex')

def guidebookingdetails(request):
    if 'guide_id' in request.session:
        a=request.session.get('guide_id')
        a1=get_object_or_404(Privateguide,login_id=a)
        guidedetail=Guidebooking.objects.filter(guide_id = a1)
        return render(request,'guidebookingdetails.html',{'guidedetail':guidedetail})
    else:
        return redirect('loginindex')

def refundpayment(request,id):
    r=get_object_or_404(Guidebooking,id=id)
    r.refundstatus=1
    r.save()
    return render(request,'payment.html')

def guidefeedback(request,id):
    if 'public_id' in request.session:
        a1=request.session.get('public_id')
        login_id=get_object_or_404(Login, id=a1)
        a2=get_object_or_404(Privateguide,id=id)
        if request.method=='POST':
            form3=GuidefeedbackForm(request.POST)
            if form3.is_valid():
                d=form3.save(commit=False)
                d.pu_id=login_id
                d.login_id=a2
                d.save()
                return redirect('publichome')
        else:
        
            form3=GuidefeedbackForm()
            
        return render(request,'guidefeedback.html',{'form3':form3})
    else:
        return redirect('loginindex')

def guidefeedbackview(request):
    if 'guide_id' in request.session:
        a=request.session.get('guide_id')
        a1=get_object_or_404(Privateguide,login_id=a)
        guidefeed=Guidefeedback.objects.all()
        return render(request,'guidefeedbackview.html',{'guidefeed':guidefeed})
    else:
        return redirect('loginindex')

def feedback_edit(request,id):
    if 'public_id' in request.session:
        log=get_object_or_404(Guidefeedback,id=id)
        if request.method=='POST':
            form3= GuidefeedbackForm(request.POST, instance=log)
            if form3.is_valid():
                form3.save()
                return redirect('publichome')
        else:
            form3 = GuidefeedbackForm(instance=log)
        return render(request, 'editguidefeedback.html',{'form3': form3})
    else:
        return redirect('loginindex')

def feedback_remove(request,id):
    user = get_object_or_404(Guidefeedback, id=id)
    user.delete()
    return redirect('publichome')

def foreignguidefeedback(request):
    if 'foreign_id' in request.session:
        foreignfeed=Guidefeedback.objects.all()
        return render(request,'foreignguidefeedback.html',{'foreignfeed':foreignfeed})
    else:
        return redirect('loginindex')

def publicguidefeedback(request):
    if 'public_id' in request.session:
        publicfeed=Guidefeedback.objects.all()
        return render(request,'publicguidefeedback.html',{'publicfeed':publicfeed})
    else:
        return redirect('loginindex')

def indianembassy(request):
    return render(request,'indianembassy.html')

def embassyforeigners(request):
    if 'embassy_id' in request.session:
        embassy=Foreigners.objects.all()
        return render(request,'embassyforeigners.html',{'embassy':embassy})
    else:
        return redirect('loginindex')

def cultural_art(request,id):
    if 'travel_id' in request.session:
        a1=request.session.get('travel_id')
        login_id=get_object_or_404(Travel,login_id=a1)
        rep=get_object_or_404(Package,id=id)
        
        if request.method=='POST':
            form=CulturalartForm(request.POST)
            if form.is_valid():
                d=form.save(commit=False)
                d.login_id=login_id
                d.packid=rep
                d.save()

                return redirect('pdisplay')
        else:
        
            form=CulturalartForm()
            
        return render(request,'culturalart.html',{'form':form})
    else:
        return redirect('loginindex')

def food_accomodation(request,id):
    if 'travel_id' in request.session:
        a1=request.session.get('travel_id')
        login_id=get_object_or_404(Travel,login_id=a1)
        rep=get_object_or_404(Package,id=id)
        
        if request.method=='POST':
            form=FoodandaccomodationForm(request.POST)
            if form.is_valid():
                d=form.save(commit=False)
                d.login_id=login_id
                d.packid=rep
                d.save()

                return redirect('pdisplay')
        else:
        
            form=FoodandaccomodationForm()
            
        return render(request,'foodaccomodation.html',{'form':form})
    else:
        return redirect('loginindex')

def visa_and_information(request,id):
    
        login_id=get_object_or_404(Foreigners,id=id)
        if request.method=='POST':
            form=VisaandinformationForm(request.POST,request.FILES)
            if form.is_valid():
                d=form.save(commit=False)
                d.login_id=login_id
                d.save()
                return redirect('indianembassy')
        else:
        
            form=VisaandinformationForm()
            
        return render(request,'visaandinformation.html',{'form':form})
    

def foreignvisa_download(request):
    if 'foreign_id' in request.session:
        visa=Visaandinformation.objects.all()
        return render(request,'foreignvisadownload.html',{'visa':visa})
    else:
        return redirect('loginindex')

def embassyvisaview(request):
    if 'embassy_id' in request.session:
        embassyvisa=Visaandinformation.objects.all()
        return render(request,'embassyvisadetailsview.html',{'embassyvisa':embassyvisa})
    else:
        return redirect('loginindex')

def visa_upload_edit(request,id):
    if 'embassy_id' in request.session:
        log=get_object_or_404(Visaandinformation,id=id)
        form = VisaandinformationForm(instance=log)
        if request.method=='POST':
            form = VisaandinformationForm(request.POST,request.FILES, instance=log)
            if form.is_valid():
                form.save()
                return redirect('indianembassy')
            else:
              form = VisaandinformationForm(instance=log)
        return render(request, 'embassyvisadetailedit.html',{'form': form})
    else:
        return redirect('loginindex')
    

def visa_upload_cancel(request,id):
    c=get_object_or_404(Visaandinformation,id=id)
    c.cancelstatus=1
    c.save()
    return redirect('indianembassy')

def passport(request,id):
    if 'foreign_id' in request.session:
        login_id=get_object_or_404(Foreigners,id=id)
        if request.method=='POST':
            form=ForeignersForm(request.POST,request.FILES)
            if form.is_valid():
                d=form.save(commit=False)
                d.login_id=login_id
                d.save()
                return redirect('foreignhome')
        else:
        
            form=ForeignersForm()
            
        return render(request,'visaandinformation.html',{'form':form})
    else:
        return redirect('loginindex')

def tourismspot(request):
    if 'admin_id' in request.session:
        if request.method=='POST':
            form=TourismspotForm(request.POST,request.FILES)
            print(form)
            if form.is_valid():
                d=form.save(commit=False)
                d.save()
            return redirect('adminindex')
        else:
         form=TourismspotForm()
        return render(request,'tourismspot.html',{'form':form})
    else:
        return redirect('loginindex')

def foreigntourismspot(request):
    if 'foreign_id' in request.session:
        a = request.GET.get('search')
        
        if a:
            spot = Tourismspot.objects.filter(
                Q(country__icontains=a) | 
                Q(state__icontains=a) | 
                Q(district__icontains=a) | 
                Q(location__icontains=a)
            )
        else:
            spot = Tourismspot.objects.all()  # Ensuring `spot` is defined for all cases

        return render(request, 'foreigntourismspot.html', {'spot': spot})
    else:
        return redirect('loginindex')

def publictourismspot(request):
    if 'public_id' in request.session:
        a = request.GET.get('search')
        
        if a:
            spot = Tourismspot.objects.filter(
                Q(country__icontains=a) | 
                Q(state__icontains=a) | 
                Q(district__icontains=a) | 
                Q(location__icontains=a)
            )
        else:
            spot = Tourismspot.objects.all()  # Ensuring `spot` is defined for all cases

        return render(request, 'publictourismspot.html', {'spot': spot})
    else:
        return redirect('loginindex')

def admintourismspotview(request):
    if 'admin_id' in request.session:
        adminspot=Tourismspot.objects.all()
        return render(request,'admintourismspott.html',{'adminspot':adminspot})
    else:
        return redirect('loginindex')

def tourismspot_edit(request,id):
    if 'admin_id' in request.session:
        log=get_object_or_404(Tourismspot,id=id)
        form = TourismspotForm(instance=log)
        if request.method=='POST':
            form = TourismspotForm(request.POST,request.FILES, instance=log)
            if form.is_valid():
                form.save()
                return redirect('adminindex')
            else:
             form = TourismspotForm(instance=log)
        return render(request, 'admintourismspotedit.html',{'form': form})
    else:
        return redirect('loginindex')

def tourismspot_delete(request,id):
    user = get_object_or_404(Tourismspot, id=id)
    user.delete()
    return redirect('adminindex')

from datetime import datetime

# def monthlypayment(request):
#     guide_id = request.session.get('public_id')
#     print(guide_id)
#     guide = get_object_or_404(Public, login_id=guide_id)
#     current_month = datetime.now().strftime('%B')  # ✅ 'May', 'June', etc.
#     current_year = datetime.now().year
#     # payments = Payment.objects.filter(guide_id=guide.id, month=current_month, date__year=current_year)
#     payments = Payment.objects.filter(
#     guide_id=guide.id,
#     month=current_month,
#     date__year=current_year
# )


#     # Calculate total monthly payment
#     total_amount = payments.aggregate(total=Sum('amount'))['total'] or 0
#     print(total_amount)

#     return render(request, 'monthlypayment.html', {'guide': guide, 'payments': payments, 'total_amount': total_amount})


def monthlypayment(request):
    if 'guide_id' in request.session:
        guide_id = request.session.get('guide_id')
        guide = get_object_or_404(Privateguide, login_id=guide_id)

        current_month = datetime.now().strftime('%B')  # e.g., "June"
        current_year = datetime.now().year

        # Get all Payments where the related Guidebooking has this guide
        payments = Payment.objects.filter(
            login_id__guide_id=guide,
            month=current_month,
            year=current_year,
            login_id__refundstatus=0
        )

        total_amount = payments.aggregate(total=Sum('amount'))['total'] or 0

        return render(request, 'guidepaymentview.html', {
            'guide': guide,
            'payments': payments,
            'total_amount': total_amount
        })
    else:
        return redirect('loginindex')

def logout(request):
    request.session.flush()
    return redirect('index')

def enquiry(request):
    if 'foreign_id' in request.session:
        a1=request.session.get('foreign_id')
        login_id=get_object_or_404(Foreigners,login_id=a1)
        
        
        if request.method=='POST':
            form=EnquiryForm(request.POST)
            if form.is_valid():
                d=form.save(commit=False)
                d.login_id=login_id
                
                d.save()

                return redirect('foreignhome')
        else:
        
            form=EnquiryForm()
            
        return render(request,'enquiry.html',{'form':form})
    else:
        return redirect('loginindex')

def enquiryview(request):
    if 'embassy_id' in request.session:
        enq=Enquiry.objects.all()
        return render(request,'enquiryview.html',{'enq':enq})
    else:
        return redirect('loginindex')

def reply(request,id):
        # a1=request.session.get('foreign_id')
        # login_id=get_object_or_404(Foreigners,login_id=a1)
        enq=get_object_or_404(Enquiry,id=id)
        
        if request.method=='POST':
            form=EnquiryreplyForm(request.POST,instance=enq)
            if form.is_valid():
                
             form.save()

            return redirect('indianembassy')
        else:
        
            form=EnquiryreplyForm(instance=enq)
            
        return render(request,'reply.html',{'form':form})

def replyview(request):
    if 'foreign_id' in request.session:
        enq=Enquiry.objects.all()
        return render(request,'replyview.html',{'enq':enq})
    else:
        return redirect('loginindex')

def enquiry_edit(request,id):
    if 'foreign_id' in request.session:
        log=get_object_or_404(Enquiry,id=id)
        if request.method=='POST':
            form = EnquiryForm(request.POST,request.FILES, instance=log)
            if form.is_valid():
                form.save()
                return redirect('foreignhome')
        else:
            form = EnquiryForm(instance=log)
        return render(request, 'enquiryedit.html',{'form': form})
    else:
        return redirect('loginindex')

def enquiry_delete(request,id):
    user = get_object_or_404(Enquiry, id=id)
    user.delete()
    return redirect('foreignhome')

def publicreport(request,id):
    if 'public_id' in request.session:
        a1=request.session.get('public_id')
        login_id=get_object_or_404(Login,id=a1)
        rep=get_object_or_404(Package,id=id)
        if request.method=='POST':
            form3=ReportForm(request.POST)
            if form3.is_valid():
                d=form3.save(commit=False)
                d.login_id=login_id
                d.packid=rep
                d.save()

                return redirect('publichome')
        else:
        
            form3=ReportForm()
            
        return render(request,'publicdailyreport.html',{'form3':form3})
    else:
        return redirect('loginindex')
    
def publicguidebooking(request,id,amount):
    if 'public_id' not  in request.session:
       return redirect('loginindex')

    public_id = request.session.get('public_id')
    public = get_object_or_404(Public, login_id=public_id)
    guide = get_object_or_404(Privateguide, login_id=id)

    # Fetch all booked date ranges for the guide
    bookings = Guidebooking.objects.filter(guide_id=guide)
    unavailable_dates = []
    for booking in bookings:
        if booking.from_date and booking.to_date:
            current = booking.from_date
            while current <= booking.to_date:
                unavailable_dates.append(current.strftime('%Y-%m-%d'))
                current += timedelta(days=1)


    if request.method == 'POST':
        form = GuidebookingForm(request.POST)
        if form.is_valid():
            booking = form.save(commit=False)
            booking.public_id = public
            booking.guide_id = guide
            from_date = form.cleaned_data['from_date']
            to_date = form.cleaned_data['to_date']
            duration = (to_date - from_date).days + 1
            booking.noofdays = duration
            total_amount = duration * int(amount)
            booking.save()
            return redirect('payment', booking.id, total_amount)
    else:
        form = GuidebookingForm()

    return render(request, 'guidebooking.html', {
        'form': form,
        'unavailable_dates': unavailable_dates
    })
    
def replyforeignview(request,id):
    if 'foreign_id' in request.session:
        reply=Enquiry.objects.filter(id=id)
        return render(request,'replyforeignview.html',{'reply':reply})
    else:
        return redirect('loginindex')

from django.http import HttpResponse
from django.core.files.base import File
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from io import BytesIO
from .models import Foreigners
import os
from django.conf import settings

# Define ID card size (CR80 format)
ID_CARD_SIZE = (85.6 * mm, 53.98 * mm)

def generate_temp_id(request, foreigner_id):
    try:
        foreigner = Foreigners.objects.get(id=foreigner_id)
    except Foreigners.DoesNotExist:
        return HttpResponse("Foreigner not found", status=404)

    # Create PDF in memory
    buffer = BytesIO()
    p = canvas.Canvas(buffer, pagesize=ID_CARD_SIZE)

    # Text content
    p.setFont("Helvetica-Bold", 10)
    p.drawString(10 * mm, 45 * mm, f"Name: {foreigner.name}")
    p.drawString(10 * mm, 40 * mm, f"Country: {foreigner.country}")
    p.drawString(10 * mm, 35 * mm, f"Gender: {foreigner.gender}")
    p.drawString(10 * mm, 30 * mm, f"DOB: {foreigner.dateofbirth}")
    p.drawString(10 * mm, 25 * mm, f"Contact: {foreigner.contact}")

    # Add QR Code if exists
    if foreigner.qr_code:
        qr_path = os.path.join(settings.MEDIA_ROOT, str(foreigner.qr_code))
        if os.path.exists(qr_path):
            p.drawImage(qr_path, 55 * mm, 20 * mm, width=25 * mm, height=25 * mm)

    # Footer text
    p.setFont("Helvetica-Oblique", 8)
    p.drawString(10 * mm, 10 * mm, "Temporary ID issued by Embassy")

    p.showPage()
    p.save()

    buffer.seek(0)

    # Save PDF to Foreigners model
    filename = f"temp_id_{foreigner.name.replace(' ', '_')}.pdf"
    foreigner.temporary_id_pdf.save(filename, File(buffer), save=True)

    # Reset buffer for HTTP response
    buffer.seek(0)
    return HttpResponse(buffer, content_type='application/pdf')

def adminheader(request):
    
       
        return render(request,'adminheader.html')

def foreignguidefeed(request,id):
    if 'foreign_id' in request.session:
        a1=request.session.get('foreign_id')
        login_id=get_object_or_404(Login, id=a1)
        a2=get_object_or_404(Privateguide,id=id)
        if request.method=='POST':
            form3=GuidefeedbackForm(request.POST)
            if form3.is_valid():
                d=form3.save(commit=False)
                d.pu_id=login_id
                d.login_id=a2
                d.save()
                return redirect('foreignhome')
        else:
        
            form3=GuidefeedbackForm()
            
        return render(request,'guidefeedback.html',{'form3':form3})
    else:
        return redirect('loginindex')
    
def ffeedback_edit(request,id):
    if 'foreign_id' in request.session:
        log=get_object_or_404(Guidefeedback,id=id)
        if request.method=='POST':
            form3= GuidefeedbackForm(request.POST, instance=log)
            if form3.is_valid():
                form3.save()
                return redirect('foreignhome')
        else:
            form3 = GuidefeedbackForm(instance=log)
        return render(request, 'editguidefeedback.html',{'form3': form3})
    else:
        return redirect('loginindex')
    
def ffeedback_remove(request,id):
    user = get_object_or_404(Guidefeedback, id=id)
    user.delete()
    return redirect('foreignhome')

def publicguidebookingview(request):
    if 'public_id' in request.session:
        public_id = request.session.get('public_id')
        public = get_object_or_404(Public, login_id=public_id)

        guideview = Guidebooking.objects.filter(public_id=public).select_related(
            'guide_id'  # follow to Privateguide through Guide (Public)
        )


        return render(request, 'publicguidebookingview.html', {'guideview': guideview})
    else:
        return redirect('loginindex')
    
def publicguide_edit(request,id):
    if 'public_id' in request.session:
        log=get_object_or_404(Guidebooking,id=id)
        if request.method=='POST':
            form= GuidebookingForm(request.POST, instance=log)
            if form.is_valid():
                form.save()
                return redirect('publichome')
        else:
            form = GuidebookingForm(instance=log)
        return render(request, 'publicguidebookingedit.html',{'form': form})
    else:
        return redirect('loginindex')

def publicguide_cancel(request,id):
    c=get_object_or_404(Guidebooking,id=id)
    c.cancelstatus=1
    c.save()
    return redirect('publichome')

def foreignpackagebookpayment(request, id, amount):
    guide_id = None
    redirect_url = 'publichome'  # Default redirect
    user_type = None  # To identify which user is logged in

    # Determine which user is logged in
    if 'foreign_id' in request.session:
        guide_id = request.session.get('foreign_id')
        user_type = 'foreign'
        redirect_url = 'foreignhome'
    elif 'public_id' in request.session:
        guide_id = request.session.get('public_id')
        user_type = 'public'
        redirect_url = 'publichome'
    if guide_id is None:
        # User not logged in properly
        return redirect('login')  # or return an error page

    a1 = get_object_or_404(Login, id=guide_id)
    a2 = get_object_or_404(Booking, id=id)
    

    if request.method == 'POST':
        form = PaymentForm(request.POST)
        if form.is_valid():
            p = form.save(commit=False)
            p.bookid = a2       # booking
            p.amount = amount
            p.guide_id = a1       # logged-in user
            
            a2.paymentstatus = 1
            a2.save()
            p.save()
            
            return redirect(redirect_url)
    else:
        form = PaymentForm()

    return render(request, 'payment.html', {'form': form,'amount':amount})

def gprofile(request):
    if 'guide_id' in request.session:
        a=request.session.get('guide_id')
        a1=get_object_or_404(Login,id=a)
        loginindata=get_object_or_404(Login,id=a1.id)
        travel_data=get_object_or_404(Privateguide,login_id=a1.id)
        if request.method=='POST':
            form=PrivateguideForm(request.POST,instance=travel_data)
            form1=EmailUpdate(request.POST,instance=loginindata)
            if form.is_valid() and form1.is_valid():
                form.save()
                form1.save()
                return redirect("privateguidehome")
        else:
            form = PrivateguideForm(instance=travel_data)
            form1 = EmailUpdate(instance=loginindata)
        return render(request, 'guideprofile.html',{'form': form,'form1':form1})
    else:
        return redirect('loginindex')
    
def ghome(request):
    return render(request,'privateguidehome.html')

def adminguideview(request):
    user2 = Privateguide.objects.all()
    return render(request,'adminguideview.html', {'user2':user2})

def accept_guide(request,id):
    user=get_object_or_404(Login,id=id)
    user.acceptstatus='1'
    user.save()
    return redirect('adminindex')

def reject_guide(request,id):
    user=get_object_or_404(Login,id=id)
    user.acceptstatus='2'
    user.save()
    return redirect('adminindex')

def allocate_guide(request):
    if 'travel_id' in request.session:
        privateview = Privateguide.objects.filter(login_id__acceptstatus=1)
        return render(request,'allocate_guide.html',{'privateview':privateview})
    else:
        return redirect('loginindex')
    
def package_booking_view(request):
    if 'foreign_id' in request.session:
        foreign_id = request.session.get('foreign_id')

        # Assuming foreign_id refers to a Login model instance
        bookview = Booking.objects.filter(login_id=foreign_id).select_related('packid')
      
        
        return render(request, 'package_booking_view.html', {'bookview': bookview})
    else:
        return redirect('loginindex')
    
def package_book_edit(request,id):
    if 'foreign_id' in request.session:
        log=get_object_or_404(Booking,id=id)
        if request.method=='POST':
            form= BookingForm(request.POST, instance=log)
            if form.is_valid():
                form.save()
                return redirect('package_booking_view')
        else:
            form = BookingForm(instance=log)
        return render(request, 'package_book_edit.html',{'form': form})
    else:
        return redirect('loginindex')
    
def package_book_cancel(request,id):
    c=get_object_or_404(Booking,id=id)
    c.cancelstatus=1
    c.save()
    return redirect('foreignhome')
   
def package_book_refund(request, id):
    booking = get_object_or_404(Booking, id=id)

    if booking.status == 1:
        booking.status = 2 
        booking.status = 3 # Mark as Refunded
        booking.save()

    return redirect('package_booking_view')

def admintravellogview(request):
    travellogs =Travellog.objects.all()
    return render(request,'admintravellogview.html', {'travellogs':travellogs})

def approve_travellog(request,id):
    user=get_object_or_404(Travellog,id=id)
    user.status='1'
    user.save()
    return redirect('adminindex')

def reject_travellog(request,id):
    user=get_object_or_404(Travellog,id=id)
    user.status='2'
    user.save()
    return redirect('adminindex')

def allocation(request,id):
    booking = Booking.objects.filter(packid_id=id, guide_id__isnull=True).first()
    if not booking:
        return HttpResponse("This package already has a guide allocated.")
    
    allocate =Privateguide.objects.filter(login_id__acceptstatus=1)

    today = timezone.now().date()
    active_guides = []
      # Check guide availability using Guidebooking table
    guide_bookings = Guidebooking.objects.filter(cancelstatus=0)
    for gbook in guide_bookings:
        try:
            end_date = gbook.currentdate.date() + timedelta(days=int(gbook.noofdays))
            if end_date > today:
                active_guides.append(gbook.guide_id.id)
        except:
            pass  # skip if invalid noofdays or missing guide_id
    return render(request,'guide_view.html', {'allocate':allocate,'booking_id': booking.id,'active_guides': active_guides})

def allocate_guidee(request,booking_id,id):
    booking = get_object_or_404(Booking, id=booking_id)
    guide = get_object_or_404(Privateguide, id=id)

    booking.guide_id = guide
    booking.save()
    return redirect('pdisplay')

def booking_agency_view(request):
    if 'travel_id' in request.session:
        travel_id = request.session.get('travel_id')
        trav = get_object_or_404(Travel,login_id = travel_id)
        packages = Package.objects.filter(login_id=trav)
        # print(packages)
        
        if not packages.exists():
            return render(request, 'booking_agency_view.html', {'packbookview': []})
        
        # prefetch related package and guide
        packbookview = Booking.objects.filter(packid__in=packages).select_related('packid', 'guide_id')
        return render(request, 'booking_agency_view.html', {'packbookview': packbookview})
    else:
        return redirect('loginindex')
    
def packagerefundpayment(request,id):
    r=get_object_or_404(Booking,id=id)
    r.refundstatus=1
    r.save()
    return render(request,'payment.html')

def public_package_view(request):
    if 'public_id' in request.session:
        public_id = request.session.get('public_id')

        # Assuming foreign_id refers to a Login model instance
        bookview = Booking.objects.filter(login_id=public_id).select_related('packid')
        
        return render(request, 'public_package_view.html', {'bookview': bookview})
    else:
        return redirect('loginindex')

# def public_package_edit(request,id):
#     if 'public_id' in request.session:
#         log=get_object_or_404(Booking,id=id)
#         if request.method=='POST':
#             form= BookingForm(request.POST, instance=log)
#             if form.is_valid():
#                 form.save()
#                 return redirect('public_package_view')
#         else:
#             form = BookingForm(instance=log)
#         return render(request, 'public_package_edit.html',{'form': form})
#     else:
#         return redirect('loginindex')
    
# def public_package_cancel(request,id):
#     c=get_object_or_404(Booking,id=id)
#     c.cancelstatus=1
#     c.save()
#     return redirect('publichome')

def addmember(request,id):
    a1=request.session.get('foreign_id')
    login_id=get_object_or_404(Foreigners,login_id=a1)
    enq=get_object_or_404(Foreigners,id=id)
    if request.method=='POST':
            form=ForeignersForm(request.POST,instance=enq)
            if form.is_valid():
                 form.save()
                 return redirect('foreignhome')
            else:
        
             form=ForeignersForm(instance=enq)
             return render(request,'addmember.html',{'form':form})





from django.db.models import Count


COUNTRY_CODES = {
    'India': 'in',
    'America': 'us',
    'United Kingdom': 'gb',
    'France': 'fr',
    'Germany': 'de',
    'Japan': 'jp',
    'Canada': 'ca',
    'Australia': 'au',
    'Brazil': 'br',
    'Italy': 'it',
    'Russia': 'ru',
    'China': 'cn',
    'South Korea': 'kr',
    'Spain': 'es',
    'Netherlands': 'nl',
    'Mexico': 'mx',
    'Sweden': 'se',
    'Norway': 'no',
    'New Zealand': 'nz',
    'Argentina': 'ar',
    'South Africa': 'za',
    'Saudi Arabia': 'sa',
    'UAE': 'ae',
    'Singapore': 'sg',
    'Malaysia': 'my',
    'Bangladesh': 'bd',
    'Nepal': 'np',
    'Pakistan': 'pk',
    'Sri Lanka': 'lk',
    'Thailand': 'th',
}

def country_chart_view(request):
    data = Foreigners.objects.values('country').annotate(total=Count('id')).order_by('-total')
    
    countries = []
    totals = []
    country_data = []

    for d in data:
        country = d['country']
        total = d['total']
        code = COUNTRY_CODES.get(country, '')  
        countries.append(country)
        totals.append(total)
        country_data.append({'name': country, 'total': total, 'code': code})

    return render(request, 'country_chart.html', {
        'countries': countries,
        'totals': totals,
        'country_data': country_data
    })



    
       
   
   
   











    




















    
    






  
    
        



