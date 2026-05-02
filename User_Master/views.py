from django.shortcuts import render,redirect,get_object_or_404
from django.http import request,HttpResponseRedirect,HttpResponse,JsonResponse
from django.views.decorators.cache import cache_control
from django.contrib.auth import update_session_auth_hash
from django.contrib import messages
from django.db.models import Q
from .models import UserRegister,cart,UserQuery,guides
from .forms import UserRegisterForm,UserQueryForm
from Chemist_Master.models import StoreDetails,ProductDetails,StockDetails,SK_Bills,ChemistRegister
from med.models import Medicine


import csv
import pandas as pd 
import numpy as np 
from sklearn.linear_model import LinearRegression


import random
#email
import smtplib, ssl


from io import BytesIO
from django.http import HttpResponse
from django.template.loader import get_template

from xhtml2pdf import pisa

from django.http import HttpResponse
from django.views.generic import View

import pdfkit
import pytz
import datetime


# from practice.decorator import status
from plotly.offline import plot
from plotly.graph_objs import Scatter

import pdfkit
@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def createGraph(request):
    bills = SK_Bills.objects.all()
    bills_store = list(set([b.store_person for b in bills]))
    bills_products = list(set([b.pd_nm for b in bills]))
    
    if request.method == "POST":
        try:
            s = request.POST.get("store")
            p = request.POST.get("product")
            target_year_str = request.POST.get("year")
            
            if not s or not p or not target_year_str:
                return render(request, 'admin/newgraph.html', {'store': bills_store, 'product': bills_products, 'error': "Please select all fields."})

            target_year = int(target_year_str)
            
            # Filter bills for the specific store and product
            store_obj = ChemistRegister.objects.get(cid=s)
            bills_requested = SK_Bills.objects.filter(store_person=store_obj, pd_nm=p).order_by('date_data')

            if not bills_requested.exists():
                return render(request, 'admin/newgraph.html', {'no_data': True, 'store': bills_store, 'product': bills_products})

            # Aggregate data by year
            year_data = {}
            for b in bills_requested:
                if b.date_data:
                    yr = b.date_data.year
                    year_data[yr] = year_data.get(yr, 0) + b.pd_qty

            years = sorted(list(year_data.keys()))
            quantities = [year_data[y] for y in years]

            data_for_table = [[y, q] for y, q in zip(years, quantities)]

            if len(years) < 2:
                # Not enough points for regression, just show the data
                return render(request, 'admin/newgraph.html', {
                    'data': data_for_table, 
                    'store': bills_store, 
                    'product': bills_products,
                    'no_graph': "Need sales data from at least 2 different years for a trend prediction."
                })

            # Machine Learning - Linear Regression
            X = np.array(years).reshape(-1, 1)
            y = np.array(quantities).reshape(-1, 1)
            
            model = LinearRegression()
            model.fit(X, y)
            
            prediction = model.predict(np.array([[target_year]]))
            predicted_val = max(0, round(float(prediction[0][0])))

            # Add prediction to table data for visualization
            data_for_table.append([target_year, predicted_val])
            
            # Prepare plotting data
            plot_years = years + [target_year]
            plot_quantities = quantities + [predicted_val]

            plot_div = plot([Scatter(x=plot_years, y=plot_quantities,
                                    mode='lines+markers', name='Sales Trend',
                                    opacity=0.8, marker_color='green')],
                            output_type='div')

            return render(request, 'admin/newgraph.html', {
                'year': target_year,
                's': s,
                'p': p,
                'store': bills_store, 
                'product': bills_products, 
                'plot_div': plot_div, 
                'data': data_for_table
            })
            
        except Exception as e:
            return render(request, 'admin/newgraph.html', {
                'store': bills_store, 
                'product': bills_products,
                'no_graph': f"An error occurred: {str(e)}"
            })

    return render(request, 'admin/newgraph.html', {'store': bills_store, 'product': bills_products})

