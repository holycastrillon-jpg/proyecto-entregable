import uuid
import re
from functools import wraps
from django.db import connection
from django.db.models import Sum, Count
from django.db.models.functions import TruncDate
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.views.decorators.cache import never_cache
from .models import Cliente, Producto, Servicio, Venta, DetalleVenta, PerfilUsuario


# ==========================================
# UTILIDADES DE ROLES Y PERMISOS
# ==========================================
def obtener_rol_usuario(user):
    """Devuelve el rol normalizado del usuario: 'ADMIN', 'OPERARIO' o 'CLIENTE'"""
    if not user.is_authenticated:
        return None
    if user.is_superuser:
        return 'ADMIN'
    try:
        if hasattr(user, 'perfil') and user.perfil:
            return user.perfil.rol
        if user.is_staff:
            return 'ADMIN'
        perfil, _ = PerfilUsuario.objects.get_or_create(
            usuario=user,
            defaults={'rol': 'CLIENTE', 'documento': f"CC-{user.id}"}
        )
        return perfil.rol
    except Exception:
        return 'ADMIN' if (user.is_staff or user.is_superuser) else 'CLIENTE'


def requiere_roles(roles_permitidos):
    """
    Decorador para restringir el acceso a vistas según el rol del usuario.
    Roles disponibles:
    - 'ADMIN': Acceso total.
    - 'OPERARIO': Acceso a ventas, registro y productos.
    - 'CLIENTE': Solo login, ver productos y realizar compras/ventas.
    """
    def decorador(view_func):
        @wraps(view_func)
        @never_cache
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect('/login/')
            rol = obtener_rol_usuario(request.user)
            if rol in roles_permitidos or request.user.is_superuser:
                return view_func(request, *args, **kwargs)
            request.session['alerta_sesion'] = {
                'tipo': 'warning',
                'texto': f'Tu rol ({rol}) no tiene autorización para acceder a esa sección.'
            }
            if rol in ['CLIENTE', 'OPERARIO']:
                return redirect('/admin-panel/productos/')
            return redirect('/admin-panel/clientes/')
        return wrapper
    return decorador


# ==========================================
# 1. SITIO WEB PÚBLICO (JEI JEI AUTOS)
# ==========================================
def publico_home(request):
    productos = Producto.objects.filter(
        estado=True, destacado_publico=True)[:3]
    servicios = Servicio.objects.filter(visible_publico=True)[:3]
    return render(request, 'Publico/index.html', {'productos': productos, 'servicios': servicios})


def publico_servicios(request):
    servicios = Servicio.objects.filter(visible_publico=True)
    return render(request, 'Publico/servicios.html', {'servicios': servicios})


def publico_productos(request):
    productos = Producto.objects.filter(estado=True, destacado_publico=True)
    return render(request, 'Publico/productos.html', {'productos': productos})


def publico_contacto(request):
    mensaje = None
    if request.method == 'POST':
        mensaje = "Gracias por contactarnos en JEI JEI AUTOS. Pronto nos comunicaremos contigo."
    return render(request, 'Publico/contacto.html', {'mensaje': mensaje})


# ==========================================
# 2. AUTENTICACIÓN, REGISTRO Y ROLES
# ==========================================
@never_cache
def login_view(request):
    if request.user.is_authenticated:
        rol = obtener_rol_usuario(request.user)
        if rol == 'ADMIN':
            return redirect('/admin-panel/dashboard/')
        return redirect('/admin-panel/productos/')

    if request.method == "POST":
        usu = request.POST.get('usu', '').strip()
        clave = request.POST.get('pass', '').strip()
        if usu and clave:
            user = authenticate(username=usu, password=clave)
            if user is not None:
                login(request, user)
                rol = obtener_rol_usuario(user)
                if rol == 'ADMIN':
                    return redirect('/admin-panel/dashboard/')
                else:
                    return redirect('/admin-panel/productos/')
            return render(request, 'Usuarios/login.html', {'error': 'Credenciales incorrectas. Verifique su usuario y contraseña.'})
        return render(request, 'Usuarios/login.html', {'error': 'Por favor complete todos los campos requeridos.'})
    return render(request, 'Usuarios/login.html')


