from django.shortcuts import redirect, render
from .models import Blog, Product, User, Wishlist, Cart, Contact
from django.core.mail import send_mail
from django.conf import settings
import random
import requests
from django.http import JsonResponse,HttpResponse
from django.views.decorators.csrf import csrf_exempt
import json
import stripe

YOUR_DOMAIN = 'http://localhost:8000'
stripe.api_key = settings.STRIPE_PRIVATE_KEY
# Create your views here.
def index(request):
    products = list(Product.objects.all())
    random_products = random.sample(products, min(len(products), 4))
    try:
        user=User.objects.get(email=request.session['email'])
        products=Product.objects.all()
        if user.usertype=="buyer":
            return render(request,'index.html',{'products': random_products})
        else:
            return render(request,'seller-index.html')
    except:
        return render(request,'index.html')  

def about(request):
    return render(request, 'about.html')

def contact(request):
    if 'email' not in request.session:
        return redirect('login')

    user=User.objects.get(email=request.session['email'])
    msg=None

    if request.method == "POST":
        Contact.objects.create(
            name=f"{user.fname} {user.lname}",
            email=user.email,
            mobile=user.mobile,
            subject=request.POST.get("subject"),
            message=request.POST.get("message"),
        )
        msg = "Thank you! Your message has been sent successfully."

    return render(request, "contact.html", {"user": user, "msg": msg})

def shop(request):
    products=Product.objects.all()
    return render(request, 'shop.html',{'products':products})

def men(request):
    products=Product.objects.filter(product_category="Men")
    return render(request,'shop.html',{'products':products})

def women(request):
    products=Product.objects.filter(product_category="Women")
    return render(request,'shop.html',{'products':products})
    
def kids(request):
    products=Product.objects.filter(product_category="Kids")
    return render(request,'shop.html',{'products':products})

def accessories(request):
    products=Product.objects.filter(product_category="Accessories")
    return render(request,'shop.html',{'products':products})

def clothing(request):
    products=Product.objects.filter(product_category="Clothing")
    return render(request,'shop.html',{'products':products})

def cart(request):
    return render(request, 'cart.html')  

def checkout(request):
    return render(request, 'checkout.html')

def product_single(request, pk):
    wishlist_flag=False
    cart_flag=False
    user=User.objects.get(email=request.session['email'])
    product=Product.objects.get(pk=pk)
    try:
        Wishlist.objects.get(user=user,product=product)
        wishlist_flag=True
    except:
        pass
    try:
        Cart.objects.get(user=user,product=product,payment_status=False)
        cart_flag=True
    except:
        pass
    return render(request,'product-single.html',{'product':product,'wishlist_flag':wishlist_flag,'cart_flag':cart_flag})

def blog(request):
    blogs=Blog.objects.all()
    return render(request, 'blog.html',{'blogs':blogs}) 

def profile(request):
        user=User.objects.get(email=request.session['email'])
        if request.method=="POST":
            user.fname=request.POST['fname']
            user.lname=request.POST['lname']
            user.mobile=request.POST['mobile']
            user.address=request.POST['address']
            try:
                user.profile_picture=request.FILES['profile_picture']
            except:
                pass
            user.save()
            request.session['profile_picture']=user.profile_picture.url
            msg="Profile Updated Successfully"
            if user.usertype=="buyer":
                return render (request,'profile.html',{'user':user,'msg':msg})
            else:
                return render (request,'seller-profile.html',{'user':user,'msg':msg})
        else:
            if user.usertype=="buyer":
                return render (request,'profile.html',{'user':user})
            else:
                return render (request,'seller-profile.html',{'user':user})

def signup(request):    
    if request.method=="POST":
        try:
            user=User.objects.get(email=request.POST['email'])
            msg="Email Already Registered"
            return render(request,'login.html',{'msg':msg})
        except:
            if request.POST['password']==request.POST['cpassword']:
                User.objects.create(
                    fname=request.POST['fname'],
                    lname=request.POST['lname'],
                    email=request.POST['email'],
                    mobile=request.POST['mobile'],
                    address=request.POST['address'],
                    password=request.POST['password'],
                    profile_picture=request.FILES['profile_picture'],
                    usertype=request.POST['usertype']
                )
                msg="User Signup Successfully..!!"
                return render(request,'login.html',{'msg':msg})
            else:
                msg="Password And Confirm Password Does not Match...!!!"
                return render(request,'signup.html',{'msg':msg})
    else:
        return render(request,'signup.html')

