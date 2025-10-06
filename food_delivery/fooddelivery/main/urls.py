from django.urls import path
from . import views

urlpatterns =[
    path('', views.signup_view, name='signup'),
    path('login/', views.login_view, name='login'),
    path('products/', views.product_list, name='product_list'),
    path('cart/', views.cart_view, name='cart'),
    path('logout/', views.logout_view, name='logout'),
    path('products/<int:product_id>/', views.product_detail, name='product_detail'),

    path('cart/place_order/<int:item_id>/', views.place_order, name='place_order'),
    path('cart/remove/<int:item_id>/', views.remove_cart, name='remove_cart'),
    
    # Razorpay payment URLs - no duplicates
    path('cart/pay/<int:item_id>/', views.start_payment, name='razorpay_pay'),
    path('product/pay/<int:item_id>/', views.start_payment, name='razorpay_pay_product'),
]



