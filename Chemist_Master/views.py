from django.shortcuts import render,redirect
from django.http import request,HttpResponseRedirect,HttpResponse
from django.views.decorators.cache import cache_control
from Chemist_Master.models import *
from User_Master.models import *
from User_Master.models import UserQuery
from med.models import Medicine
from med.forms import MedicineForm
from Chemist_Master.forms import ChemistRegisterform,guideForm
from guide.models import guides
from django.core.paginator import Paginator
from datetime import date
import random
import json
import uuid
#email
import smtplib, ssl,pandas 
from .models import SK_Bills,ChemistRegister

from io import BytesIO
from django.http import HttpResponse
from django.template.loader import get_template

from xhtml2pdf import pisa

from django.http import HttpResponse
from django.views.generic import View
from plotly.offline import plot
from plotly.graph_objs import Scatter

from django.shortcuts import render, redirect
from django.core.mail import send_mail
from django.http import HttpResponse
import random
from .models import ChemistRegister
from django.contrib import messages
import pdfkit

#Chemist signin page
def chemist_signin(request):
    if request.method=="POST":
        print(request.POST['cid'])
        try:
            m = ChemistRegister.objects.get(cid=request.POST['cid'])
            if m.chemistpwd == request.POST['chemistpwd']:
                request.session['user'] = m.cid
                return redirect('chemist:ch_index')
            else:
                return render(request,'error.html')
        except:
            return render(request,'error.html')
    return render(request,'chemist_signin1.html')

# Showing inventory to chemist (REDIRECRETED TO ORDER PAGE)
@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def Uploaded_Medi(request):
    return redirect('chemist:order_medicine')

            
  # Update medicine {done by chemist}   
def update_med(request,id):
    if 'user' in request.session:
        medi = guides.objects.get(id=id)  
        form = guideForm(request.POST or None, instance = medi)  
        if form.is_valid():  
            form.save()  
            return redirect('chemist:uploaded_medi')
        return render(request,'edit.html', {'medi': medi}) 
    else:
        return redirect('chemist:ch_signin')
 
# delete medicine{done by chemist}
def delete_med(request, id):
    b = guides.objects.get(id=id)
    b.delete()
    return redirect('chemist:uploaded_medi')
    
# Chemist module home page
@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def chemist_index(request):
    if 'user' in request.session:
        return render(request,'chemist_index.html')
    else:
        return redirect('chemist:ch_signin')
        
from django.conf import settings

# chemist signup
def chemist_signup(request):
    if request.method == 'POST':
        obj = ChemistRegisterform(request.POST, request.FILES)
        if obj.is_valid():
            # Store data in session
            request.session['chemist_signup_data'] = request.POST.dict()
            otp = str(random.randint(1000, 9999))
            request.session['chemist_signup_otp'] = otp
            
            # Note: request.FILES cannot be easily stored in session. 
            # We'll save the file temporarily or just skip for now if it's too complex, 
            # but ideally we should handle it. For this project, let's try to handle it 
            # if we can, but sessions usually don't like file objects.
            # Simplified approach: handle basic info with OTP, file is optional.
            
            try:
                subject = 'OTP for Chemist Registration'
                message = f'Welcome to Invento! Your OTP for chemist registration is: {otp}'
                from_email = settings.EMAIL_HOST_USER
                recipient_list = [request.POST['cid']]
                send_mail(subject, message, from_email, recipient_list)
                return redirect('chemist:chemist_otpcheck_signup')
            except Exception as e:
                messages.error(request, f"Error sending verification email: {e}")
                return render(request, 'chemist_signup.html', {'obj': obj})
    else:
        obj = ChemistRegisterform()
        
    return render(request, 'chemist_signup.html', {'obj': obj})

def chemist_otpcheck_signup(request):
    if 'chemist_signup_otp' not in request.session or 'chemist_signup_data' not in request.session:
        return redirect('chemist:ch_signup')
        
    if request.method == 'POST':
        user_otp = request.POST.get('otp')
        sent_otp = request.session.get('chemist_signup_otp')
        
        if user_otp == sent_otp:
            data = request.session['chemist_signup_data']
            data.pop('csrfmiddlewaretoken', None)
            
            form = ChemistRegisterform(data)
            if form.is_valid():
                form.save()
                del request.session['chemist_signup_otp']
                del request.session['chemist_signup_data']
                messages.success(request, "Chemist registration successful! You can now sign in.")
                return redirect('chemist:ch_signin')
            else:
                messages.error(request, "Error during registration. Please try again.")
                return redirect('chemist:ch_signup')
        else:
            return render(request, 'verify_otp.html', {'error': 'Invalid OTP. Please try again.'})
            
    return render(request, 'verify_otp.html')

