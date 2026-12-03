from django.db import models
from django.contrib.auth.models import User

class Reciclaje(models.Model):
    MATERIALES = [
        ('Plástico', 'Plástico'),
        ('Papel', 'Papel y Cartón'),
        ('Vidrio', 'Vidrio'),
        ('Metal', 'Metal'),
    ]
    usuario = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Usuario")
    tipo_material = models.CharField(max_length=50, choices=MATERIALES, verbose_name="Tipo de material")
    peso_kg = models.DecimalField(max_digits=6, decimal_places=2, verbose_name="Peso (kg)")
    punto_acopio = models.CharField(max_length=150, verbose_name="Punto de acopio")
    fecha_registro = models.DateField(auto_now_add=True, verbose_name="Fecha")

class Plantacion(models.Model):
    usuario = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Responsable")
    especie_arbol = models.CharField(max_length=100, verbose_name="Especie de árbol")
    cantidad = models.PositiveIntegerField(verbose_name="Cantidad")
    ubicacion = models.CharField(max_length=200, verbose_name="Ubicación")
    fecha_plantacion = models.DateField(verbose_name="Fecha de plantación")

    # ==========================================
# MODELOS PARA EL SPRINT 4: CARRITO DE COMPRAS
# ==========================================


class Product(models.Model):
  name = models.CharField(max_length=100, verbose_name='Nombre del producto')
  description = models.TextField(verbose_name='Descripción')
  price = models.DecimalField(
      max_digits=10, decimal_places=2, verbose_name='Precio'
  )
  stock = models.PositiveIntegerField(default=0, verbose_name='Stock disponible')
  available = models.BooleanField(default=True, verbose_name='Disponible')

  def __str__(self):
    return self.name


class Cart(models.Model):
  user = models.OneToOneField(
      User, on_delete=models.CASCADE, related_name='cart', verbose_name='Usuario'
  )
  created_at = models.DateTimeField(
      auto_now_add=True, verbose_name='Fecha de creación'
  )

  def __str__(self):
    return f'Carrito de {self.user.username}'


class CartItem(models.Model):
  cart = models.ForeignKey(
      Cart,
      related_name='items',
      on_delete=models.CASCADE,
      verbose_name='Carrito',
  )
  product = models.ForeignKey(
      Product, on_delete=models.CASCADE, verbose_name='Producto'
  )
  quantity = models.PositiveIntegerField(default=1, verbose_name='Cantidad')
  price = models.DecimalField(
      max_digits=10, decimal_places=2, verbose_name='Precio unitario'
  )

  class Meta:
    unique_together = (
        'cart',
        'product',
    )  # Evita duplicados innecesarios en el carrito

  def __str__(self):
    return f'{self.quantity} x {self.product.name}'

  @property
  def subtotal(self):
    return self.price * self.quantity