@never_cache
def registro_publico(request):
    if request.method == "POST":
        username = request.POST.get('username', '').strip()
        nombre = request.POST.get('nombre', '').strip()
        apellido = request.POST.get('apellido', '').strip()
        email = request.POST.get('email', '').strip()
        telefono = request.POST.get('telefono', '').strip()
        direccion = request.POST.get('direccion', '').strip()
        password = request.POST.get('password', '')
        password_confirm = request.POST.get('password_confirm', '')
        terminos = request.POST.get('terminos')
        foto = request.FILES.get('foto')
        rol = 'CLIENTE'

        if not (username and nombre and email and telefono and direccion and password and password_confirm):
            return render(request, 'Usuarios/login.html', {'error': 'Todos los campos son obligatorios, incluyendo teléfono, dirección y confirmación de contraseña.', 'open_register': True})

        if password != password_confirm:
            return render(request, 'Usuarios/login.html', {'error': 'Las dos contraseñas no coinciden.', 'open_register': True})

        if not terminos:
            return render(request, 'Usuarios/login.html', {'error': 'Debe aceptar los Términos y Condiciones para registrarse.', 'open_register': True})

        if len(username) < 3 or len(username) > 20:
            return render(request, 'Usuarios/login.html', {'error': 'El usuario debe tener entre 3 y 20 caracteres.', 'open_register': True})

        if len(password) < 10:
            return render(request, 'Usuarios/login.html', {'error': 'La contraseña debe tener como mínimo 10 caracteres.', 'open_register': True})

        if not any(c.isupper() for c in password):
            return render(request, 'Usuarios/login.html', {'error': 'La contraseña debe incluir al menos una letra mayúscula.', 'open_register': True})

        if User.objects.filter(username=username).exists():
            return render(request, 'Usuarios/login.html', {'error': f'El nombre de usuario "{username}" ya está registrado.', 'open_register': True})

        if User.objects.filter(email=email).exists():
            return render(request, 'Usuarios/login.html', {'error': f'Ya existe una cuenta con el correo "{email}".', 'open_register': True})

        try:
            nuevo = User.objects.create_user(
                username=username, email=email, password=password)
            nuevo.first_name = nombre
            nuevo.last_name = apellido
            nuevo.save()

            # Guardar o asociar perfil con rol, teléfono y foto opcional
            doc_id = f"DOC-{nuevo.id}"
            defaults_perfil = {'rol': rol, 'documento': doc_id, 'telefono': telefono}
            if foto:
                defaults_perfil['foto'] = foto

            PerfilUsuario.objects.update_or_create(
                usuario=nuevo,
                defaults=defaults_perfil
            )

            # Registrar también en tabla de clientes para poder comprar
            Cliente.objects.get_or_create(
                correo=email,
                defaults={
                    'documento': f"CC-{nuevo.id}",
                    'nombres': nombre,
                    'apellidos': apellido or 'Cliente',
                    'telefono': telefono or '3000000000',
                    'direccion': direccion or 'Plataforma Web JEI JEI AUTOS'
                }
            )

            login(request, nuevo)
            return redirect('/admin-panel/productos/')
        except Exception as e:
            return render(request, 'Usuarios/login.html', {'error': f'Error al registrar cuenta: {str(e)}', 'open_register': True})

    return redirect('/login/')


