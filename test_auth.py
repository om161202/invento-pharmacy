import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "Uphar.settings")
django.setup()

from django.test import Client
from User_Master.models import UserRegister

# Clean database
UserRegister.objects.all().delete()

# Test User Signup
client = Client()

# Step 1: Submit signup form
signup_data = {
    'uid': 'test@example.com',
    'userpwd': 'password123',
    'userfname': 'Test',
    'userlname': 'User',
    'useraddress': '123 Test St',
    'usercity': 'TestCity',
    'userarea': 'TestArea',
    'userpincode': '123456',
    'usercontactno': '1234567890',
    'forgot_pass': 'hint'
}
response = client.post('/signup/', signup_data)
print("Signup Response Status:", response.status_code)
print("Signup Response Location:", response.get('Location'))

# Step 2: Get OTP from session
session = client.session
otp = session.get('signup_otp')
print("Session OTP:", otp)

# Step 3: Submit OTP
response_otp = client.post('/signup_otpcheck/', {'otp': otp})
print("OTP Response Status:", response_otp.status_code)
print("OTP Response Location:", response_otp.get('Location'))

# Check Database
users = UserRegister.objects.all()
print("Users in DB:", list(users.values('uid', 'userpwd')))

# Step 4: Signin
response_signin = client.post('/signin/', {'uid': 'test@example.com', 'userpwd': 'password123'})
print("Signin Response Status:", response_signin.status_code)
print("Signin Response Location:", response_signin.get('Location'))
if response_signin.status_code == 200:
    print("Signin resulted in 200 OK. Content starts with:")
    print(response_signin.content.decode('utf-8')[:200])