def login(request):    
    if request.method=="POST":
        try:
            user=User.objects.get(email=request.POST['email'])
            if user.password==request.POST['password']:
                request.session['email']=user.email
                request.session['fname']=user.fname
                request.session['profile_picture']=user.profile_picture.url
                wishlists=Wishlist.objects.filter(user=user)
                request.session['wishlist_count']=len(wishlists)
                carts=Cart.objects.filter(user=user,payment_status=False)
                request.session['cart_count']=len(carts)
                
                if user.usertype=="buyer":
                    return render(request,'index.html')
                else:
                    return render(request,'seller-index.html')
            else:
                msg="Incorrect Password..!!"
                return render(request,'login.html',{'msg':msg})
        except:
            msg="Email Not Registered..!!"
            return render(request,'login.html',{'msg':msg})
    else:
        return render(request,'login.html')
    
def logout(request):
    try:
        del request.session['email']
        del request.session['fname']
        del request.session['profile_picture']
        msg="Logged Out Successfully"
        return render(request,'login.html',{'msg':msg})
    except:
        msg="Logged Out Successfully"
        return render(request,'login.html',{'msg':msg})
    
def change_password(request):
    user=User.objects.get(email=request.session['email'])
    if request.method=="POST":
        if user.password==request.POST['old_password']:
            if request.POST['new_password']==request.POST['cnew_password']:
                if user.password!=request.POST['new_password']:
                    user.password=request.POST['new_password']
                    user.save()
                    del request.session['email']
                    del request.session['fname']
                    del request.session['profile_picture']
                    msg="Password Changed Successfully"
                    return render(request,'login.html',{'msg':msg})
                else:
                    msg="Your New Password Can't be From Your Old Passwprd"
                    if user.usertype=="buyer":
                        return render(request,'change-password.html',{'msg':msg})
                    else:
                        return render(request,'seller-change-password.html',{'msg':msg})
            else:
                msg="New Password & Confirm New Password Does Not Matched"
                if user.usertype=="buyer":
                    return render(request,'change-password.html',{'msg':msg})
                else:
                    return render(request,'seller-change-password.html',{'msg':msg})
        else:
            msg="Old Password Does Not Matched"
            if user.usertype=="buyer":
                return render(request,'change-password.html',{'msg':msg})
            else:
                return render(request,'seller-change-password.html',{'msg':msg})
    else:
        if user.usertype=="buyer":
            return render(request,'change-password.html')
        else:
            return render(request,'seller-change-password.html')
        
def forgot_password(request):
    if request.method=="POST":
        try:
            user=User.objects.get(email=request.POST['email'])
            otp=random.randint(100000,999999)
            context = {}
            address = request.POST['email']
            subject = "OTP For Forgot Password"
            message = "Your OTP For Forgot Password Is "+str(otp)

            if address and subject and message:
                try:
                    send_mail(subject, message, settings.EMAIL_HOST_USER, [address])
                    context['result'] = 'Email sent successfully'
                    request.session['email1']=request.POST['email']
                    request.session['otp']=otp
                except Exception as e:
                    context['result'] = f'Error sending email: {e}'
            else:
                context['result'] = 'All fields are required'
            
            return render(request, "otp.html", context)
        except:
            msg="Email Not Registered..!!!"
            return render(request,'forgot-password.html',{'msg':msg})
    else:
        return render(request,'forgot-password.html')    

def verify_otp(request):    
    if int(request.session['otp'])==int(request.POST['otp']):
        del request.session['otp']
        return render(request,'new-password.html')
    else:
        msg="Invalid OTP"
        return render(request, "otp.html",{'msg':msg})
    
def new_password(request):  
    if request.POST['new_password']==request.POST['cnew_password']:
        user=User.objects.get(email=request.session['email1'])
        user.password=request.POST['new_password']
        user.save()
        msg="Password Update Successfully..!!!"
        del request.session['email1']
        return render(request,'login.html',{'msg':msg})
    else:
        msg="New Password & Confirm New Password Does Not Matched"
        return render(request,'new-password.html',{'msg':msg})
    
