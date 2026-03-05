from xmlrpc import client

from django.http import HttpResponse
from django.shortcuts import redirect, render
from django.views import View
from django.contrib.auth.models import User
from django.contrib.auth import authenticate,login,logout
from .models import Product, Cart
from django.db.models import Q
import random
from .models import Order
import razorpay
import django.core.mail as send_mail


# Create your views here.
def about(request):
    return HttpResponse("This is about page")

def contact(request):
    return HttpResponse('This is contact page')

def edit(request,rid):
    print("Id to be edited:",rid)
    return HttpResponse("Id to be edited:"+rid)

class SimpleView(View):
    def get(self,request):
        return HttpResponse("Hello from Class Based views !!")
    

def hello(request):
    # context={'greet':'Good morning, we are learning django templates', 'a':23}
    context={}
    context['greet']='Good morning, we are learning django templates'
    context['a']=23
    context['b']=38
    context['l']=[1,2,3,4,5]
    context['products']=[
                         {'id':1,'name':'Samsung','cat':'mobile','price':4000},
                         {'id':2,'name':'vivo','cat':'mobile','price':3000},
                         {'id':3,'name':'jeans','cat':'clothes','price':400},
                         {'id':4,'name':'woodland office','cat':'shoes','price':3400}
                        ]


    return render(request,'hello.html',context)

#---------------------------------------------------------------

def home(request):
    # userid=request.user.id
    # print("ID:",userid)
    # print("Result:",request.user.is_authenticated)
    context={}
    p=Product.objects.filter(is_active=True)
    print(p)
    context['products']=p
    return render(request,'index.html',context)


def product_details(request, pid):
    # print("Product Id : "+pid)
    p=Product.objects.filter(id=pid)
    # print(p)
    context={}
    context['products']=p
    return render(request,'product_details.html', context)

def register(request):
    if request.method=='POST':
        uname=request.POST['uname']
        upass=request.POST['upass']
        ucpass=request.POST['ucpass']
        context={}
        if uname=="" or upass=="" or ucpass=="":
            context['errmsg']="Fields cannot be Empty"
            return render(request,'register.html',context)
        elif upass != ucpass:
            context['errmsg']="Password & Confirm Pasword didn't match"
            return render(request,'register.html',context)
        else:
            try:
                u=User.objects.create(password=upass, username=uname, email=uname)
                u.set_password(upass)
                u.save()
                context['success']="User Created Successfully"
            except:
                context['errmsg']="User with same name already exist"
            return render(request,'register.html',context)
    else:
        return render(request, 'register.html')
    

def user_login(request):
    if request.method=='POST':
        uname=request.POST['uname']
        upass=request.POST['upass']
        context={}
        if uname=="" or upass=="":
            context['errmsg']="Fields cannot be Empty"
            return render(request,'login.html',context)
        else:
            u=authenticate(username=uname, password=upass)
            # print(u)
            if u is not None:
                login(request,u)
                return redirect('/')
            else:
                context['errmsg']="Invalid Username & Password !"
                return render(request,'login.html',context)

    else:
        return render(request,'login.html')
    

def user_logout(request):
    logout(request)
    return redirect('/')

def catfilter(request, cv):
    q1=Q(cat=cv)
    q2=Q(is_active=True)
    p=Product.objects.filter(q1 & q2)
    context={}
    context['products']=p
    return render(request, 'index.html', context)

def sort(request,sv):
    if sv=='0':
        col = '-price'
    else:
        col = 'price'
    p=Product.objects.filter(is_active=True).order_by(col)
    context={}
    context['products']=p
    return render(request, 'index.html', context)

def range(request):
    min=request.GET['min']
    max=request.GET['max']
    # print(min)
    # print(max)
    q1=Q(price__gte=min)
    q2=Q(price__lte=max)
    q3=Q(is_active=True)
    p=Product.objects.filter(q1 & q2 & q3)
    context={}
    context['products']=p
    return render(request, 'index.html', context)

def addtocart(request, pid):
    if request.user.is_authenticated:
        userid=request.user.id
        
        u=User.objects.filter(id=userid)
        p=Product.objects.filter(id=pid)

        #check product exist or not
        context={}
        context['products']=p
        q1=Q(uid=u[0])
        q2=Q(pid=p[0])
        c=Cart.objects.filter(q1 & q2)
        n=len(c)
        if n==1:
            context['msg']="Product Already Exist in Cart !"
        else:
            c=Cart.objects.create(uid=u[0], pid=p[0])
            c.save()
            context['success']="Product Added Successfully to Cart !"

        return render(request, 'product_details.html', context)
    else:
        return redirect('/login')
    
def viewcart(request):
    c=Cart.objects.filter(uid=request.user.id)
    n=len(c)
    s=0
    for x in c:
        s+=x.pid.price*x.qty
    context={}
    context['n']=n
    context['total']=s
    context['products']=c
    return render(request, 'cart.html', context)

def remove(request, cid):
    c=Cart.objects.filter(id=cid)
    # print(c)
    c.delete()
    return redirect('/viewcart')
    # return HttpResponse("Done")


def updateqty(request, qv, cid):
    c=Cart.objects.filter(id=cid)
    if qv == '1':
        t=c[0].qty+1
        c.update(qty=t)
    else:
        if c[0].qty>1:
            t=c[0].qty-1
            c.update(qty=t)
    return redirect('/viewcart')


def placeorder(request):
    userid=request.user.id
    c=Cart.objects.filter(uid=userid)
    print(c)
    oid=random.randrange(1000,9999)
    print(oid)
    for x in c:
        # print(x.uid,"-",x.pid,"-",x.qty)
        o=Order.objects.create(order_id=oid, uid=x.uid, pid=x.pid, qty=x.qty)
        o.save()
        x.delete()
    orders=Order.objects.filter(uid=userid)
    n=len(orders)
    s=0
    for x in orders:
        s+=x.pid.price*x.qty
    # print(s)
    context={}
    context['total']=s
    context['n']=n
    context['products']=orders
    # return HttpResponse('place order')
    return render(request, 'placeorder.html', context)

def makepayment(request):
    orders=Order.objects.filter(uid=request.user.id)
    s=0
    for x in orders:
        s+=x.pid.price*x.qty
    print(s)
    client = razorpay.Client(auth=("rzp_test_SMLUwdGX9VDw7A", "wQR3aQElcIjnPzKUlTNBZ6KW"))

    data = { "amount": s*100, "currency": "<currency>", "receipt": "order_rcptid_11" }
    payment = client.order.create(data=data) # Amount is in currency subunits.
    # print(payment)
    context={}
    context['data']=payment
    return render(request, 'pay.html', context)
    # return HttpResponse("In payment page")

def sendusermail(request):
    userid=request.user.id
    uemail=request.user.email
    print("User Email:",uemail)
    print("User ID:",userid)
    msg="Order Details are:\n"
    send_mail(
        "Ekart - Order Placed Successfully - E423",
        msg,
        "omi.rise003@gamil.com",
        [uemail],
        fail_silently=False,
    )
    return HttpResponse("Mail Sent Successfully !")