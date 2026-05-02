from django.urls import path
from  User_Master import views


urlpatterns = [

    #User Signin,Signup,Logout,IndexpagenIndexpage1
    path('signin/',views.signin,name="signin"),
    path('Adminlogin/',views.Adminlogin,name="admin_login"),
    path('signup/',views.signup,name="signup"),
    path('signup_otpcheck/',views.signup_otpcheck,name="signup_otp_check"),
    path('logout/',views.logout,name='logout'),
    path('',views.index,name="index"),
    path('Userindex/',views.index1,name="user_index"),

    #User search function
    path('search/',views.search, name = "search"),
    
    #User Forgot Password
    path('forgot_pass/',views.forgot_pass,name="forgot_pass"),
    path('otpcheck/',views.otpcheck,name="otp_check"),
    path('newpassword/',views.newpassword,name="new_password"),
    
    #User Add to Cart
    path('cart/',views.add_to_cart, name="cart"),
    path('getcartData/',views.get_cart_data, name = "cart_data"),
    path('changedata/',views.change_quan,name="change_data"),
    
    # -------------changes------
    path('adminDashboard/', views.AdminDashboard, name='admin_dashboard'),
    path('storeview/<int:id>', views.viewstore, name='viewstore'),
    path('storeedit/<int:id>', views.editstore, name='editstore'),
    path('storedelete/<int:id>', views.deletestore, name='deletestore'),
    path('Confirm_Orders/', views.Confirm_Orders, name="confirm_order"),

    path('accept_data/<int:sk>/<int:id>/', views.accepteddata, name='accept_data'),
    path('denied_data/<int:sk>/<int:id>/', views.denieddata, name='denied_data'),    
    path('billdata/<str:dt>', views.billdata, name='billdata'),
    path('create_pdf/<str:dt>', views.Create_Pdf, name='create_pdf'),
    path('createGraph/', views.createGraph, name="create_graph"),
    path('allbill/',views.allbill,name='allbill'),

    path('profile/', views.user_profile, name='user_profile'),
    path('messages/', views.admin_messages, name='admin_messages'),
    path('delete_message/<int:id>/', views.delete_message, name='delete_message'),
    path('delete_bill/<str:bill_no>/', views.delete_bill, name='delete_bill'),

    # Stock Management
    path('add_stock/', views.add_stock, name='add_stock'),
    path('add_stock/<int:id>/', views.add_stock, name='edit_stock'),
    path('view_stock/', views.view_stock, name='view_stock'),
    path('delete_stock/<int:id>/', views.delete_stock, name='delete_stock'),
]