from django.contrib import admin
from .models import User, Product, Blog, Wishlist, Cart, Contact

# Register your models here.
admin.site.register(User)
admin.site.register(Product)
admin.site.register(Blog)
admin.site.register(Wishlist)
admin.site.register(Cart)
admin.site.register(Contact)