def seller_change_password(request):
    user=User.objects.get(email=request.session['email'])
    if request.method=="POST":
        if user.password==request.POST['old_password']:
            if request.POST['new_password']==request.POST['cnew_password']:
                if user.password!=request.POST['new_password']:
                    user.password=request.POST['new_password']
                    user.save()
                    del request.session['email']
                    del request.session['fname']
                    del request.session['profile_picture']
                    msg="Password Changed Successfully"
                    return render(request,'login.html',{'msg':msg})
                else:
                    msg="Your New Password Can't be From Your Old Passwprd"
                    return render(request,'seller-change-password.html',{'msg':msg})
            else:
                msg="New Password & Confirm New Password Does Not Matched"
                return render(request,'seller-change-password.html',{'msg':msg})
        else:
            msg="Old Password Does Not Matched"
            return render(request,'seller-change-password.html',{'msg':msg})
    else:
        return render(request,'seller-change-password.html')
    
def seller_about(request):
    return render(request, 'seller-about.html')

def seller_contact(request):
    if 'email' not in request.session:
        return redirect('login')

    user=User.objects.get(email=request.session['email'])
    msg=None

    if request.method == "POST":
        Contact.objects.create(
            name=f"{user.fname} {user.lname}",
            email=user.email,
            mobile=user.mobile,
            subject=request.POST.get("subject"),
            message=request.POST.get("message"),
        )
        msg = "Thank you! Your message has been sent successfully."

    return render(request, "seller-contact.html", {"user": user, "msg": msg})

def seller_profile(request):
    return render(request, 'seller-profile.html')

def add_product(request):
    seller=User.objects.get(email=request.session['email'])
    if request.method=="POST":
        Product.objects.create(
            seller=seller,
            product_category=request.POST['product_category'],
            product_name=request.POST['product_name'],
            product_price=request.POST['product_price'],
            product_desc=request.POST['product_desc'],
            product_image=request.FILES['product_image'],
        )
        msg="Product Added Successfully..!!"
        return render(request,'add-product.html',{'msg':msg})
    else:
        return render(request,'add-product.html')

def view_product(request):
    seller=User.objects.get(email=request.session['email'])
    products=Product.objects.filter(seller=seller)
    return render(request,'view-product.html',{'products':products})

def add_blog(request):
    seller=User.objects.get(email=request.session['email'])
    if request.method=="POST":
        Blog.objects.create(
            seller=seller,
            blog_title=request.POST['blog_title'],
            blog_content=request.POST['blog_content'],
            blog_image=request.FILES['blog_image'],
            created_at=request.POST['created_at'],
        )
        msg="Blog Added Successfully..!!"
        return render(request,'add-blog.html',{'msg':msg})
    else:
        return render(request,'add-blog.html')

def view_blog(request):
    seller=User.objects.get(email=request.session['email'])
    blogs=Blog.objects.filter(seller=seller)
    return render(request,'view-blog.html',{'blogs':blogs})

def seller_product_details(request,pk):
    product=Product.objects.get(pk=pk)
    return render(request,'seller-product-details.html',{'product':product})

def seller_blog_details(request, pk):
    blog=Blog.objects.get(pk=pk)
    return render(request,'seller-blog-details.html',{'blog':blog})

def seller_product_edit(request,pk):
    product=Product.objects.get(pk=pk)
    if request.method=="POST":
        product.product_category=request.POST['product_category']
        product.product_name=request.POST['product_name']
        product.product_price=request.POST['product_price']
        product.product_desc=request.POST['product_desc']
        try:
            product.product_image=request.FILES['product_image']
        except:
            pass
        product.save()
        return redirect('view-product') 
    else:
        return render(request,'seller-product-edit.html',{'product':product}) 
    
def seller_product_delete(request,pk):
    product=Product.objects.get(pk=pk)
    product.delete()
    return redirect('view-product') 

