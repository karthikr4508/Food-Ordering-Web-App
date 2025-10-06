
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, Product, CartItem

# Register your models here.

class CustomUserAdmin(UserAdmin):
    model = CustomUser
    # Add extra fields to admin user form
    fieldsets = UserAdmin.fieldsets + (
        (None, {'fields': ('name', 'location')}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        (None, {'fields': ('name', 'location')}),
    )
    list_display = ['username', 'email', 'name', 'location', 'is_staff']

admin.site.register(CustomUser, CustomUserAdmin)
admin.site.register(Product)
admin.site.register(CartItem)