@login_required(login_url='/login/')
@never_cache
def mi_cuenta(request):
    """Permite a cualquier usuario (Cliente, Operario, Admin) ver y editar su perfil y foto."""
    perfil, _ = PerfilUsuario.objects.get_or_create(
        usuario=request.user,
        defaults={'rol': obtener_rol_usuario(request.user) or 'CLIENTE', 'documento': f"CC-{request.user.id}"}
    )
    alerta = None

    if request.method == "POST":
        nombre = request.POST.get('nombre', '').strip()
        apellido = request.POST.get('apellido', '').strip()
        email = request.POST.get('email', '').strip()
        telefono = request.POST.get('telefono', '').strip()
        foto = request.FILES.get('foto')

        if nombre and email:
            request.user.first_name = nombre
            request.user.last_name = apellido
            request.user.email = email
            request.user.save()

            perfil.telefono = telefono
            if foto:
                perfil.foto = foto
            perfil.save()

            alerta = {'tipo': 'success', 'texto': 'Tu perfil y foto de cuenta se actualizaron correctamente.'}
        else:
            alerta = {'tipo': 'error', 'texto': 'El nombre y el correo son obligatorios.'}

    return render(request, 'Usuarios/mi_cuenta.html', {
        'perfil': perfil,
        'alerta': alerta,
        'active_nav': 'mi_cuenta',
    })


@never_cache
def logout_view(request):
    logout(request)
    request.session.flush()
    response = redirect('/login/')
    response['Cache-Control'] = 'no-cache, no-store, must-revalidate, max-age=0'
    response['Pragma'] = 'no-cache'
    response['Expires'] = '0'
    return response


# ==========================================
# 2.5 DASHBOARD (SOLO ADMINISTRADOR)
# ==========================================
@login_required(login_url='/login/')
@requiere_roles(['ADMIN'])
def dashboard(request):
    """Panel de estadísticas y gráficas de ventas e ingresos de clientes (solo ADMIN)."""
    import json

    ventas_qs = Venta.objects.select_related('cliente', 'vendedor', 'vendedor__perfil').prefetch_related('detalles__producto')
    total_ingresos = float(ventas_qs.aggregate(total=Sum('total'))['total'] or 0)
    total_ventas = ventas_qs.count()

    # Ventas por canal: ONLINE vs PRESENCIAL
    ventas_online_qs = ventas_qs.filter(canal_venta='ONLINE')
    ventas_presencial_qs = ventas_qs.filter(canal_venta='PRESENCIAL')
    ingresos_online = float(ventas_online_qs.aggregate(total=Sum('total'))['total'] or 0)
    ingresos_presencial = float(ventas_presencial_qs.aggregate(total=Sum('total'))['total'] or 0)
    cant_online = ventas_online_qs.count()
    cant_presencial = ventas_presencial_qs.count()

    # Clientes y productos
    total_clientes = Cliente.objects.filter(estado=True).count()
    total_productos = Producto.objects.filter(estado=True).count()
    stock_total = int(Producto.objects.filter(estado=True).aggregate(s=Sum('stock'))['s'] or 0)
    total_usuarios = User.objects.count()

    # Gráfica 1: Ventas e ingresos diarios (últimos 7 días con ventas)
    ventas_por_dia = (
        ventas_qs.annotate(dia=TruncDate('fecha_venta'))
        .values('dia')
        .annotate(monto=Sum('total'), cantidad=Count('id'))
        .order_by('dia')
    )
    dias_labels = [v['dia'].strftime('%d/%m') for v in ventas_por_dia if v['dia']][-7:]
    dias_montos = [float(v['monto'] or 0) for v in ventas_por_dia if v['dia']][-7:]
    dias_cantidades = [int(v['cantidad'] or 0) for v in ventas_por_dia if v['dia']][-7:]

    # Gráfica 2: Top clientes por monto de compras (ingresos por cliente)
    top_clientes = (
        ventas_qs.values('cliente__nombres', 'cliente__apellidos')
        .annotate(total_comprado=Sum('total'), num_compras=Count('id'))
        .order_by('-total_comprado')[:6]
    )
    clientes_labels = [f"{c['cliente__nombres']} {c['cliente__apellidos']}".strip() for c in top_clientes]
    clientes_montos = [float(c['total_comprado'] or 0) for c in top_clientes]

    # Gráfica 3: Ingresos de nuevos clientes por fecha
    clientes_por_dia = (
        Cliente.objects.filter(estado=True)
        .annotate(dia=TruncDate('fecha_registro'))
        .values('dia')
        .annotate(cantidad=Count('id'))
        .order_by('dia')
    )
    reg_clientes_labels = [c['dia'].strftime('%d/%m') for c in clientes_por_dia if c['dia']][-7:]
    reg_clientes_cant = [int(c['cantidad'] or 0) for c in clientes_por_dia if c['dia']][-7:]

    # Métodos de pago
    pagos_qs = ventas_qs.values('metodo_pago').annotate(total=Sum('total'), cant=Count('id'))
    pagos_labels = [p['metodo_pago'] for p in pagos_qs]
    pagos_montos = [float(p['total'] or 0) for p in pagos_qs]

    ultimas_ventas = ventas_qs.order_by('-fecha_venta')[:6]
    productos_bajo_stock = Producto.objects.filter(estado=True, stock__lte=2).order_by('stock')[:5]

    return render(request, 'Dashboard/dashboard.html', {
        'total_ingresos': total_ingresos,
        'total_ventas': total_ventas,
        'ingresos_online': ingresos_online,
        'ingresos_presencial': ingresos_presencial,
        'cant_online': cant_online,
        'cant_presencial': cant_presencial,
        'total_clientes': total_clientes,
        'total_productos': total_productos,
        'stock_total': stock_total,
        'total_usuarios': total_usuarios,
        'ultimas_ventas': ultimas_ventas,
        'productos_bajo_stock': productos_bajo_stock,
        'dias_labels_json': json.dumps(dias_labels),
        'dias_montos_json': json.dumps(dias_montos),
        'dias_cantidades_json': json.dumps(dias_cantidades),
        'clientes_labels_json': json.dumps(clientes_labels),
        'clientes_montos_json': json.dumps(clientes_montos),
        'reg_clientes_labels_json': json.dumps(reg_clientes_labels),
        'reg_clientes_cant_json': json.dumps(reg_clientes_cant),
        'pagos_labels_json': json.dumps(pagos_labels),
        'pagos_montos_json': json.dumps(pagos_montos),
    })