def seller_blog_edit(request,pk):
    blog=Blog.objects.get(pk=pk)
    if request.method=="POST":
        blog.blog_title=request.POST['blog_title']
        blog.blog_content=request.POST['blog_content']
        try:
            blog.blog_image=request.FILES['blog_image']
        except:
            pass
        blog.save()
        return redirect('view-blog') 
    else:
        return render(request,'seller-blog-edit.html',{'blog':blog})
    
def seller_blog_delete(request,pk):
    blog=Blog.objects.get(pk=pk)
    blog.delete()
    return redirect('view-blog')

def add_to_wishlist(request, pk):
    product=Product.objects.get(pk=pk)
    user=User.objects.get(email=request.session['email'])
    Wishlist.objects.create(user=user,product=product)
    return redirect('wishlist')

def wishlist(request):
    user=User.objects.get(email=request.session['email'])
    wishlists=Wishlist.objects.filter(user=user)
    request.session['wishlist_count']=len(wishlists)
    return render(request,'wishlist.html',{'wishlists':wishlists})

def remove_from_wishlist(request,pk):
    product=Product.objects.get(pk=pk)
    user=User.objects.get(email=request.session['email'])
    wishlist=Wishlist.objects.get(user=user,product=product)
    wishlist.delete()
    return redirect('wishlist')

def add_to_cart(request,pk):
    product=Product.objects.get(pk=pk)
    user=User.objects.get(email=request.session['email'])
    Cart.objects.create(
        user=user,
        product=product,
        product_price=product.product_price,
        product_qty=1,
        total_price=product.product_price,
        payment_status=False
    )
    return redirect('cart')

def cart(request):
    net_price=0
    user=User.objects.get(email=request.session['email'])
    carts=Cart.objects.filter(user=user,payment_status=False)
    for i in carts:
        net_price=net_price+i.total_price
    request.session['cart_count']=len(carts)
    return render(request,'cart.html',{'carts':carts,'net_price':net_price})

def remove_from_cart(request,pk):
    product=Product.objects.get(pk=pk)
    user=User.objects.get(email=request.session['email'])
    cart=Cart.objects.get(user=user,product=product,payment_status=False)
    cart.delete()
    return redirect('cart')

def change_qty(request):
    cart=Cart.objects.get(pk=int(request.POST['cid']))
    product_qty=int(request.POST['product_qty'])
    cart.total_price=cart.product_price*product_qty
    cart.product_qty=product_qty
    cart.save()
    return redirect('cart')


@csrf_exempt
def create_checkout_session(request):
	amount = int(json.load(request)['post_data'])
	final_amount=amount*100
	user=User.objects.get(email=request.session['email'])
	user_name=f"{user.fname} {user.lname}"
	user_address=f"{user.address}"
	user_mobile=f"{user.mobile}"
	session = stripe.checkout.Session.create(
		payment_method_types=['card'],
		line_items=[{
			'price_data': {
				'currency': 'inr',
				'unit_amount': final_amount,
				'product_data': {
					'name': 'Checkout Session Data',
					'description':f'''Customer:{user_name},\n\n
					Address:{user_address},\n
					Mobile:{user_mobile}''',
				},
			},
			'quantity': 1,
			}],
		mode='payment',
		success_url=YOUR_DOMAIN + '/success.html',
		cancel_url=YOUR_DOMAIN + '/cancel.html',
		customer_email=user.email,
		shipping_address_collection={
			'allowed_countries':['IN'],
		}
		)
	return JsonResponse({'id': session.id})

def success(request):
	user=User.objects.get(email=request.session['email'])
	carts=Cart.objects.filter(user=user,payment_status=False)
	for i in carts:
		i.payment_status=True
		i.save()
	carts=Cart.objects.filter(user=user,payment_status=False)
	request.session['cart_count']=len(carts)
	return render(request,'success.html')

def cancel(request):
	return render(request,'cancel.html')

def myorder(request):
    user=User.objects.get(email=request.session['email'])
    carts=Cart.objects.filter(user=user,payment_status=True)
    return render(request,'myorder.html',{'carts':carts})

def privacy_policy(request):
    return render(request, 'privacy-policy.html')

def terms_conditions(request):
    return render(request, 'terms-conditions.html')

def faq(request):
    return render(request, 'faq.html')