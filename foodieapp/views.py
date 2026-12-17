from  .models import Contact, Register, Order
from django.shortcuts import render,redirect
from django.contrib.auth.hashers import make_password
from django.contrib.auth.hashers import check_password


def home(request):
    return render(request, 'ownfoodie.html')

def about(request):
    return render(request, 'About.html')

def menu(request):
    return render(request, 'menu.html')

def gallary(request):
    return render(request, 'gallary.html')

def contact(request):
    if request.method == "POST":
        name = request.POST.get('name')
        email = request.POST.get('email')
        subject = request.POST.get('subject')
        message = request.POST.get('message')

        Contact.objects.create(
            name=name,
            email=email,
            subject=subject,
            message=message
        )

        return redirect('contact')

    return render(request, 'contact.html')


def register(request):
    if request.method == "POST":
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')

        if len(password) < 8:
            return render(request,'register.html',
                {'error': 'password must contain at least 8 characters'})

        if Register.objects.filter(email=email).exists():
            return render(request, 'register.html',
                  {'error': 'Email already exists'})

        Register.objects.create(
            username=username,
            email=email,
            password=make_password(password)
        )

        return redirect('register')

    return render(request, 'register.html')   

def login(request):
    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')

        try:
            user = Register.objects.get(username=username)

            if check_password(password, user.password):
                request.session['username'] = user.username
                return redirect('ownfoodie')
            else:
                return render(request, 'login.html',
                              {'error': 'Invalid password'})

        except Register.DoesNotExist:
            return render(request, 'login.html',
                          {'error': 'Username not found'})

    return render(request, 'login.html')

def logout(request):
    request.session.flush()
    return redirect('ownfoodie')
    
def profile(request):
    if not request.session.get('username'):
        return redirect('login')

    return render(request, 'profile.html')  

def edit_profile(request):
    if not request.session.get('username'):
        return redirect('login')

    user = Register.objects.get(
        username=request.session['username']
    )

    if request.method == "POST":
        new_email = request.POST.get('email')

        if Register.objects.filter(email=new_email).exclude(id=user.id).exists():
           return render(request, 'edit_profile.html', {
             'user': user,
               'error': 'Email already exists'
    })
        user.username = request.POST.get('username')
        user.email = request.POST.get('email')
        user.save()

        request.session['username'] = user.username

        return redirect('profile')

    return render(request, 'edit_profile.html', {'user': user}) 

def change_password(request):
    if not request.session.get('username'):
        return redirect('login')

    user = Register.objects.get(
        username=request.session['username']
    )

    if request.method == "POST":
        old_password = request.POST.get('old_password')
        new_password = request.POST.get('new_password')

        if check_password(old_password, user.password):
            if len(new_password) < 8:
                return render(request, 'change_password.html',
                              {'error': 'Password must be at least 8 characters'})

            user.password = make_password(new_password)
            user.save()

            return redirect('profile')

        else:
            return render(request, 'change_password.html',
                          {'error': 'Old password is incorrect'})

    return render(request, 'change_password.html')    

'''def forgot_password(request):
    if request.method == "POST":
        email = request.POST.get('email')

        try:
            user = Register.objects.get(email=email)

            return render(request, 'forgot_password.html', {
                'user': user,
                'show_reset':True
            })

        except Register.DoesNotExist:
            return render(request, 'forgot_password.html', {
                'error': 'Email not found'
            })

    return render(request, 'forgot_password.html') '''
def forgot_password(request):

    if request.method == "POST":
        email = request.POST.get('email')
        new_password = request.POST.get('new_password')

        if request.POST.get('reset_password'):

            user = Register.objects.get(email=email)

            if len(new_password) < 8:
                return render(request, 'forgot_password.html', {
                    'user': user,
                    'show_reset': True,
                    'error': 'Password must be at least 8 characters'
                })

            user.password = make_password(new_password)
            user.save()

            return redirect('login')

        try:
            user = Register.objects.get(email=email)

            return render(request, 'forgot_password.html', {
                'user': user,
                'show_reset': True
            })

        except Register.DoesNotExist:
            return render(request, 'forgot_password.html', {
                'error': 'Email not found'
            })

    return render(request, 'forgot_password.html')
    
def order(request):

    if request.method == "POST":
        food_item = request.POST.get('food_item')
        price = int(request.POST.get('price'))
        customer_name = request.POST.get('customer_name')
        phone = request.POST.get('phone')
        address = request.POST.get('address')
        quantity = int(request.POST.get('quantity'))

        Order.objects.create(
            food_item=food_item,
            price=price,
            customer_name=customer_name,
            phone=phone,
            address=address,
            quantity=quantity
        )

        return render(request, 'order.html', {
            'message': 'Your order placed successfully!'
        })

    food_item = request.GET.get('food')
    price = request.GET.get('price')

    return render(request, 'order.html', {
        'food_item': food_item,
        'price': price
    })                           

def order_history(request):

    if not request.session.get('username'):
        return redirect('login')

    orders = Order.objects.filter(
        customer_name=request.session['username']
    )

    return render(request, 'order_history.html', {
        'orders': orders
    }) 

def cancel_order(request, order_id):

    if request.method == "POST":
        order = Order.objects.get(id=order_id)
        order.delete()

    return redirect('order_history')       