from django.conf import settings
from django.conf.urls.static import static
from django.urls import path
from gestion import views

urlpatterns = [
    # --- SITIO WEB PÚBLICO ---
    path('', views.publico_home, name='inicio'),
    path('servicios/', views.publico_servicios, name='publico_servicios'),
    path('productos/', views.publico_productos, name='publico_productos'),
    path('contactenos/', views.publico_contacto, name='publico_contacto'),

    # --- LOGIN, REGISTRO Y SALIR ---
    path('login/', views.login_view, name='login'),
    path('registro/', views.registro_publico, name='registro_publico'),
    path('salir/', views.logout_view, name='salir'),
    path('mi-cuenta/', views.mi_cuenta, name='mi_cuenta'),

    # --- DASHBOARD (SOLO ADMIN) ---
    path('admin-panel/dashboard/', views.dashboard, name='dashboard'),

    # --- MÓDULO USUARIOS ---
    path('admin-panel/usuarios/', views.usuarios_listar, name='usuarios_listar'),
    path('admin-panel/usuarios/editar/<int:id>/',
         views.usuarios_editar, name='usuarios_editar'),
    path('admin-panel/usuarios/eliminar/<int:id>/',
         views.usuarios_eliminar, name='usuarios_eliminar'),

    # --- MÓDULO CLIENTES ---
    path('admin-panel/clientes/', views.clientes_listar, name='clientes_listar'),
    path('admin-panel/clientes/nuevo/',
         views.clientes_form, name='clientes_nuevo'),
    path('admin-panel/clientes/editar/<int:id>/',
         views.clientes_form, name='clientes_editar'),
    path('admin-panel/clientes/eliminar/<int:id>/',
         views.clientes_eliminar, name='clientes_eliminar'),

    # --- MÓDULO PRODUCTOS ---
    path('admin-panel/productos/', views.productos_listar, name='productos_listar'),
    path('admin-panel/productos/nuevo/',
         views.productos_form, name='productos_nuevo'),
    path('admin-panel/productos/editar/<int:id>/',
         views.productos_form, name='productos_editar'),
    path('admin-panel/productos/eliminar/<int:id>/',
         views.productos_eliminar, name='productos_eliminar'),

    # --- MÓDULO SERVICIOS ---
    path('admin-panel/servicios/', views.servicios_listar, name='servicios_listar'),
    path('admin-panel/servicios/nuevo/',
         views.servicios_form, name='servicios_nuevo'),
    path('admin-panel/servicios/editar/<int:id>/',
         views.servicios_form, name='servicios_editar'),
    path('admin-panel/servicios/eliminar/<int:id>/',
         views.servicios_eliminar, name='servicios_eliminar'),

    # --- MÓDULO VENTAS ---
    path('admin-panel/ventas/', views.ventas_listar, name='ventas_listar'),
    path('admin-panel/ventas/nueva/',
         views.ventas_registrar, name='ventas_registrar'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL,
                          document_root=settings.MEDIA_ROOT)
    if getattr(settings, 'STATICFILES_DIRS', None):
        urlpatterns += static(settings.STATIC_URL,
                              document_root=settings.STATICFILES_DIRS[0])
