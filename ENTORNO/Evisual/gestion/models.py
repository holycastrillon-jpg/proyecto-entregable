from django.db import models
from django.contrib.auth.models import User


# =========================================================================
# 1. MÓDULO USUARIOS / PERFIL (Extiende el User nativo para Login y Roles)
# =========================================================================
class PerfilUsuario(models.Model):
    ROLES = (
        ('ADMIN', 'Administrador'),
        ('OPERARIO', 'Operario'),
        ('CLIENTE', 'Cliente'),
    )
    usuario = models.OneToOneField(User, on_delete=models.CASCADE, related_name='perfil')
    documento = models.CharField(max_length=50, blank=True, null=True, verbose_name="Documento")
    telefono = models.CharField(max_length=20, blank=True, null=True, verbose_name="Teléfono")
    rol = models.CharField(max_length=15, choices=ROLES, default='CLIENTE', verbose_name="Rol")
    activo = models.BooleanField(default=True, verbose_name="Estado Activo")
    foto = models.ImageField(upload_to='perfiles/', blank=True, null=True, verbose_name="Foto de Perfil")

    class Meta:
        db_table = 'perfiles_usuarios'
        verbose_name = 'Perfil de Usuario'
        verbose_name_plural = 'Perfiles de Usuarios'

    def __str__(self):
        return f"{self.usuario.get_full_name() or self.usuario.username} ({self.get_rol_display()})"


# =========================================================================
# 2. MÓDULO CLIENTES
# =========================================================================
class Cliente(models.Model):
    documento = models.CharField(max_length=20, unique=True, verbose_name="Cédula / NIT")
    nombres = models.CharField(max_length=100, verbose_name="Nombres")
    apellidos = models.CharField(max_length=100, verbose_name="Apellidos")
    correo = models.EmailField(max_length=150, unique=True, verbose_name="Correo Electrónico")
    telefono = models.CharField(max_length=20, verbose_name="Teléfono")
    direccion = models.CharField(max_length=200, blank=True, null=True, verbose_name="Dirección")
    estado = models.BooleanField(default=True, verbose_name="Activo")
    fecha_registro = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'clientes'
        ordering = ['-id']

    def __str__(self):
        return f"{self.documento} - {self.nombres} {self.apellidos}"


# =========================================================================
# 3. MÓDULO PRODUCTOS
# =========================================================================
class Producto(models.Model):
    codigo = models.CharField(max_length=30, unique=True, verbose_name="Código")
    nombre = models.CharField(max_length=150, verbose_name="Nombre del Producto")
    marca = models.CharField(max_length=80, blank=True, null=True, verbose_name="Marca")
    modelo = models.CharField(max_length=80, blank=True, null=True, verbose_name="Modelo")
    anio = models.CharField(max_length=10, blank=True, null=True, verbose_name="Año")
    transmision = models.CharField(max_length=40, blank=True, null=True, verbose_name="Transmisión")
    combustible = models.CharField(max_length=40, blank=True, null=True, verbose_name="Combustible")
    color = models.CharField(max_length=40, blank=True, null=True, verbose_name="Color")
    descripcion = models.TextField(blank=True, null=True, verbose_name="Descripción")
    precio = models.DecimalField(max_digits=12, decimal_places=2, verbose_name="Precio Unitario")
    stock = models.PositiveIntegerField(default=0, verbose_name="Stock Disponible")
    imagen = models.ImageField(upload_to='productos/', blank=True, null=True, verbose_name="Imagen")
    destacado_publico = models.BooleanField(default=True, verbose_name="Mostrar en Sitio Público")
    estado = models.BooleanField(default=True, verbose_name="Activo")
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'productos'
        ordering = ['nombre']

    def __str__(self):
        return f"{self.codigo} - {self.nombre} (${self.precio})"


# =========================================================================
# 4. MÓDULO SERVICIOS DINÁMICOS (Alimenta el sitio público y el admin)
# =========================================================================
class Servicio(models.Model):
    titulo = models.CharField(max_length=150, verbose_name="Nombre del Servicio")
    descripcion_corta = models.CharField(max_length=255, verbose_name="Resumen para Tarjeta Pública")
    descripcion_detallada = models.TextField(verbose_name="Descripción Completa")
    precio_estimado = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True, verbose_name="Precio Referencia")
    imagen = models.ImageField(upload_to='servicios/', verbose_name="Imagen del Servicio")
    visible_publico = models.BooleanField(default=True, verbose_name="Publicar en Web")
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'servicios'
        ordering = ['-fecha_creacion']

    def __str__(self):
        return self.titulo


# =========================================================================
# 5. MÓDULO VENTAS (Maestro: Venta + Detalle: DetalleVenta)
# =========================================================================
class Venta(models.Model):
    METODOS_PAGO = (
        ('EFECTIVO', 'Efectivo'),
        ('TRANSFERENCIA', 'Transferencia'),
        ('TARJETA', 'Tarjeta Débito / Crédito'),
    )
    CANALES_VENTA = (
        ('ONLINE', 'Compra Online (Cliente)'),
        ('PRESENCIAL', 'Venta Directa (Operario)'),
    )
    numero_factura = models.CharField(max_length=20, unique=True, verbose_name="N° Factura")
    cliente = models.ForeignKey(Cliente, on_delete=models.PROTECT, related_name='ventas', verbose_name="Cliente")
    vendedor = models.ForeignKey(User, on_delete=models.PROTECT, related_name='ventas_realizadas', verbose_name="Vendedor")
    canal_venta = models.CharField(max_length=20, choices=CANALES_VENTA, default='PRESENCIAL', verbose_name="Canal de Venta")
    fecha_venta = models.DateTimeField(auto_now_add=True, verbose_name="Fecha y Hora")
    metodo_pago = models.CharField(max_length=20, choices=METODOS_PAGO, default='EFECTIVO', verbose_name="Método de Pago")
    total = models.DecimalField(max_digits=14, decimal_places=2, default=0, verbose_name="Total Venta")
    observaciones = models.TextField(blank=True, null=True, verbose_name="Observaciones")

    class Meta:
        db_table = 'ventas'
        ordering = ['-fecha_venta']

    def __str__(self):
        return f"Factura {self.numero_factura} - {self.cliente.nombres} (${self.total})"


class DetalleVenta(models.Model):
    venta = models.ForeignKey(Venta, on_delete=models.CASCADE, related_name='detalles')
    producto = models.ForeignKey(Producto, on_delete=models.PROTECT, related_name='detalles_venta')
    cantidad = models.PositiveIntegerField(verbose_name="Cantidad")
    precio_unitario = models.DecimalField(max_digits=12, decimal_places=2, verbose_name="Precio al Momento")
    subtotal = models.DecimalField(max_digits=14, decimal_places=2, verbose_name="Subtotal")

    class Meta:
        db_table = 'detalle_ventas'

    def save(self, *args, **kwargs):
        # Calcula automáticamente el subtotal antes de guardar en MySQL
        self.subtotal = self.cantidad * self.precio_unitario
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.venta.numero_factura} | {self.producto.nombre} x{self.cantidad}"
    
    
    