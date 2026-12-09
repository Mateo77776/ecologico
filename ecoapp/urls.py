from django.urls import path
from . import views

urlpatterns = [
    # Rutas del Sprint 3 (Dashboard y CRUD)
    path('', views.dashboard, name='dashboard'),
    path('reciclaje/', views.lista_reciclaje, name='lista_reciclaje'),
    path('reciclaje/nuevo/', views.crear_reciclaje, name='crear_reciclaje'),
    path('reciclaje/editar/<int:pk>/', views.editar_reciclaje, name='editar_reciclaje'),
    path('reciclaje/eliminar/<int:pk>/', views.eliminar_reciclaje, name='eliminar_reciclaje'),
    
    path('plantacion/', views.lista_plantacion, name='lista_plantacion'),
    path('plantacion/nueva/', views.crear_plantacion, name='crear_plantacion'),
    path('plantacion/editar/<int:pk>/', views.editar_plantacion, name='editar_plantacion'),
    path('plantacion/eliminar/<int:pk>/', views.eliminar_plantacion, name='eliminar_plantacion'),

    # Rutas del Sprint 4 y Sprint 5 (Marketplace, Carrito y Checkout)
    path('productos/', views.product_list, name='product_list'),
    path('carrito/', views.view_cart, name='view_cart'),
    path('carrito/agregar/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('carrito/eliminar/<int:item_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('carrito/confirmar/', views.checkout, name='checkout'),
]