from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Count, Q, Sum
from django.shortcuts import get_object_or_404, redirect, render
from .forms import PlantacionForm, ReciclajeForm
from .models import Cart, CartItem, Category, Plantacion, Product, Reciclaje


def es_admin(user):
    return user.is_authenticated and (user.is_staff or user.is_superuser)


# --- DASHBOARD ADMINISTRATIVO (MATEO - SPRINT 5) ---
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

    stats_productos = Product.objects.aggregate(
        total_productos=Count('id'),
        productos_disponibles=Count('id', filter=Q(stock__gt=0, available=True)),
        productos_stock_bajo=Count('id', filter=Q(stock__gt=0, stock__lte=5)),
        productos_agotados=Count('id', filter=Q(stock=0)),
    )

    total_categorias = Category.objects.count()
    total_usuarios = User.objects.count()
    total_ventas = CartItem.objects.aggregate(total=Sum('quantity'))['total'] or 0

    alertas_stock = (
        Product.objects.select_related('category')
        .filter(stock__lte=5)
        .order_by('stock')[:5]
    )

    context = {
        'total_reciclajes': total_reciclajes,
        'kilos_totales': kilos_totales,
        'total_plantaciones': total_plantaciones,
        'arboles_totales': arboles_totales,
        'total_usuarios': total_usuarios,
        'total_productos': stats_productos['total_productos'],
        'total_categorias': total_categorias,
        'productos_disponibles': stats_productos['productos_disponibles'],
        'productos_stock_bajo': stats_productos['productos_stock_bajo'],
        'productos_agotados': stats_productos['productos_agotados'],
        'total_ventas': total_ventas,
        'alertas_stock': alertas_stock,
        'es_admin': es_admin(request.user),
    }
    return render(request, 'ecoapp/dashboard.html', context)


# ================= CRUD RECICLAJE =================
@login_required
def lista_reciclaje(request):
    registros = Reciclaje.objects.select_related('usuario').all().order_by('-fecha_registro')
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
    registros = Plantacion.objects.select_related('usuario').all().order_by('-fecha_plantacion')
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
                'Error al registrar la plantación. Verifica que los datos sean válidos.',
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


# ================= MARKETPLACE, BÚSQUEDA Y CARRITO =================
def product_list(request):
    query = request.GET.get('q', '').strip()
    selected_category = request.GET.get('category', '').strip()

    products_qs = Product.objects.select_related('category').filter(available=True).order_by('id')

    if query:
        products_qs = products_qs.filter(name__icontains=query)

    if selected_category:
        products_qs = products_qs.filter(category_id=selected_category)

    paginator = Paginator(products_qs, 6)
    page_number = request.GET.get('page')
    products = paginator.get_page(page_number)

    categories = Category.objects.all().order_by('name')

    context = {
        'products': products,
        'categories': categories,
        'query': query,
        'selected_category': selected_category,
    }
    return render(request, 'ecoapp/product_list.html', context)


@login_required
def view_cart(request):
    cart, created = Cart.objects.get_or_create(user=request.user)
    return render(request, 'ecoapp/cart.html', {'cart': cart})


@login_required
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    if not product.available or product.stock <= 0:
        messages.error(
            request, f'El producto "{product.name}" está agotado o no disponible.'
        )
        return redirect('product_list')

    cart, created = Cart.objects.get_or_create(user=request.user)
    cart_item, created = CartItem.objects.get_or_create(
        cart=cart, product=product, defaults={'price': product.price}
    )

    if not created:
        if cart_item.quantity + 1 > product.stock:
            messages.error(
                request,
                f'Stock insuficiente para "{product.name}". Solo quedan {product.stock} unidades.',
            )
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


# ================= CHECKOUT Y DESCUENTO DE STOCK (JOHANA - SPRINT 5) =================
@login_required
def checkout(request):
    cart = get_object_or_404(Cart, user=request.user)
    items = CartItem.objects.filter(cart=cart).select_related('product')

    if not items.exists():
        messages.warning(request, 'Tu carrito está vacío.')
        return redirect('product_list')

    if request.method == 'POST':
        try:
            with transaction.atomic():
                for item in items:
                    product = Product.objects.select_for_update().get(id=item.product.id)

                    if not product.available or product.stock < item.quantity:
                        messages.error(
                            request,
                            f'No hay suficiente stock de "{product.name}" (disponible: {product.stock}).',
                        )
                        return redirect('view_cart')

                    product.stock -= item.quantity
                    if product.stock == 0:
                        product.available = False
                    product.save()

                items.delete()

            messages.success(
                request, '¡Compra realizada con éxito! El inventario se ha actualizado.'
            )
            return redirect('product_list')

        except Exception:
            messages.error(
                request, 'Ocurrió un error al procesar tu compra. Intenta nuevamente.'
            )
            return redirect('view_cart')

    return redirect('view_cart')