@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def add_stock(request, id=None):
    if not (request.session.has_key('user') or request.user.is_authenticated):
        return redirect('user:admin_login')

    instance = None
    if id:
        instance = get_object_or_404(StockDetails, id=id)

    if request.method == "POST":
        name = request.POST.get('productName')
        qty = request.POST.get('quantity')
        price = request.POST.get('price')
        
        if instance:
            instance.productName = name
            instance.quantity = qty
            instance.price = price
            instance.save()
            messages.success(request, f"Updated {name} in stock.")
        else:
            StockDetails.objects.create(productName=name, quantity=qty, price=price)
            messages.success(request, f"Added {name} to stock.")
        
        return redirect('user:view_stock')

    return render(request, 'admin/add_stock.html', {'instance': instance})

@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def view_stock(request):
    if not (request.session.has_key('user') or request.user.is_authenticated):
        return redirect('user:admin_login')
    
    stocks = StockDetails.objects.all()
    return render(request, 'admin/view_stock.html', {'stocks': stocks})

@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def delete_stock(request, id):
    if not (request.session.has_key('user') or request.user.is_authenticated):
        return redirect('user:admin_login')
    
    stock = get_object_or_404(StockDetails, id=id)
    name = stock.productName
    stock.delete()
    messages.success(request, f"Deleted {name} from stock.")
    return redirect('user:view_stock')


# User signin 
def signin(request):
    if request.POST:
        email = request.POST['uid']
        pass1 = request.POST['userpwd']
        try:
            valid = UserRegister.objects.get(uid=email,userpwd=pass1)
            if valid:
                request.session['user'] = email
                return redirect('user:admin_dashboard')
            else:
                return render(request,'error.html')
        except:
            return render(request,'error.html')
    return render(request,'signin1.html')

from django.contrib.auth import authenticate, login as django_login

def Adminlogin(request):
    if request.method == "POST":
        username_or_email = request.POST.get('email')
        pass1 = request.POST.get('password1')
        
        # 1. Try regular Django authentication (for superusers/staff)
        user = authenticate(request, username=username_or_email, password=pass1)
        if user is not None:
            django_login(request, user)
            request.session['user'] = user.username
            return redirect('user:admin_dashboard')
            
        # 2. Try custom UserRegister (legacy/custom flow)
        try:
            valid = UserRegister.objects.get(uid=username_or_email, userpwd=pass1)
            if valid:
                request.session['user'] = username_or_email
                return redirect('user:admin_dashboard')
        except UserRegister.DoesNotExist:
            pass
            
        messages.error(request, "Invalid Details")
    return render(request, 'admin/adminlogin.html')

#User logout
def logout(request):
    request.session.flush()
    return redirect('user:index')

#User index
def index(request):

    return render(request,'index.html')

#User Index{This indexpage will open after doing signin}
def index1(request):
    if 'user' in request.session:
        qur=UserQueryForm(request.POST)
        if qur.is_valid():
            qur.save()
            messages.success(request,'Message sent..')
        return render(request,'index1.html',{'qur':qur})
    else:
        return redirect('user:signin')

@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def admin_messages(request):
    if not (request.session.has_key('user') or request.user.is_authenticated):
        return redirect('user:admin_login')
    
    queries = UserQuery.objects.all().order_by('-id')
    return render(request, 'admin/messages.html', {'queries': queries})

@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def delete_message(request, id):
    if not (request.session.has_key('user') or request.user.is_authenticated):
        return redirect('user:admin_login')
    
    msg = get_object_or_404(UserQuery, id=id)
    msg.delete()
    messages.success(request, "Message deleted successfully.")
    return redirect('user:admin_messages')


from django.conf import settings
from django.core.mail import send_mail
import random

# User register
def signup(request):
    if request.method == 'POST':
        obj = UserRegisterForm(request.POST)
        if obj.is_valid():
            # Store data in session instead of saving to DB
            request.session['signup_data'] = request.POST.dict()
            otp = str(random.randint(1000, 9999))
            request.session['signup_otp'] = otp
            
            # Send OTP email
            try:
                subject = 'OTP for Registration Verification'
                message = f'Welcome to Invento! Your OTP for registration is: {otp}'
                from_email = settings.EMAIL_HOST_USER
                recipient_list = [request.POST['uid']]
                send_mail(subject, message, from_email, recipient_list)
                return redirect('user:signup_otp_check')
            except Exception as e:
                messages.error(request, f"Error sending verification email: {e}")
                return render(request, 'signup.html', {'obj': obj})
                
    else:
        obj = UserRegisterForm()
        
    return render(request, 'signup.html', {'obj': obj})

