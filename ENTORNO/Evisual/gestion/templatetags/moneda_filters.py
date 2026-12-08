from decimal import Decimal, InvalidOperation
from django import template

register = template.Library()


@register.filter(name='cop')
def formato_cop(value):
    """Formatea un valor numérico en Pesos Colombianos: $185.000.000 COP."""
    if value is None or value == '':
        return '—'
    try:
        num = Decimal(str(value).replace(',', '.').strip())
    except (InvalidOperation, ValueError, TypeError):
        return str(value)

    entero = int(round(num))
    signo = '-' if entero < 0 else ''
    entero_abs = abs(entero)
    formateado = f"{entero_abs:,}".replace(',', '.')
    return f"{signo}${formateado} COP"
