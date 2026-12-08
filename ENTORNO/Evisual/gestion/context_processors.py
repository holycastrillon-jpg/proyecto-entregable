from .models import PerfilUsuario


def user_role_context(request):
    if not hasattr(request, 'user') or not request.user.is_authenticated:
        return {
            'rol_usuario': None,
            'rol_nombre': 'Invitado',
            'es_admin': False,
            'es_operario': False,
            'es_cliente': False,
            'perfil_usuario': None,
            'foto_perfil_url': None,
        }

    user = request.user
    rol = 'CLIENTE'
    perfil = None

    try:
        perfil, _ = PerfilUsuario.objects.get_or_create(
            usuario=user,
            defaults={
                'rol': 'ADMIN' if (user.is_superuser or user.is_staff) else 'CLIENTE',
                'documento': f"CC-{user.id}",
            },
        )
        if user.is_superuser:
            rol = 'ADMIN'
        else:
            rol = perfil.rol
    except Exception:
        rol = 'ADMIN' if (user.is_staff or user.is_superuser) else 'CLIENTE'

    nombres = {
        'ADMIN': 'Administrador',
        'OPERARIO': 'Operario',
        'CLIENTE': 'Cliente',
    }

    foto_perfil_url = None
    try:
        if perfil and perfil.foto:
            foto_perfil_url = perfil.foto.url
    except Exception:
        foto_perfil_url = None

    alerta_sesion = request.session.pop('alerta_sesion', None)

    return {
        'rol_usuario': rol,
        'rol_nombre': nombres.get(rol, rol),
        'es_admin': (rol == 'ADMIN'),
        'es_operario': (rol == 'OPERARIO'),
        'es_cliente': (rol == 'CLIENTE'),
        'perfil_usuario': perfil,
        'foto_perfil_url': foto_perfil_url,
        'alerta_sesion': alerta_sesion,
    }