def signup_otpcheck(request):
    if 'signup_otp' not in request.session or 'signup_data' not in request.session:
        return redirect('user:signup')
        
    if request.method == 'POST':
        user_otp = request.POST.get('otp')
        sent_otp = request.session.get('signup_otp')
        
        if user_otp == sent_otp:
            # OTP matches, Create the user
            data = request.session['signup_data']
            # Remove csrf token from data before saving or using in form
            data.pop('csrfmiddlewaretoken', None)
            
            form = UserRegisterForm(data)
            if form.is_valid():
                form.save()
                # Clear session
                del request.session['signup_otp']
                del request.session['signup_data']
                messages.success(request, "Registration successful! You can now sign in.")
                return redirect('user:signin')
            else:
                messages.error(request, "Error during registration. Please try again.")
                return redirect('user:signup')
        else:
            return render(request, 'verify_otp.html', {'error': 'Invalid OTP. Please try again.'})
            
    return render(request, 'verify_otp.html')
    

# User can search for medicines using this function
def search(request):
    try:
        serch = request.GET.get('query')
    except:
        serch = None
    if  serch:
        med = guides.objects.all().filter(Q(mname__icontains= serch) | Q(drug__icontains = serch) | Q(symptoms__icontains = serch) | Q(diseases__icontains = serch) )
        data = {
            'med':med
        }
    else:
        data={}
    return render(request,'search1.html',data)

# Forgot Password

from .models import UserRegister  # Ensure you have this import
from django.shortcuts import render, redirect
from django.http import HttpResponse
import random, ssl, smtplib

