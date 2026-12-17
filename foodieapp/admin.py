from django.contrib import admin

from .models import Contact, Register, Order

admin.site.register(Contact)
admin.site.register(Register)
admin.site.register(Order)