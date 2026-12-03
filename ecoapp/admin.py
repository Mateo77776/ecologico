from django.contrib import admin
from .models import Cart, CartItem, Plantacion, Product, Reciclaje

admin.site.register(Reciclaje)
admin.site.register(Plantacion)
admin.site.register(Product)
admin.site.register(Cart)
admin.site.register(CartItem)