# ==========================================
# 3. MÓDULO USUARIOS (SOLO ADMINISTRADOR)
# ==========================================
@login_required(login_url='/login/')
@requiere_roles(['ADMIN'])
def usuarios_listar(request):
    alerta = None
    if request.method == "POST":
        username = request.POST.get('username', '').strip()
        nombre = request.POST.get('nombre', '').strip()
        apellido = request.POST.get('apellido', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')
        rol = request.POST.get('rol', 'OPERARIO').strip().upper()

        if rol not in ['ADMIN', 'OPERARIO', 'CLIENTE']:
            rol = 'OPERARIO'

        if username and nombre and email and password:
            if len(password) < 10 or not any(c.isupper() for c in password):
                alerta = {
                    'tipo': 'error', 'texto': 'La contraseña requiere mínimo 10 caracteres y una mayúscula.'}
            elif not User.objects.filter(username=username).exists():
                nuevo = User.objects.create_user(
                    username=username, email=email, password=password)
                nuevo.first_name = nombre
                nuevo.last_name = apellido
                if rol == 'ADMIN':
                    nuevo.is_staff = True
                nuevo.save()
                PerfilUsuario.objects.update_or_create(
                    usuario=nuevo,
                    defaults={'rol': rol, 'documento': f"DOC-{nuevo.id}"}
                )
                if rol == 'CLIENTE':
                    Cliente.objects.get_or_create(
                        correo=email,
                        defaults={
                            'documento': f"CC-{nuevo.id}",
                            'nombres': nombre,
                            'apellidos': apellido or 'Cliente',
                            'telefono': '3000000000',
                            'direccion': 'Registrado por Administrador'
                        }
                    )
                alerta = {
                    'tipo': 'success',
                    'texto': f'Operario "{username}" registrado con éxito en la base de datos.' if rol == 'OPERARIO' else f'Usuario "{username}" ({rol}) creado exitosamente en la base de datos.'
                }
            else:
                alerta = {'tipo': 'error',
                          'texto': 'El nombre de usuario ya existe.'}
        else:
            alerta = {'tipo': 'error',
                      'texto': 'Complete todos los campos requeridos.'}

    usuarios = User.objects.select_related('perfil').all().order_by('-id')
    return render(request, 'Usuarios/listar_usuarios.html', {'usuarios': usuarios, 'alerta': alerta})


@login_required(login_url='/login/')
@requiere_roles(['ADMIN'])
def usuarios_eliminar(request, id):
    if request.method == "POST" and request.user.id != id:
        User.objects.filter(id=id).delete()
    return redirect('/admin-panel/usuarios/')


@login_required(login_url='/login/')
@requiere_roles(['ADMIN'])
def usuarios_editar(request, id):
    """Editar cualquier usuario (nombre, correo, rol, foto). Solo ADMIN."""
    usuario_obj = get_object_or_404(User, id=id)
    perfil, _ = PerfilUsuario.objects.get_or_create(
        usuario=usuario_obj,
        defaults={'rol': 'CLIENTE', 'documento': f"DOC-{usuario_obj.id}"}
    )
    alerta = None

    if request.method == "POST":
        nombre = request.POST.get('nombre', '').strip()
        apellido = request.POST.get('apellido', '').strip()
        email = request.POST.get('email', '').strip()
        rol = request.POST.get('rol', perfil.rol).strip().upper()
        nueva_pass = request.POST.get('nueva_password', '').strip()
        foto = request.FILES.get('foto')
        permite_foto = request.POST.get('permite_foto', 'on')

        if rol not in ['ADMIN', 'OPERARIO', 'CLIENTE']:
            rol = perfil.rol

        usuario_obj.first_name = nombre
        usuario_obj.last_name = apellido
        usuario_obj.email = email
        if rol == 'ADMIN':
            usuario_obj.is_staff = True
        else:
            usuario_obj.is_staff = False

        if nueva_pass:
            if len(nueva_pass) < 10 or not any(c.isupper() for c in nueva_pass):
                alerta = {
                    'tipo': 'error', 'texto': 'La contraseña requiere mínimo 10 caracteres y una mayúscula.'}
                return render(request, 'Usuarios/editar_usuario.html', {
                    'u': usuario_obj, 'perfil': perfil, 'alerta': alerta
                })
            usuario_obj.set_password(nueva_pass)

        usuario_obj.save()
        perfil.rol = rol
        if permite_foto == 'off' and perfil.foto:
            perfil.foto = None
        if foto:
            perfil.foto = foto
        perfil.save()

        if request.POST.get('from_modal') == '1':
            request.session['alerta_sesion'] = {
                'tipo': 'success',
                'texto': f'Usuario "{usuario_obj.username}" actualizado exitosamente.'
            }
            return redirect('/admin-panel/usuarios/')

        alerta = {'tipo': 'success',
                  'texto': f'Usuario "{usuario_obj.username}" actualizado exitosamente.'}
        return render(request, 'Usuarios/editar_usuario.html', {
            'u': usuario_obj, 'usuario': usuario_obj, 'perfil': perfil, 'alerta': alerta
        })

    return render(request, 'Usuarios/editar_usuario.html', {
        'u': usuario_obj, 'usuario': usuario_obj, 'perfil': perfil, 'alerta': alerta
    })


# ==========================================
# 4. MÓDULO CLIENTES (ADMINISTRADOR Y OPERARIO)
# ==========================================
@login_required(login_url='/login/')
@requiere_roles(['ADMIN', 'OPERARIO'])
def clientes_listar(request):
    try:
        with connection.cursor() as cursor:
            cursor.callproc('p_mostrarclientes')
            columnas = [col[0] for col in cursor.description]
            clientes = [dict(zip(columnas, fila))
                        for fila in cursor.fetchall()]
    except Exception:
        clientes = Cliente.objects.filter(estado=True).values()
    return render(request, 'Clientes/listar_clientes.html', {'clientes': clientes})


@login_required(login_url='/login/')
@requiere_roles(['ADMIN', 'OPERARIO'])
def clientes_form(request, id=None):
    cliente = get_object_or_404(Cliente, id=id) if id else None
    alerta = None

    if request.method == "POST":
        doc = request.POST.get('documento', '').strip()
        nombres = request.POST.get('nombres', '').strip()
        apellidos = request.POST.get('apellidos', '').strip()
        correo = request.POST.get('correo', '').strip()
        tel = request.POST.get('telefono', '').strip()
        dir_c = request.POST.get('direccion', '').strip()

        if doc and nombres and apellidos and correo and tel:
            try:
                if cliente:
                    cliente.documento = doc
                    cliente.nombres = nombres
                    cliente.apellidos = apellidos
                    cliente.correo = correo
                    cliente.telefono = tel
                    cliente.direccion = dir_c
                    cliente.save()
                else:
                    try:
                        with connection.cursor() as cursor:
                            cursor.callproc('p_insertarcliente', [
                                            doc, nombres, apellidos, correo, tel, dir_c])
                    except Exception:
                        Cliente.objects.create(
                            documento=doc, nombres=nombres, apellidos=apellidos,
                            correo=correo, telefono=tel, direccion=dir_c
                        )
                return redirect('/admin-panel/clientes/')
            except Exception as e:
                alerta = {'tipo': 'error',
                          'texto': f'Error al guardar cliente: {str(e)}'}
        else:
            alerta = {'tipo': 'error',
                      'texto': 'Faltan datos obligatorios del cliente.'}

    return render(request, 'Clientes/form_cliente.html', {'cliente': cliente, 'alerta': alerta})


@login_required(login_url='/login/')
@requiere_roles(['ADMIN'])
def clientes_eliminar(request, id):
    if request.method == "POST":
        cliente = get_object_or_404(Cliente, id=id)
        cliente.estado = False
        cliente.save()
    return redirect('/admin-panel/clientes/')


# ==========================================
# 5. MÓDULO PRODUCTOS (ADMIN, OPERARIO, CLIENTE)
# ==========================================
@login_required(login_url='/login/')
@requiere_roles(['ADMIN', 'OPERARIO', 'CLIENTE'])
def productos_listar(request):
    productos = Producto.objects.filter(estado=True)
    return render(request, 'Productos/listar_productos.html', {'productos': productos})


@login_required(login_url='/login/')
@requiere_roles(['ADMIN'])
def productos_form(request, id=None):
    producto = get_object_or_404(Producto, id=id) if id else None
    alerta = None

    if request.method == "POST":
        codigo = request.POST.get('codigo') or (
            producto.codigo if producto else f"AUT-{uuid.uuid4().hex[:6].upper()}")
        nombre = request.POST.get('nombre', '').strip()
        marca = request.POST.get('marca', '').strip()
        modelo = request.POST.get('modelo', '').strip()
        anio = request.POST.get('anio', '').strip()
        transmision = request.POST.get('transmision', '').strip()
        combustible = request.POST.get('combustible', '').strip()
        color = request.POST.get('color', '').strip()
        descripcion = request.POST.get('descripcion', '')
        precio = request.POST.get('precio')
        stock = request.POST.get('stock')
        foto = request.FILES.get('imagen')

        if nombre and precio and stock and (foto or producto):
            if producto:
                producto.codigo = codigo
                producto.nombre = nombre
                producto.marca = marca or None
                producto.modelo = modelo or None
                producto.anio = anio or None
                producto.transmision = transmision or None
                producto.combustible = combustible or None
                producto.color = color or None
                producto.descripcion = descripcion
                producto.precio = precio
                producto.stock = stock
                if foto:
                    producto.imagen = foto
                producto.save()
            else:
                Producto.objects.create(
                    codigo=codigo,
                    nombre=nombre,
                    marca=marca or None,
                    modelo=modelo or None,
                    anio=anio or None,
                    transmision=transmision or None,
                    combustible=combustible or None,
                    color=color or None,
                    descripcion=descripcion,
                    precio=precio,
                    stock=stock,
                    imagen=foto
                )
            return redirect('/admin-panel/productos/')
        else:
            alerta = {'tipo': 'error',
                      'texto': 'Todos los campos y la imagen son obligatorios.'}

    return render(request, 'Productos/form_producto.html', {'producto': producto, 'alerta': alerta})


@login_required(login_url='/login/')
@requiere_roles(['ADMIN'])
def productos_eliminar(request, id):
    if request.method == "POST":
        producto = get_object_or_404(Producto, id=id)
        producto.estado = False
        producto.save()
    return redirect('/admin-panel/productos/')


# ==========================================
# 6. MÓDULO SERVICIOS (SOLO ADMINISTRADOR)
# ==========================================
@login_required(login_url='/login/')
@requiere_roles(['ADMIN'])
def servicios_listar(request):
    servicios = Servicio.objects.filter(visible_publico=True)
    return render(request, 'Servicios/listar_servicios.html', {'servicios': servicios})


@login_required(login_url='/login/')
@requiere_roles(['ADMIN'])
def servicios_form(request, id=None):
    servicio = get_object_or_404(Servicio, id=id) if id else None
    alerta = None

    if request.method == "POST":
        titulo = request.POST.get('titulo')
        desc_corta = request.POST.get('descripcion_corta')
        desc_detallada = request.POST.get('descripcion_detallada')
        precio = request.POST.get('precio_estimado') or None
        foto = request.FILES.get('imagen')

        if titulo and desc_corta and desc_detallada and (foto or servicio):
            if servicio:
                servicio.titulo = titulo
                servicio.descripcion_corta = desc_corta
                servicio.descripcion_detallada = desc_detallada
                servicio.precio_estimado = precio
                if foto:
                    servicio.imagen = foto
                servicio.save()
            else:
                Servicio.objects.create(
                    titulo=titulo,
                    descripcion_corta=desc_corta,
                    descripcion_detallada=desc_detallada,
                    precio_estimado=precio,
                    imagen=foto
                )
            return redirect('/admin-panel/servicios/')
        else:
            alerta = {'tipo': 'error',
                      'texto': 'Complete todos los datos e imagen del servicio.'}

    return render(request, 'Servicios/form_servicio.html', {'servicio': servicio, 'alerta': alerta})


@login_required(login_url='/login/')
@requiere_roles(['ADMIN'])
def servicios_eliminar(request, id):
    if request.method == "POST":
        servicio = get_object_or_404(Servicio, id=id)
        servicio.visible_publico = False
        servicio.save()
    return redirect('/admin-panel/servicios/')


# ==========================================
# 7. MÓDULO VENTAS
# ==========================================
@login_required(login_url='/login/')
@requiere_roles(['ADMIN', 'OPERARIO', 'CLIENTE'])
def ventas_listar(request):
    rol = obtener_rol_usuario(request.user)
    if rol == 'CLIENTE':
        ventas = Venta.objects.filter(
            cliente__correo=request.user.email
        ).select_related('cliente', 'vendedor', 'vendedor__perfil').prefetch_related('detalles__producto').order_by('-fecha_venta')
    else:
        ventas = Venta.objects.select_related('cliente', 'vendedor', 'vendedor__perfil').prefetch_related(
            'detalles__producto').all().order_by('-fecha_venta')

    return render(request, 'Ventas/listar_ventas.html', {'ventas': ventas})


@login_required(login_url='/login/')
@requiere_roles(['ADMIN', 'OPERARIO', 'CLIENTE'])
def ventas_registrar(request):
    alerta = None
    rol = obtener_rol_usuario(request.user)
    producto_preseleccionado_id = request.GET.get('producto_id')
    canal_venta = 'ONLINE' if rol == 'CLIENTE' else 'PRESENCIAL'

    cliente_del_usuario = None
    if rol == 'CLIENTE':
        cliente_del_usuario, _ = Cliente.objects.get_or_create(
            correo=request.user.email,
            defaults={
                'documento': f"CC-{request.user.id}",
                'nombres': request.user.first_name or request.user.username,
                'apellidos': request.user.last_name or 'Cliente',
                'telefono': '3000000000',
                'direccion': 'Registrado desde la plataforma'
            }
        )

    if request.method == "POST":
        if rol == 'CLIENTE':
            cliente_id = cliente_del_usuario.id
        else:
            cliente_id = request.POST.get('cliente_id') or request.POST.get('cliente')

        producto_id = request.POST.get('producto_id') or request.POST.get('producto')
        if rol == 'CLIENTE':
            # Compra online desde el cliente: pago obligatorio con tarjeta
            metodo_pago = 'TARJETA'
        else:
            metodo_pago = request.POST.get('metodo_pago', 'EFECTIVO')
            if metodo_pago not in ['TARJETA', 'EFECTIVO']:
                metodo_pago = 'EFECTIVO'
        try:
            cantidad = int(request.POST.get('cantidad', 1))
        except (ValueError, TypeError):
            cantidad = 1

        producto = Producto.objects.filter(id=producto_id).first()
        cliente_obj = Cliente.objects.filter(id=cliente_id).first()

        if producto and cliente_obj and cantidad > 0 and producto.stock >= cantidad:
            num_factura = f"FAC-{uuid.uuid4().hex[:6].upper()}"
            try:
                with connection.cursor() as cursor:
                    cursor.callproc('p_registrarventa', [
                        num_factura,
                        cliente_obj.id,
                        request.user.id,
                        metodo_pago,
                        producto.id,
                        cantidad,
                        producto.precio
                    ])
                Venta.objects.filter(numero_factura=num_factura).update(canal_venta=canal_venta)
                return redirect('/admin-panel/ventas/')
            except Exception:
                try:
                    total_venta = producto.precio * cantidad
                    nueva_venta = Venta.objects.create(
                        numero_factura=num_factura,
                        cliente=cliente_obj,
                        vendedor=request.user,
                        canal_venta=canal_venta,
                        metodo_pago=metodo_pago,
                        total=total_venta
                    )
                    DetalleVenta.objects.create(
                        venta=nueva_venta,
                        producto=producto,
                        cantidad=cantidad,
                        precio_unitario=producto.precio,
                        subtotal=total_venta
                    )
                    producto.stock -= cantidad
                    producto.save()
                    return redirect('/admin-panel/ventas/')
                except Exception as ex2:
                    alerta = {
                        'tipo': 'error', 'texto': f'Error al registrar la transacción: {str(ex2)}'}
        else:
            alerta = {
                'tipo': 'error', 'texto': 'Stock insuficiente o datos no válidos para procesar la transacción.'}

    clientes = Cliente.objects.filter(estado=True)
    productos = Producto.objects.filter(estado=True, stock__gt=0)
    return render(request, 'Ventas/registrar_venta.html', {
        'clientes': clientes,
        'productos': productos,
        'alerta': alerta,
        'producto_preseleccionado_id': producto_preseleccionado_id,
        'cliente_del_usuario': cliente_del_usuario,
    })