def forgot_pass(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        request.session['username'] = email

        # Check if user exists
        try:
            user = UserRegister.objects.get(uid=email)
        except UserRegister.DoesNotExist:
            return render(request, 'email.html', {'error': 'This email is not registered.'})

        # If user exists, send OTP
        otp = ''.join(random.choices('0123456789', k=4))
        request.session['otp'] = otp

        try:
            subject = 'OTP for Password Reset'
            message = f"Your OTP for password reset is: {otp}"
            from_email = settings.EMAIL_HOST_USER
            recipient_list = [email]
            send_mail(subject, message, from_email, recipient_list)
        except Exception as e:
            return HttpResponse(f"Failed to send email: {e}")

        return redirect('user:otp_check')

    return render(request, 'email.html')



def otpcheck(request):
    if request.session.has_key('otp'):
        otp = request.session['otp']
        try:
            otpobj = request.POST.get('otp')
            if otpobj == None:
                return render(request,'otp.html')
            if otp == request.POST.get('otp'):
                return redirect('user:new_password')
            else:
                return HttpResponse("<a href = ''>Wrong OTP Entered.</a>")
        except:
            return redirect('user:signin')
    return render(request,'otp.html')

def newpassword(request):
    new_pass = request.POST.get('password')
    if request.method == 'POST':
        obj = UserRegister.objects.get(uid = request.session['username'])
        obj.userpwd = new_pass
        obj.save()
        return redirect('user:signin')
    return render(request,'forgotpassword.html')
#Add to cart 



def add_to_cart(request):
    if 'user' in request.session:
        data = request.session['user']
        ur = UserRegister.objects.get(uid=data)
        context={}
        items = cart.objects.filter(user = ur)
        context['items'] = items
        context['users'] = ur

        if request.method == "POST":
            mid = request.POST["mid"]
            qty = request.POST["qty"]
            # data = request.user.id
            is_exist =  cart.objects.filter(medicine__id = mid,user = ur,status= False)
            if len(is_exist)>0:
                context['msz'] = "Alredy in your cart"
                context['cls'] = "alert alert-warning"
            else:
                medicine = get_object_or_404(guides,id=mid)
                # usr = get_object_or_404(UserRegister,id=request.user.id)
                c = cart(user=ur ,medicine = medicine, quantity=qty)
                c.save()
                context['msz'] = "Added in your cart"
                context['cls'] = "alert alert-success"
              
        return render(request,'cart.html',context)
    else:
        return redirect('logout')

def get_cart_data(request):
    if 'user' in request.session:
        data = request.session['user']
        ur = UserRegister.objects.get(uid=data)
        items =  cart.objects.filter(user=ur, status=False)
        total,quantity = 0,0
        for i in items:
            total += float(i.medicine.package_price)*i.quantity
            quantity += float(i.quantity)

        res = {
            "Total":total, 
            "quan":quantity
        }
        return JsonResponse(res)
    else:
        return redirect('logout')

def change_quan(request):
    if "quantity" in request.GET:
        cid = request.GET["cid"]
        qty = request.GET["quantity"]
        cart_obj = get_object_or_404(cart,id=cid)
        cart_obj.quantity = qty
        cart_obj.save()
        return HttpResponse(cart_obj.quantity )
    
    if "delete_cart" in request.GET:
        id =request.GET["delete_cart"]
        cart_obj = get_object_or_404(cart,id=id)
        cart_obj.delete()
        return HttpResponseRedirect('/cart/')


@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def AdminDashboard(request):
    if request.session.has_key('user') or request.user.is_authenticated:
        auser = request.session.get('user') or request.user.username

        # Get system statistics
        total_pharmacies = ChemistRegister.objects.count()
        present_medicine = StockDetails.objects.count()
        active_orders = ProductDetails.objects.filter(status=False).count()
        
        # Calculate unique bills count
        bills_queryset = SK_Bills.objects.values('Bill_No').distinct()
        total_bills = bills_queryset.count()

        model = ChemistRegister.objects.all()

        data = {
            'data': model,
            'auser': auser,
            'total_pharmacies': total_pharmacies,
            'present_medicine': present_medicine,
            'active_orders': active_orders,
            'total_bills': total_bills
        }

        # Handling search on dashboard
        q = request.GET.get('search')
        if q:
            product = ChemistRegister.objects.filter(
                Q(StoreName__icontains=q) | Q(PersonName__icontains=q))
            data['StoreDetails'] = product
            
        return render(request, 'admin/dashboard.html', data)
    else:
        return redirect('user:signin')

@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def viewstore(request, id):

    if request.session.has_key('user'):
        model = ChemistRegister.objects.get(id=id)
        prods = ProductDetails.objects.filter(store_person=model, status=False, isDeny=False).order_by('-id')
        listproduct=[]
        for i in prods:
            try:
                # Get the matching stock item (try to find exact match if possible, or just the first match)
                d = StockDetails.objects.filter(productName=i.productname).first()
                stock_qty = d.quantity if d else 0
            except:
                stock_qty = 0
                
            a={
                'stockqty': stock_qty,
                'productquantity': i.productquantity,
                'id': i.pk,
                'productname': i.productname,
                'date': i.date,
                'mfg': i.manufactured_date,
                'exp': i.expiry_date,
                'bill_id': i.Bills_id
            }
            listproduct.append(a)

            
        return render(request, 'admin/storedetails.html', {'data': model, 'prod': listproduct})
    else:
        return redirect('user:signin')


@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def editstore(request, id):
    if request.session.has_key('user'):
        email = request.session['user']
        obj1 = ChemistRegister.objects.get(id=id)
        # a = profileform(instance=obj)
        # obj1 = StoreDetails.objects.all()
        if request.POST:
            obj1.StoreName = request.POST['StoreName']
            obj1.email = request.POST['email']
            request.session['auser'] = request.POST['email']
            obj1.PersonName = request.POST['PersonName']
            obj1.Contact = request.POST['Contact']
            obj1.add1 = request.POST['add1']
            obj1.save()
            return redirect('user:admin_dashboard')

        return render(request, 'admin/editstore.html', {'shop': obj1})
    else:
        return redirect('user:signin')



def accepteddata(request, sk, id):
    print("=============================================")
    print(f"shope = {sk} -----  prod{id}")
    p_qty = 0
    p_nm = ""
    obj = ProductDetails.objects.get(id=id)
    obj.status = True
    p_nm = obj.productname
    p_qty = obj.productquantity
    obj.save()

    print(obj)
    product_obj = StockDetails.objects.get(productName=p_nm)
    print(product_obj)
    product_obj.quantity -= p_qty
    product_obj.save()
    print("=============================================")
    return redirect('user:viewstore', sk)

def billdata(request, dt):
    # print(dt)
    sp = str(dt)
    print(sp)
    SD = ChemistRegister.objects.get(cid=str(sp))
    print("======================")
    print(SD)
    Order_Data = {}

    obj_data = ProductDetails.objects.filter(status=True, store_person=SD)
    show = False
    new = {}
    grand_tot = 0.0

    for i in obj_data:
        if i.Bills_id != "" and i.Bills_id is not None:
            show = True
            
        recd_data = {}
        prod_qty = int(i.productquantity)
        
        try:
            data = StockDetails.objects.get(productName=i.productname)
            price = float(data.price)
        except StockDetails.DoesNotExist:
            price = 0.0
            
        rec = price * prod_qty
        grand_tot += rec
        
        recd_data["prod_price"] = rec
        recd_data["prod_qty"] = prod_qty
        recd_data['real_price'] = price
        new[str(i.productname)] = recd_data

    Order_Data[SD] = new
    print(Order_Data)
    print("======================")

    return render(request, 'admin/billdata.html', {'data': Order_Data, 'grand_tot': grand_tot, 'show': show})



def denieddata(request, sk, id):
    print("=============================================")
    print(f"shope = {sk} -----  prod{id}")
    p_qty = 0
    p_nm = ""
    obj = ProductDetails.objects.get(id=id)
    obj.isDeny = True
    obj.status = False
    p_nm = obj.productname
    p_qty = obj.productquantity
    obj.save()

    # print(obj)
    # product_obj = StockDetails.objects.get(productName=p_nm)
    # print(product_obj)
    # product_obj.quantity -= p_qty
    # product_obj.save()
    print("=============================================")
    return redirect('user:viewstore', sk)






def deletestore(request, id):
    if request.session.has_key('user'):
        model = ChemistRegister.objects.get(id=id)
        model.delete()
        return redirect('user:admin_dashboard')
    else:
        return redirect('user:admin_login')




@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def Confirm_Orders(request):
    if not (request.session.has_key('user') or request.user.is_authenticated):
        return redirect('user:admin_login')
        
    obj = ProductDetails.objects.filter(status=True)
    Order_Data = {}

    for item in obj:
        if not item.store_person:
            continue
            
        chemist_id = str(item.store_person.cid)
        
        # Initialize dictionary for this chemist if not exists
        if chemist_id not in Order_Data:
            Order_Data[chemist_id] = {
                "prod_price": 0.0,
                "prod_qty": 0,
                "qty": 0,
                "show": False,
                "chemist_obj": item.store_person  # store the object if needed
            }
        
        try:
            stock = StockDetails.objects.get(productName=item.productname)
            price = stock.price
        except StockDetails.DoesNotExist:
            price = 0.0
            
        item_total = float(price) * float(item.productquantity)
        
        Order_Data[chemist_id]["qty"] += 1
        Order_Data[chemist_id]["prod_qty"] += int(item.productquantity)
        Order_Data[chemist_id]["prod_price"] += item_total
        
        if item.Bills_id != "" and item.Bills_id is not None:
            Order_Data[chemist_id]["show"] = True
            
    # Format prod_price accurately
    for key in Order_Data:
        Order_Data[key]["prod_price"] = round(Order_Data[key]["prod_price"], 2)

    return render(request, 'admin/Confirm_orders.html', {'orders': Order_Data})

def render_to_pdf(template_src, context_dict={}):
    template = get_template(template_src)
    html = template.render(context_dict)
    result = BytesIO()
    pdf = pisa.pisaDocument(BytesIO(html.encode("UTF-8")), result)
    if not pdf.err:
        return HttpResponse(result.getvalue(), content_type='application/pdf')
    return None


def Create_Pdf(request, dt):
    if request.session.has_key('user'):
        time_now = datetime.datetime.now()
        # Create a unique bill number
        bill_no = 'SKB-' + time_now.strftime('%Y%m%d%H%M%S')
        
        sp = str(dt)
        try:
            SD = ChemistRegister.objects.get(cid=str(sp))
        except ChemistRegister.DoesNotExist:
            return HttpResponse("Chemist not found", status=404)
            
        obj_data = ProductDetails.objects.filter(status=True, store_person=SD, isDeny=False)
        
        if not obj_data.exists():
            return HttpResponse("No items to bill", status=400)

        bill_items = []
        grand_tot = 0.0
        
        for i in obj_data:
            prod_qty = int(i.productquantity)
            try:
                stock_data = StockDetails.objects.get(productName=i.productname)
                price = float(stock_data.price)
            except StockDetails.DoesNotExist:
                price = 0.0
                
            subtotal = price * prod_qty
            grand_tot += subtotal
            
            # Add to list for PDF template
            bill_items.append({
                'name': i.productname,
                'price': price,
                'qty': prod_qty,
                'total': subtotal
            })

            # Save to permanent Bill Records
            skObj = SK_Bills()
            skObj.store_person = SD
            skObj.Bill_No = bill_no
            skObj.pd_nm = i.productname
            skObj.pd_price = price
            skObj.pd_qty = prod_qty
            skObj.pd_tot = subtotal
            skObj.date_data = i.date or datetime.date.today()
            skObj.save()
            
            # Mark as processed or delete? Original code deleted it.
            # i.delete() # Deleting is risky if PDF generation fails, but matches original intent.
            # Let's mark it as billed by setting Bills_id instead of deleting if we want to keep history,
            # but the existing logic seems to use SK_Bills for history.
            i.Bills_id = bill_no
            i.status = True # Already True but to be sure
            i.save()
            # For now, let's keep the delete if the user specifically wanted to move it to SK_Bills
            # Actually, the original code had i.delete() at the end of the (missing) loop.
            i.delete()

        data = {
            'bill_no': bill_no,
            'store': SD,
            'bill_items': bill_items,
            'grand_tot': round(grand_tot, 2)
        }
        
        pdf = render_to_pdf('admin/Create_Pdf.html', data)
        if pdf:
            response = HttpResponse(pdf.content, content_type='application/pdf')
            response['Content-Disposition'] = f'attachment; filename="Bill_{bill_no}.pdf"'
            return response
        return HttpResponse("Error generating PDF", status=500)
    else:
        return redirect('user:signin')

@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def allbill(request):
    if 'user' in request.session:
        pdBill = SK_Bills.objects.all().order_by('-date_data')
        
        blist = []
        seen_bills = set()
        for i in pdBill:
            bill_no = str(i.Bill_No)
            if bill_no not in seen_bills:
                seen_bills.add(bill_no)
                # Aggregate data for this bill
                bill_items = SK_Bills.objects.filter(Bill_No=bill_no)
                total_items = bill_items.count()
                total_amount = sum(item.pd_tot for item in bill_items)
                chemist_name = ''
                chemist_email = ''
                if i.store_person:
                    chemist_name = i.store_person.chemistfname or str(i.store_person)
                    chemist_email = i.store_person.cid
                datadict = {
                    'name': chemist_name,
                    'email': chemist_email,
                    'Billno': bill_no,
                    'billdate': i.date_data,
                    'total_items': total_items,
                    'total_amount': round(total_amount, 2),
                }
                blist.append(datadict)
        
        total_bills = len(blist)
        grand_total = sum(b['total_amount'] for b in blist)
        
        return render(request, 'allbill.html', {
            'pdBill': blist,
            'total_bills': total_bills,
            'grand_total': round(grand_total, 2),
        })
    else:
        return redirect('user:signin')

def delete_bill(request, bill_no):
    if 'user' in request.session:
        SK_Bills.objects.filter(Bill_No=bill_no).delete()
        messages.success(request, f"Bill {bill_no} deleted successfully.")
        return redirect('user:allbill')
    else:
        return redirect('user:signin')

@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def user_profile(request):
    if 'user' not in request.session:
        return redirect('user:signin')

    email = request.session['user']
    try:
        user = UserRegister.objects.get(uid=email)
        return render(request, 'user_profile.html', {'user': user})
    except UserRegister.DoesNotExist:
        return redirect('user:signin')