#chemist logout
def logout(request):
    request.session.flush()
    return redirect('chemist:ch_signin')
#chemist forgotpassword
def forgot_pass(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        request.session['username'] = email

        if not email:
            return render(request, 'email.html', {'error': 'Please enter your email.'})

        try:
            chemist = ChemistRegister.objects.get(cid=email)
        except ChemistRegister.DoesNotExist:
            return render(request, 'email.html', {'error': 'This email is not registered as a chemist.'})

        otp = ''.join(random.choices('0123456789', k=4))
        request.session['otp'] = otp

        subject = 'OTP for Chemist Password Reset'
        recipient_list = [email]
        from_email = settings.EMAIL_HOST_USER

        try:
            send_mail(subject, 'OTP: ' + otp, from_email, recipient_list, fail_silently=False)
        except Exception as e:
            return HttpResponse(f"<h3>Email could not be sent. Error: {str(e)}</h3>")

        return redirect('chemist:otpcheck')

    return render(request, 'email.html')


def otpcheck(request):
    if request.session.has_key('otp'):
        otp = request.session['otp']
        try:
            otpobj = request.POST.get('otp')
            if otpobj is None:
                return render(request, 'otp.html')
            if otp == otpobj:
                return redirect('chemist:newpassword')
            else:
                return HttpResponse("<a href = ''>Wrong OTP Entered.</a>")
        except:
            return redirect('chemist:ch_signin')
    return render(request, 'otp.html')


def newpassword(request):
    new_pass = request.POST.get('password')
    if request.method == 'POST':
        obj = ChemistRegister.objects.get(cid=request.session['username'])
        obj.chemistpwd = new_pass
        obj.save()
        return redirect('chemist:ch_signin')
    return render(request, 'forgotpassword.html')

from django.shortcuts import render
from .models import ChemistRegister

from django.contrib.auth.decorators import login_required

def chemist_profile(request):
    chemist = None
    email = request.session.get('user')

    if email:
        try:
            chemist = ChemistRegister.objects.get(cid=email)
        except ChemistRegister.DoesNotExist:
            chemist = None

    return render(request, 'chemist_profile.html', {'chemist': chemist})


@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def order_medicine(request):
    username = request.session['user']
    try:
        store = ChemistRegister.objects.get(cid=username)
    except ChemistRegister.DoesNotExist:
        messages.error(request, "Please sign in to access this page.")
        return redirect('chemist:ch_signin')
        
    prods = StockDetails.objects.all()

    if request.method == 'POST':
        order_json = request.POST.get('order_json')
        
        if order_json:
            try:
                order_items = json.loads(order_json)
                if not order_items:
                    messages.error(request, "No items added to the order.")
                    return redirect('chemist:order_medicine')

                # Generate a unique Bill ID for this batch
                batch_bill_id = f"ORDER-{uuid.uuid4().hex[:8].upper()}"
                
                for item in order_items:
                    prod_id = item.get('id')
                    qty = int(item.get('qty'))
                    order_date = item.get('date')
                    
                    stock_prod = StockDetails.objects.get(id=int(prod_id))
                    
                    # Double check stock on server side
                    if qty > stock_prod.quantity:
                        messages.warning(request, f"Skipped {stock_prod.productName}: Requested {qty} exceeds available {stock_prod.quantity}.")
                        continue

                    # Create ProductDetails entry
                    obj = ProductDetails()
                    obj.store_person = store
                    obj.productname = stock_prod.productName
                    obj.productquantity = qty
                    obj.date = order_date
                    obj.Bills_id = batch_bill_id
                    obj.manufactured_date = item.get('mfg')
                    obj.expiry_date = item.get('exp')
                    obj.save()

                messages.success(request, f"Batch order {batch_bill_id} placed successfully.")
                return redirect('chemist:ProductListView')

            except Exception as e:
                messages.error(request, f"Error processing order: {str(e)}")
                return redirect('chemist:order_medicine')

    return render(request, 'store/addproduct.html', {'username': username, 'prods': prods})

def query(request):
    if request.POST:
        obj = UserQuery()
        obj.name=request.POST['name']
        obj.email=request.POST['email']
        obj.subject=request.POST['subject']
        obj.message=request.POST['message']
        obj.save()
    return redirect('chemist:ch_index')


@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def ProductListView(request):
    if request.session.has_key('user'):
        username = request.session['user']
        try:
            store = ChemistRegister.objects.get(cid=username)
            model = ProductDetails.objects.filter(store_person=store)
            return render(request, 'store/productlist.html', {'data': model, 'username': username})
        except ChemistRegister.DoesNotExist:
            messages.error(request, "Chemist profile not found. Please sign in again.")
            return redirect('chemist:ch_signin')
    else:
        return redirect('chemist:ch_signin')


def DeleteProduct(request, id):
    if request.session.has_key('user'):
        username = request.session['user']
        try:
            # Check if chemist exists
            ChemistRegister.objects.get(cid=username)
            obj = ProductDetails.objects.get(id=id)
            obj.delete()
            messages.success(request, "Product record deleted.")
            return redirect('chemist:ProductListView')
        except ChemistRegister.DoesNotExist:
            return redirect('chemist:ch_signin')
        except ProductDetails.DoesNotExist:
            return redirect('chemist:ProductListView')
    else:
        return redirect('chemist:ch_signin')


def EditProduct(request, id):
    if request.session.has_key('user'):
        username = request.session['user']
        try:
            # Ensure the store exists
            ChemistRegister.objects.get(cid=username)
            model = ProductDetails.objects.get(id=id)
            if request.POST:
                model.productname = request.POST['productname']
                model.productquantity = request.POST['productquantity']
                # Check for batch dates in POST if they exist (from a future edit form update)
                if 'data' in request.POST:
                    model.date = request.POST['data']
                model.save()
                return redirect('chemist:ProductListView')
            return render(request, 'store/editproduct.html', {'data': model, 'username': username})
        except ChemistRegister.DoesNotExist:
            return redirect('chemist:ch_signin')
        except ProductDetails.DoesNotExist:
            messages.error(request, "Product not found.")
            return redirect('chemist:ProductListView')
    else:
        return redirect('chemist:ch_signin')

class ProductViewData():
    def __init__(self, name, date, status):
        self.name = name
        self.date = date
        self.status = status

def getStatusInStr(isStatus, isDeny):
    if isStatus == True:
        return "Accepted"
    else:
        if isDeny == True:
            return "Denied"
        return "Pending"

@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def Dashboard(request):
    if request.session.has_key('user'):
        username = request.session['user']
        store = ChemistRegister.objects.get(cid=username)

        pdBill = SK_Bills.objects.filter(store_person=store)
        Bcount = 0
        bset = set()
        for i in pdBill:
            bset.add(str(i.Bill_No))

        print(bset)
        bset = list(bset)
        # bset.sort()
        print(bset)

        model = ProductDetails.objects.filter(store_person=store).count()
        today_stock = ProductDetails.objects.filter(
            store_person=store, date=date.today())
        qty = 0
        today_date = date.today
        print(today_date)

        acceptedData = ProductDetails.objects.filter(store_person=store)
        acceptedData = map(lambda product: ProductViewData(getattr(product, 'productname'), getattr(product, 'date'), getStatusInStr(getattr(product, 'status'), getattr(product, 'isDeny'))), acceptedData)

        for i in today_stock:
            qty += i.productquantity
        return render(request, 'store/dashboard.html', {'acceptedData' : acceptedData, 'bset': bset, 'Bcount': len(bset), 'data': model, 'total': qty, 'date': today_date, 'username': username})
    else:
        return redirect('chemist:ch_signin')

def SK_View_Bills(request, ids):
    print(ids)
    pdBill = SK_Bills.objects.filter(Bill_No=ids)
    tot = 0.0
    date = ""
    sperson = ''
    for i in pdBill:
        date = i.date_data
        sperson = i.store_person
        tot += float(i.pd_tot)
    return render(request, 'store/SK_Order_Bill.html', {'billNo': ids, 'sperson': sperson, 'ddate': date, 'tot': tot, 'BillDes': pdBill})

def render_to_pdf(template_src, context_dict={}):
    template = get_template(template_src)
    html = template.render(context_dict)
    result = BytesIO()
    pdf = pisa.pisaDocument(BytesIO(html.encode("UTF-8")), result)
    if not pdf.err:
        return HttpResponse(result.getvalue(), content_type='application/pdf')
    return None



def SK_Create_Pdf(request, dt):
    if request.session.has_key('user'):
        pdBill = SK_Bills.objects.filter(Bill_No=dt)

        store = None
        grand_tot = 0.0
        bill_items = []

        for i in pdBill:
            if store is None:
                store = i.store_person  # ChemistRegister object via FK

            bill_items.append({
                'name': str(i.pd_nm),
                'price': i.pd_price,
                'qty': i.pd_qty,
                'total': i.pd_tot,
            })
            grand_tot += float(i.pd_tot)

        if store is None:
            return HttpResponse("No bill data found.", status=404)

        data = {
            'store': store,
            'bill_items': bill_items,
            'grand_tot': round(grand_tot, 2),
            'bill_no': dt,
        }
        pdf = render_to_pdf('admin/Create_Pdf.html', data)
        return HttpResponse(pdf, content_type='application/pdf')
    else:
        return redirect('chemist:ch_signin')
