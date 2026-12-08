class NoCacheAdminMiddleware:
    """
    Middleware para evitar que el navegador guarde en memoria caché
    las páginas administrativas (/admin-panel/) y de autenticación (/login/, /salir/).
    Esto evita que al pulsar el botón 'Atrás' del navegador se pueda ver
    el contenido de una sesión ya cerrada.
    """
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        if request.path.startswith('/admin-panel/') or request.path in ['/login/', '/salir/']:
            response['Cache-Control'] = 'no-cache, no-store, must-revalidate, max-age=0'
            response['Pragma'] = 'no-cache'
            response['Expires'] = '0'
        return response
