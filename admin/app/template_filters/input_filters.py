"""
Template filters para la aplicación web
"""
from flask_wtf.file import FileAllowed


def get_file_extensions(field):
    """
    Extrae las extensiones permitidas de un FileField con validador FileAllowed

    Args:
        field: Campo FileField de WTForms

    Returns:
        str: Extensiones separadas por coma con formato .ext1,.ext2
    """
    for validator in field.validators:
        if isinstance(validator, FileAllowed) and validator.upload_set:
            # Agregar punto antes de cada extensión
            extensions = [f'.{ext}' for ext in validator.upload_set]
            return ','.join(extensions)
    return ''


def format_file_size(size_in_bytes):
    """
    Convierte bytes a formato legible (KB, MB, GB)

    Args:
        size_in_bytes: Tamaño en bytes

    Returns:
        str: Tamaño formateado
    """
    if not size_in_bytes:
        return "0 B"

    units = ['B', 'KB', 'MB', 'GB', 'TB']
    size = float(size_in_bytes)
    unit_index = 0

    while size >= 1024 and unit_index < len(units) - 1:
        size /= 1024
        unit_index += 1

    return f"{size:.1f} {units[unit_index]}"


def truncate_filename(filename, max_length=30):
    """
    Trunca un nombre de archivo manteniendo la extensión

    Args:
        filename: Nombre del archivo
        max_length: Longitud máxima

    Returns:
        str: Nombre truncado
    """
    if not filename or len(filename) <= max_length:
        return filename

    # Separar nombre y extensión
    if '.' in filename:
        name, ext = filename.rsplit('.', 1)
        available_length = max_length - len(ext) - 4  # 4 chars para "..." y "."

        if available_length > 0:
            return f"{name[:available_length]}...{ext}"

    return f"{filename[:max_length - 3]}..."


def register_template_filters(app):
    """
    Registra todos los filtros de template en la aplicación Flask

    Args:
        app: Instancia de Flask
    """
    app.template_filter('get_file_extensions')(get_file_extensions)
    app.template_filter('format_file_size')(format_file_size)
    app.template_filter('truncate_filename')(truncate_filename)