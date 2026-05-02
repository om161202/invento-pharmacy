from django.urls import path
from Chemist_Master.views import SK_Create_Pdf,SK_View_Bills,Dashboard,DeleteProduct,EditProduct,ProductListView,order_medicine,chemist_index,chemist_signup,chemist_signin,query,Uploaded_Medi,update_med,delete_med,logout,forgot_pass,otpcheck,newpassword,order_medicine
from . import views
from django.conf import settings
from django.conf.urls.static import static

app_name = 'chemist'

urlpatterns = [
    # signin,signup,indexpage
    path('signin/',chemist_signin,name="ch_signin"),
    path('signup/',chemist_signup,name="ch_signup"),
    path('signup_otpcheck/',views.chemist_otpcheck_signup,name="chemist_otpcheck_signup"),
    path('',chemist_index,name="ch_index"),
    #Chemist interactions with medicines
    path('Uploaded_Medi/',Uploaded_Medi,name='uploaded_medi'),
    path('update/<int:id>', views.update_med, name='update_med'),
    path('delete/<int:id>', views.delete_med, name='delete_med'),
    path('ProductListView/', views.ProductListView, name='ProductListView'),
    path('order-medicine/', views.order_medicine, name='order_medicine'),
    path('productlist/', ProductListView, name='productlist'),
    path('dashboard/', Dashboard, name='dashboard'),
    path('query/', query, name='query'),

    path('deleteproduct/<int:id>', DeleteProduct, name='deleteproduct'),
    path('editproduct/<int:id>', EditProduct, name='editproduct'),
    
    #Logout
    path('logout/',logout,name='logout'),
    
    # Forgot Password
    path('forgot_pass/',forgot_pass,name="forgotpass"),
    path('otpcheck/',otpcheck,name="otpcheck"),
    path('newpassword/',newpassword,name="newpassword"),
    path('View_Bills/<str:ids>', SK_View_Bills, name='sk_view_bills'),
    path('SK_create_pdf/<str:dt>',SK_Create_Pdf, name='sk_create_pdf'),

    #chemist profile
path('chemist/profile/', views.chemist_profile, name='chemist-profile'),

]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)