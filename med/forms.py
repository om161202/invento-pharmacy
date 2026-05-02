from django import forms
from med.models import Medicine
from guide.models import guides
from Chemist_Master.models import StockDetails

class MedicineForm(forms.ModelForm):
    
    class Meta:
        model = Medicine
        fields = "__all__"

class searchForm(forms.Form):
    search = forms.CharField(max_length= 200,label = "Please Do search Here")


class guideForm(forms.ModelForm):
    class Meta:
        model = guides
        fields = "__all__"

class StockDetailsForm(forms.ModelForm):
    class Meta:
        model = StockDetails
        fields = ['productName', 'quantity', 'price', 'medicine_contents', 'manufactured_date', 'expiry_date']
        widgets = {
            'manufactured_date': forms.DateInput(attrs={'type': 'date'}),
            'expiry_date': forms.DateInput(attrs={'type': 'date'}),
        }