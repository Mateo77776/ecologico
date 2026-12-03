from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.db.models import Sum
from django.shortcuts import get_object_or_404, redirect, render
from .forms import PlantacionForm, ReciclajeForm
from .models import Cart, CartItem, Plantacion, Product, Reciclaje


def es_admin(user):
  return user.is_authenticated and (user.is_staff or user.is_superuser)


# --- DASHBOARD ADMINISTRATIVO ---
@login_required
def dashboard(request):
  total_reciclajes = Reciclaje.objects.count()
  kilos_totales = (
      Reciclaje.objects.aggregate(Sum('peso_kg'))['peso_kg__sum'] or 0
  )
  total_plantaciones = Plantacion.objects.count()
  arboles_totales = (
      Plantacion.objects.aggregate(Sum('cantidad'))['cantidad__sum'] or 0
  )
  total_usuarios = User.objects.count()

  context = {
      'total_reciclajes': total_reciclajes,
      'kilos_totales': kilos_totales,
      'total_plantaciones': total_plantaciones,
      'arboles_totales': arboles_totales,
      'total_usuarios': total_usuarios,
      'es_admin': es_admin(request.user),
  }
  return render(request, 'ecoapp/dashboard.html', context)


# ================= CRUD RECICLAJE =================
@login_required
def lista_reciclaje(request):
  registros = Reciclaje.objects.all().order_by('-fecha_registro')
  return render(
      request,
      'ecoapp/lista_reciclaje.html',
      {'registros': registros, 'es_admin': es_admin(request.user)},
  )


@login_required
def crear_reciclaje(request):
  if request.method == 'POST':
    form = ReciclajeForm(request.POST)
    if form.is_valid():
      obj = form.save(commit=False)
      obj.usuario = request.user
      obj.save()
      messages.success(
          request, '¡Registro de reciclaje guardado correctamente!'
      )
      return redirect('lista_reciclaje')
    else:
      messages.error(
          request,
          'Error al guardar el registro. Verifica que los datos sean válidos.',
      )
  else:
    form = ReciclajeForm()
  return render(
      request,
      'ecoapp/formulario.html',
      {
          'form': form,
          'titulo': 'Registrar Reciclaje',
          'volver': 'lista_reciclaje',
      },
  )


@user_passes_test(es_admin, login_url='lista_reciclaje')
def editar_reciclaje(request, pk):
  obj = get_object_or_404(Reciclaje, pk=pk)
  if request.method == 'POST':
    form = ReciclajeForm(request.POST, instance=obj)
    if form.is_valid():
      form.save()
      messages.success(
          request, '¡Registro de reciclaje actualizado correctamente!'
      )
      return redirect('lista_reciclaje')
    else:
      messages.error(
          request,
          'Error al actualizar el registro. Revisa los campos ingresados.',
      )
  else:
    form = ReciclajeForm(instance=obj)
  return render(
      request,
      'ecoapp/formulario.html',
      {'form': form, 'titulo': 'Editar Reciclaje', 'volver': 'lista_reciclaje'},
  )


@user_passes_test(es_admin, login_url='lista_reciclaje')
def eliminar_reciclaje(request, pk):
  obj = get_object_or_404(Reciclaje, pk=pk)
  if request.method == 'POST':
    try:
      obj.delete()
      messages.success(request, 'Registro de reciclaje eliminado correctamente.')
    except Exception:
      messages.error(
          request,
          'Ocurrió un error al intentar eliminar el registro de reciclaje.',
      )
    return redirect('lista_reciclaje')
  return render(
      request,
      'ecoapp/confirmar_eliminar.html',
      {'objeto': obj, 'volver': 'lista_reciclaje'},
  )


# ================= CRUD PLANTACIÓN =================
@login_required
def lista_plantacion(request):
  registros = Plantacion.objects.all().order_by('-fecha_plantacion')
  return render(
      request,
      'ecoapp/lista_plantacion.html',
      {'registros': registros, 'es_admin': es_admin(request.user)},
  )


@login_required
def crear_plantacion(request):
  if request.method == 'POST':
    form = PlantacionForm(request.POST)
    if form.is_valid():
      obj = form.save(commit=False)
      obj.usuario = request.user
      obj.save()
      messages.success(request, '¡Plantación registrada exitosamente!')
      return redirect('lista_plantacion')
    else:
      messages.error(
          request,
          'Error al registrar la plantación. Verifica que los datos sean'
          ' válidos.',
      )
  else:
    form = PlantacionForm()
  return render(
      request,
      'ecoapp/formulario.html',
      {
          'form': form,
          'titulo': 'Registrar Plantación',
          'volver': 'lista_plantacion',
      },
  )


@user_passes_test(es_admin, login_url='lista_plantacion')
def editar_plantacion(request, pk):
  obj = get_object_or_404(Plantacion, pk=pk)
  if request.method == 'POST':
    form = PlantacionForm(request.POST, instance=obj)
    if form.is_valid():
      form.save()
      messages.success(request, '¡Plantación actualizada correctamente!')
      return redirect('lista_plantacion')
    else:
      messages.error(
          request,
          'Error al actualizar la plantación. Revisa los campos ingresados.',
      )
  else:
    form = PlantacionForm(instance=obj)
  return render(
      request,
      'ecoapp/formulario.html',
      {'form': form, 'titulo': 'Editar Plantación', 'volver': 'lista_plantacion'},
  )


@user_passes_test(es_admin, login_url='lista_plantacion')
def eliminar_plantacion(request, pk):
  obj = get_object_or_404(Plantacion, pk=pk)
  if request.method == 'POST':
    try:
      obj.delete()
      messages.success(request, 'Plantación eliminada correctamente.')
    except Exception:
      messages.error(
          request, 'Ocurrió un error al intentar eliminar la plantación.'
      )
    return redirect('lista_plantacion')
  return render(
      request,
      'ecoapp/confirmar_eliminar.html',
      {'objeto': obj, 'volver': 'lista_plantacion'},
  )


# ================= SPRINT 4: CARRITO Y MARKETPLACE =================
def product_list(request):
  products = Product.objects.filter(available=True)
  return render(request, 'ecoapp/product_list.html', {'products': products})


@login_required
def view_cart(request):
  cart, created = Cart.objects.get_or_create(user=request.user)
  return render(request, 'ecoapp/cart.html', {'cart': cart})


@login_required
def add_to_cart(request, product_id):
  product = get_object_or_404(Product, id=product_id)

  if not product.available or product.stock <= 0:
    messages.error(
        request, 'El producto no está disponible o no hay stock suficiente.'
    )
    return redirect('product_list')

  cart, created = Cart.objects.get_or_create(user=request.user)
  cart_item, created = CartItem.objects.get_or_create(
      cart=cart, product=product, defaults={'price': product.price}
  )

  if not created:
    if cart_item.quantity + 1 > product.stock:
      messages.error(request, 'No puedes agregar más unidades que el stock.')
    else:
      cart_item.quantity += 1
      cart_item.save()
      messages.success(request, 'Cantidad actualizada en el carrito.')
  else:
    messages.success(request, 'Producto agregado al carrito con éxito.')

  return redirect('view_cart')


@login_required
def remove_from_cart(request, item_id):
  cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
  cart_item.delete()
  messages.success(request, 'Producto eliminado del carrito.')
  return redirect('view_cart')