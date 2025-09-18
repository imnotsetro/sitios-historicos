import enum


class ConservationStatus(enum.Enum):
    GOOD = "Bueno"
    REGULAR = "Regular"
    BAD = "Malo"


class SiteCategory(enum.Enum):
    ARCHITECTURE = "Arquitectura"
    INFRASTRUCTURE = "Infraestructura"
    ARCHAEOLOGICAL = "Sitio arqueológico"
    MONUMENT = "Monumento"
    CULTURAL = "Sitio cultural"
    RELIGIOUS = "Sitio religioso"


class ActionType(enum.Enum):
    CREATE = "Creación"
    UPDATE = "Edición"
    DELETE = "Eliminación"
    STATE_CHANGE = "Cambio de estado"
    TAG_CHANGE = "Cambio de tags"
    IMAGE_CHANGE = "Cambio de imágenes"
