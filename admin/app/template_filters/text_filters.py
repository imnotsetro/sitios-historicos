"""
Filtros relacionados con procesamiento de texto
"""
import re
import unicodedata


def truncate_filename(filename, max_length=30):
    """
    Trunca un nombre de archivo manteniendo la extensión
    """
    if not filename or len(filename) <= max_length:
        return filename

    if '.' in filename:
        name, ext = filename.rsplit('.', 1)
        available_length = max_length - len(ext) - 4

        if available_length > 0:
            return f"{name[:available_length]}...{ext}"

    return f"{filename[:max_length - 3]}..."


def slugify(text):
    """
    Convierte texto a un slug válido para URLs

    Args:
        text: Texto a convertir

    Returns:
        str: Slug válido
    """
    if not text:
        return ''

    # Normalizar unicode
    text = unicodedata.normalize('NFKD', text)
    text = text.encode('ascii', 'ignore').decode('ascii')

    # Convertir a minúsculas y reemplazar espacios/caracteres especiales
    text = re.sub(r'[^\w\s-]', '', text.lower())
    text = re.sub(r'[-\s]+', '-', text)

    return text.strip('-')


def capitalize_words(text):
    """
    Capitaliza cada palabra en el texto
    """
    if not text:
        return ''

    return ' '.join(word.capitalize() for word in text.split())

def register_template_filters(app):
    """
    Registra los filtros de plantilla en la aplicación Flask

    Args:
        app: Instancia de Flask
    """
    app.template_filter('truncate_filename')(truncate_filename)
    app.template_filter('slugify')(slugify)
    app.template_filter('capitalize_words')(capitalize_words)