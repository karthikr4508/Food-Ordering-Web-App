from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login as auth_login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.hashers import make_password
from django.contrib.auth import get_user_model
from django.contrib import messages
from django.http import HttpResponseForbidden
from .models import Product, CartItem
import razorpay
from django.conf import settings
from .models import CartItem,Product

User = get_user_model()

def signup_view(request):
    error = ""
    if request.method == "POST":
        username = request.POST.get("username")
        name = request.POST.get("name")
        email = request.POST.get("email")
        location = request.POST.get("location")
        password = request.POST.get("password")

        if User.objects.filter(username=username).exists():
            error = "Username already exists."
        else:
            user = User(username=username, name=name, email=email, location=location)
            user.password = make_password(password)
            user.save()

            user = authenticate(request, username=username, password=password)
            if user is not None:
                auth_login(request, user)
                return redirect("product_list")
            else:
                error = "Authentication failed after signup. Please login."

    return render(request, "signup.html", {"error": error})

def login_view(request):
    error = ""
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)
        if user is not None:
            auth_login(request, user)
            return redirect("product_list")
        else:
            error = "Invalid username or password."
    return render(request, "login.html", {"error": error})

@login_required
def product_list(request):
    query = request.GET.get('q', '')
    products = Product.objects.filter(name__icontains=query) if query else Product.objects.all()
    return render(request, 'product_list.html', {'products': products, 'query': query})

@login_required
def product_detail(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    message = ""
    if request.method == 'POST':
        if 'add_to_cart' in request.POST:
            cart_item, created = CartItem.objects.get_or_create(user=request.user, product=product)
            if not created:
                cart_item.quantity += 1
                cart_item.save()
            return redirect('product_list')
        elif 'place_order' in request.POST:
            message = "Dummy payment successful! Order placed."
    return render(request, 'product_detail.html', {'product': product, 'message': message})

@login_required
def cart_view(request):
    cart_items = CartItem.objects.filter(user=request.user)
    return render(request, 'cart.html', {'cart_items': cart_items})

@login_required
def remove_cart(request, item_id):
    if request.method == 'POST':
        try:
            item = CartItem.objects.get(id=item_id, user=request.user)
            item.delete()
            messages.success(request, f"Removed '{item.product.name}' from cart.")
            return redirect('cart')
        except CartItem.DoesNotExist:
            return HttpResponseForbidden("You do not have permission to delete this item.")
    return HttpResponseForbidden("Invalid request.")

@login_required
def place_order(request, item_id):
    if request.method == 'POST':
        try:
            item = CartItem.objects.get(id=item_id, user=request.user)
            # Do NOT remove item to keep in cart
            messages.success(request, f"Order for '{item.product.name}' placed successfully!")
            return redirect('cart')
        except CartItem.DoesNotExist:
            return HttpResponseForbidden("You do not have permission to order this item.")
    return HttpResponseForbidden("Invalid request.")

@login_required
def logout_view(request):
    logout(request)
    return redirect('login')


@login_required
def start_payment(request, item_id=None):
    client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))

    # Try to fetch CartItem with given item_id and user
    cart_item = CartItem.objects.filter(id=item_id, user=request.user).first()
    
    if cart_item:
        product = cart_item.product
        amount_rupees = product.price * cart_item.quantity
    else:
        # If no cart item, try fetching Product by item_id
        product = Product.objects.filter(id=item_id).first()
        if not product:
            return redirect('product_list')  # No valid product or cart item found, redirect fallback
        amount_rupees = product.price
        cart_item = None  # No cart item here for product purchase

    amount_paise = int(amount_rupees * 100)

    payment_order = client.order.create({
        'amount': amount_paise,
        'currency': 'INR',
        'payment_capture': '1'
    })

    context = {
        'order': payment_order,
        'razorpay_key_id': settings.RAZORPAY_KEY_ID,
        'cart_item': cart_item,
        'product': product,
        'amount_rupees': amount_rupees,
    }

    return render(request, 'razorpay_checkout.html', context)


