from django.shortcuts import render,redirect,get_object_or_404
from django.http import HttpResponse
from .forms import searchForm,guideForm,StockDetailsForm
from Chemist_Master.models import StockDetails

from django import views
from Chemist_Master.models import ChemistRegister
# Create your views here.

#used For adding new medicines 
def medi(request):
    form=StockDetailsForm(request.POST or None)
    if request.method == 'POST':
        if form.is_valid():
            form.save()
            return redirect('med:show')
    return render(request,'medindex.html',{'form':form})

def show1(request):
    abc = StockDetails.objects.all().order_by('-id')
    for item in abc:
        item.total_value = item.quantity * item.price
    return render(request,"show.html",{'a': abc})

def show(request,para):  
    medi = StockDetails.objects.all() if para == None else StockDetails.objects.filter(productName__icontains = para) 
    form = searchForm(data = request.POST) 
    return render(request,"search.html",{'medi':medi,'form': form})  

def update(request, id):  
    instance = get_object_or_404(StockDetails, id=id)
    form = StockDetailsForm(request.POST or None, instance=instance)  
    if request.method == 'POST':
        if form.is_valid():  
            form.save()  
            return redirect("med:show")  
    return render(request,'edit.html', {'medi': form})  

def destroy(request, id):  
    medi = get_object_or_404(StockDetails, id=id)  
    medi.delete()  
    return redirect("med:show")  

def open_details(request, id):
    medi = get_object_or_404(StockDetails, id=id)
    medi.total_value = medi.quantity * medi.price
    return render(request, 'med_details.html', {'medi': medi})

def mediProfileList(request,  para = None):
    abc=Medicine.objects.all() if para == None else Medicine.objects.filter(name__icontains = para)
    return render(request,'viewprofile.html',{'profiles' : abc})

class Search(views.View):

    def get(self, request, *args, **kwargs):
        form = searchForm(initial={'search' : ''})
        
        return render(request,'search.html',{'form': form})

    def post(self, request, *args, **kwargs):
        form = searchForm(data = request.POST)
        if form.is_valid():
            return redirect('med:profilesearch',para = form.cleaned_data['search'])   
        else:
            return render(request,'search.html',{'form': form})
