# models/historic_site.py
from datetime import datetime, timezone
from sqlalchemy.orm import Mapped, mapped_column, relationship, column_property
from sqlalchemy import String, Integer, Boolean, DateTime, Text, ForeignKey, and_, or_, select, func
from sqlalchemy.ext.hybrid import hybrid_property
from geoalchemy2 import Geometry, WKTElement, Geography
from geoalchemy2.shape import to_shape
from typing import Optional, TYPE_CHECKING

from app.database.database import db, Base
from app.database.models.associations import site_tags
from app.database.models.review import Review

if TYPE_CHECKING:
    from app.database.models.site_history import SiteHistory
    from app.database.models.user import User
    from app.database.models.conservation_status import ConservationStatus
    from app.database.models.site_category import SiteCategory
    from app.database.models.tag import Tag
    from app.database.models.action_type import ActionType
    from app.database.models.review import Review
    from app.database.models.review_status import ReviewStatus
    from app.database.models.city import City


class HistoricSite(Base):
    """Modelo principal de Sitios Históricos"""
    __tablename__ = 'historic_sites'

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(200), index=True)
    brief_description: Mapped[str] = mapped_column(String(500))
    full_description: Mapped[str] = mapped_column(Text)

    city_id: Mapped[int] = mapped_column(Integer, ForeignKey('cities.id'), index=True)

    location = mapped_column(
        Geometry(geometry_type='POINT', srid=4326),
        nullable=False,
        index=True
    )

    conservation_status_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey('conservation_statuses.id'),
        index=True
    )
    category_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey('site_categories.id'),
        index=True
    )

    inauguration_year: Mapped[int] = mapped_column(Integer)
    is_visible: Mapped[bool] = mapped_column(Boolean, default=False, index=True)
    deleted: Mapped[bool] = mapped_column(Boolean, default=False, index=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        index=True
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc)
    )

    # Relaciones
    city_rel: Mapped["City"] = relationship(
        "City",
        back_populates="historic_sites"
    )

    conservation_status_rel: Mapped["ConservationStatus"] = relationship(
        "ConservationStatus",
        back_populates="historic_sites"
    )

    category_rel: Mapped["SiteCategory"] = relationship(
        "SiteCategory",
        back_populates="historic_sites"
    )

    tags: Mapped[list["Tag"]] = relationship(
        "Tag",
        secondary=site_tags,
        back_populates="sites"
    )

    history: Mapped[list["SiteHistory"]] = relationship(
        "SiteHistory",
        back_populates="site",
        order_by="SiteHistory.created_at.desc()"
    )

    # Relaciones con reviews e imágenes
    reviews: Mapped[list["Review"]] = relationship(
        "Review",
        back_populates="historic_site",
        lazy="dynamic"
    )

    images: Mapped[list["SiteImage"]] = relationship(
        "SiteImage",
        back_populates="historic_site",
        order_by="SiteImage.display_order",
        lazy="joined",
    )

    favorited_by: Mapped[list["Favorite"]] = relationship(
        "Favorite",
        back_populates="historic_site",
    )

    @hybrid_property
    def conservation_status(self):
        """Compatibilidad: retorna el nombre del estado de conservación"""
        return self.conservation_status_rel.name if self.conservation_status_rel else None

    @hybrid_property
    def city(self):
        """Compatibilidad: retorna el nombre de la ciudad"""
        return self.city_rel.name if self.city_rel else None

    @hybrid_property
    def province(self):
        """Compatibilidad: retorna el nombre de la provincia"""
        return self.city_rel.province.name if self.city_rel and self.city_rel.province else None

    @hybrid_property
    def category(self):
        """Compatibilidad: retorna el nombre de la categoría"""
        return self.category_rel.name if self.category_rel else None

    @property
    def latitude(self) -> float:
        """Obtiene la latitud desde el punto geométrico"""
        if self.location:
            point = to_shape(self.location)
            return point.y
        return None

    @property
    def longitude(self) -> float:
        """Obtiene la longitud desde el punto geométrico"""
        if self.location:
            point = to_shape(self.location)
            return point.x
        return None

    @property
    def coordinates(self) -> tuple:
        """Retorna las coordenadas como tupla (lat, lng)"""
        return (self.latitude, self.longitude)

    def set_coordinates(self, latitude: float, longitude: float):
        """Establece las coordenadas creando un punto geométrico"""
        from geoalchemy2.elements import WKTElement
        self.location = WKTElement(f'POINT({longitude} {latitude})', srid=4326)

    @property
    def created_by(self):
        """Obtiene el usuario que creó el sitio desde el historial"""
        if not hasattr(self, '_created_by_cache'):
            from app.database.models.action_type import ActionType
            from app.database.models.site_history import SiteHistory

            creation_entry = db.session.execute(
                select(SiteHistory)
                .join(ActionType, SiteHistory.action_type_id == ActionType.id)
                .where(
                    SiteHistory.site_id == self.id,
                    ActionType.name == 'create'  # ✅ Usar 'create' como está en seeds.py
                )
                .order_by(SiteHistory.created_at.asc())
            ).scalar_one_or_none()

            self._created_by_cache = creation_entry.user if creation_entry else None

        return self._created_by_cache

    @property
    def created_by_id(self):
        """Obtiene el ID del usuario que creó el sitio"""
        created_by_user = self.created_by
        return created_by_user.id if created_by_user else None

    @property
    def last_modified_by(self):
        """✅ NUEVO: Obtiene el usuario que modificó el sitio por última vez desde el historial"""
        if not hasattr(self, '_last_modified_by_cache'):
            # Obtener la última entrada del historial
            from app.database.models.site_history import SiteHistory
            last_entry = db.session.execute(
                select(SiteHistory)
                .where(SiteHistory.site_id == self.id)
                .order_by(SiteHistory.created_at.desc())
                .limit(1)
            ).scalar_one_or_none()

            self._last_modified_by_cache = last_entry.user if last_entry else None

        return self._last_modified_by_cache

    @property
    def last_modified_by_id(self):
        """✅ NUEVO: Obtiene el ID del usuario que modificó el sitio por última vez"""
        last_modified_user = self.last_modified_by
        return last_modified_user.id if last_modified_user else None

    @property
    def last_modified_at(self):
        """✅ NUEVO: Obtiene la fecha de la última modificación desde el historial"""
        if not hasattr(self, '_last_modified_at_cache'):
            from app.database.models.site_history import SiteHistory

            last_entry = db.session.execute(
                select(SiteHistory)
                .where(SiteHistory.site_id == self.id)
                .order_by(SiteHistory.created_at.desc())
                .limit(1)
            ).scalar_one_or_none()

            self._last_modified_at_cache = last_entry.created_at if last_entry else self.created_at

        return self._last_modified_at_cache

    @property
    def reviews_count(self) -> int:
        """Cuenta de reviews aceptadas"""
        if hasattr(self, '_reviews_count'):
            return self._reviews_count

        from app.database.models.review_status import ReviewStatus
        accepted_status = ReviewStatus.find_by_name('aceptada')
        if not accepted_status:
            return 0

        count = self.reviews.filter(Review.status_id == accepted_status.id).count()
        self._reviews_count = count
        return count

    @property
    def reviews_average(self) -> float:
        """Promedio de ratings de reviews aceptadas"""
        if hasattr(self, '_reviews_average'):
            return self._reviews_average

        from app.database.models.review_status import ReviewStatus
        from sqlalchemy import func

        accepted_status = ReviewStatus.find_by_name('aceptada')
        if not accepted_status:
            return 0.0

        avg = (self.reviews
               .filter(Review.status_id == accepted_status.id)
               .with_entities(func.avg(Review.rating))
               .scalar())

        result = float(avg) if avg else 0.0
        self._reviews_average = result
        return result

    @classmethod
    def create(cls, user, name: str, brief_description: str,
               city, province, latitude: float, longitude: float,
               conservation_status, category,
               full_description: str, inauguration_year: int,
               tag_ids: list, is_visible: bool = True, **kwargs):
        """
        Crea un nuevo sitio histórico con todas las relaciones necesarias

        Args:
            user: Usuario que crea el sitio
            name: Nombre del sitio
            brief_description: Descripción breve
            city: ID de ciudad (int) o nombre de ciudad (str)
            province: ID de provincia (int) o nombre de provincia (str) - usado si city es str
            latitude: Latitud
            longitude: Longitud
            conservation_status: ID (int) o nombre (str) del estado de conservación
            category: ID (int) o nombre (str) de la categoría
            full_description: Descripción completa (opcional)
            inauguration_year: Año de inauguración (opcional)
            is_visible: Si el sitio es visible (default: False)
            tag_ids: Lista de IDs de tags (opcional)
            **kwargs: Argumentos adicionales

        Returns:
            HistoricSite: Instancia del sitio creado

        Raises:
            ValueError: Si no se encuentran las relaciones especificadas
            ValidationError: Si faltan datos requeridos
        """
        from app.database.models.city import City
        from app.database.models.province import Province
        from app.database.models.conservation_status import ConservationStatus
        from app.database.models.site_category import SiteCategory
        from app.database.models.action_type import ActionType
        from sqlalchemy.exc import IntegrityError


        if isinstance(province, Province):
            province_id = province.id
        elif isinstance(province, int):
            province_id = province
        else:
            province_id = Province.get_or_create(province).id

        if isinstance(city, City):
            city_id = city.id
        elif isinstance(city, int):
            city_id = city
        else:
            city_id = City.get_or_create(city, province_id).id

        # Resolver estado de conservación
        if isinstance(conservation_status, ConservationStatus):
            conservation_status_id = conservation_status.id
        elif isinstance(conservation_status, int):
            conservation_status_id = conservation_status
        else:
            conservation_status_id = ConservationStatus.get_or_create(conservation_status).id

        # Resolver categoría
        if isinstance(category, SiteCategory):
            category_id = category.id
        elif isinstance(category, int):
            category_id = category
        else:
            category_id = SiteCategory.get_or_create(category).id

        try:

            # Crear punto geométrico
            point = WKTElement(f'POINT({float(longitude)} {float(latitude)})', srid=4326)

            # Crear la instancia
            site = cls(
                name=name.strip(),
                brief_description=brief_description.strip(),
                full_description=full_description.strip(),
                city_id=city_id,
                location=point,
                conservation_status_id=conservation_status_id,
                category_id=category_id,
                inauguration_year=inauguration_year,
                is_visible=bool(is_visible),
                **kwargs
            )

            # Agregar a la sesión y obtener ID
            db.session.add(site)
            db.session.flush()

            # Sincronizar tags si se proporcionan
            if tag_ids:
                site.sync_tags(tag_ids)

            # Registrar en el historial
            action_type = db.session.execute(
                select(ActionType).where(ActionType.name == 'create')
            ).scalar_one_or_none()

            if action_type:
                site.log_modification(user, action_type.id, f"Sitio histórico creado <{site.name}>")

            # Confirmar cambios
            db.session.commit()

            return site

        except IntegrityError as e:
            db.session.rollback()
            raise ValueError(f"Error de integridad en la base de datos: {str(e)}")
        except Exception as e:
            db.session.rollback()
            raise ValueError(f"Error al crear el sitio: {str(e)}")

    def update(self, user, name: str = None, brief_description: str = None,
               city=None, province=None, latitude: float = None, longitude: float = None,
               conservation_status=None, category=None, full_description: str = None,
               inauguration_year: int = None, tag_ids: list = None,
               is_visible: bool = None, **kwargs):
        """
        Actualiza el sitio histórico campo por campo, persistiendo y registrando cada cambio individual

        Args:
            user: Usuario que realiza la actualización (obligatorio)
            name: Nombre del sitio
            brief_description: Descripción breve
            city: ID de ciudad (int) o nombre de ciudad (str)
            province: ID de provincia (int) o nombre de provincia (str)
            latitude: Latitud
            longitude: Longitud
            conservation_status: ID (int) o nombre (str) del estado de conservación
            category: ID (int) o nombre (str) de la categoría
            full_description: Descripción completa
            inauguration_year: Año de inauguración
            is_visible: Si el sitio es visible
            tag_ids: Lista de IDs de tags
            **kwargs: Argumentos adicionales

        Returns:
            HistoricSite: La instancia actualizada
        """
        from app.database.models.city import City
        from app.database.models.province import Province
        from app.database.models.conservation_status import ConservationStatus
        from app.database.models.site_category import SiteCategory
        from app.database.models.action_type import ActionType
        from app.database.models.site_history import SiteHistory
        from sqlalchemy.exc import IntegrityError

        try:
            # Resolver el user_id
            from app.database.models.user import User
            if isinstance(user, int):
                user = User.find_by_id(user)
            elif isinstance(user, User):
                pass
            else:
                raise ValueError("El usuario debe ser una instancia de User o un ID entero")

            # ========================================
            # 1. ACTUALIZAR NOMBRE
            # ========================================
            if name is not None:
                old_value = self.name
                new_value = name.strip()

                if old_value != new_value:
                    self.name = new_value
                    db.session.commit()

                    # Buscar o crear ActionType
                    action_type = ActionType.find_by_name('name_changed')
                    if not action_type:
                        action_type = ActionType.create(
                            name='name_changed',
                            description=f"Cambio de nombre"
                        )

                    # Crear SiteHistory
                    SiteHistory.create(
                        site_id=self.id,
                        user_id=user.id,
                        action_type_id=action_type.id,
                        description=f"'{old_value}' → '{new_value}'"
                    )

            # ========================================
            # 2. ACTUALIZAR DESCRIPCIÓN BREVE
            # ========================================
            if brief_description is not None:
                old_value = self.brief_description
                new_value = brief_description.strip()

                if old_value != new_value:
                    self.brief_description = new_value
                    db.session.commit()

                    # Buscar o crear ActionType
                    action_type = ActionType.find_by_name('brief_description_changed')
                    if not action_type:
                        action_type = ActionType.create(
                            name='brief_description_changed',
                            description=f"Cambio de descripción breve"
                        )

                    # Crear SiteHistory
                    SiteHistory.create(
                        site_id=self.id,
                        user_id=user.id,
                        action_type_id=action_type.id,
                        description=f"'{old_value}' → '{new_value}'"
                    )

            # ========================================
            # 3. ACTUALIZAR DESCRIPCIÓN COMPLETA
            # ========================================
            if full_description is not None:
                old_value = self.full_description
                new_value = full_description.strip()

                if old_value != new_value:
                    self.full_description = new_value
                    db.session.commit()

                    # Buscar o crear ActionType
                    action_type = ActionType.find_by_name('full_description_changed')
                    if not action_type:
                        action_type = ActionType.create(
                            name='full_description_changed',
                            description=f"Cambio de descripción completa"
                        )

                    # Crear SiteHistory
                    SiteHistory.create(
                        site_id=self.id,
                        user_id=user.id,
                        action_type_id=action_type.id,
                        description=f"'{old_value}' → '{new_value}'"
                    )

            # ========================================
            # 4. ACTUALIZAR COORDENADAS
            # ========================================
            if latitude is not None or longitude is not None:
                old_lat = self.latitude
                old_lng = self.longitude

                new_lat = float(latitude) if latitude is not None else old_lat
                new_lng = float(longitude) if longitude is not None else old_lng

                if old_lat != new_lat or old_lng != new_lng:
                    # Crear nuevo punto geométrico
                    new_point = WKTElement(f'POINT({new_lng} {new_lat})', srid=4326)
                    self.location = new_point
                    db.session.commit()

                    # Registrar cambio
                    action_type = ActionType.find_by_name('location_changed')
                    if not action_type:
                        action_type = ActionType.create(
                            name='location_changed',
                            description=f"Cambio de ubicación"
                        )

                    SiteHistory.create(
                        site_id=self.id,
                        user_id=user.id,
                        action_type_id=action_type.id,
                        description=f"({old_lat}, {old_lng}) → ({new_lat}, {new_lng})"
                    )

            # ========================================
            # 5. ACTUALIZAR AÑO DE INAUGURACIÓN
            # ========================================
            if inauguration_year is not None:
                old_value = self.inauguration_year
                new_value = int(inauguration_year)

                if old_value != new_value:
                    self.inauguration_year = new_value
                    db.session.commit()

                    # Buscar o crear ActionType
                    action_type = ActionType.find_by_name('inauguration_year_changed')
                    if not action_type:
                        action_type = ActionType.create(
                            name='inauguration_year_changed',
                            description=f"Cambio de año de inauguración"
                        )

                    # Crear SiteHistory
                    SiteHistory.create(
                        site_id=self.id,
                        user_id=user.id,
                        action_type_id=action_type.id,
                        description=f"{old_value} → {new_value}"
                    )

            # ========================================
            # 6. ACTUALIZAR VISIBILIDAD
            # ========================================
            if is_visible is not None:
                old_value = self.is_visible
                new_value = bool(is_visible)

                if old_value != new_value:
                    self.is_visible = new_value
                    db.session.commit()

                    # Buscar o crear ActionType
                    action_type = ActionType.find_by_name('is_visible_changed')
                    if not action_type:
                        action_type = ActionType.create(
                            name='is_visible_changed',
                            description=f"Cambio de visibilidad"
                        )

                    # Crear SiteHistory
                    SiteHistory.create(
                        site_id=self.id,
                        user_id=user.id,
                        action_type_id=action_type.id,
                        description=f"{old_value} → {new_value}"
                    )

            # ========================================
            # 7. ACTUALIZAR CIUDAD
            # ========================================
            if city is not None:
                old_city_id = self.city_id
                old_city_name = self.city_rel.name if self.city_rel else None

                # Resolver provincia si es necesaria
                province_id = None
                if province is not None:
                    if isinstance(province, Province):
                        province_id = province.id
                    elif isinstance(province, int):
                        province_id = province
                    else:
                        province_result = Province.get_or_create(province)
                        province_id = province_result.id if hasattr(province_result, 'id') else province_result

                # Resolver ciudad
                new_city_id = None
                if isinstance(city, City):
                    new_city_id = city.id
                elif isinstance(city, int):
                    new_city_id = city
                else:
                    city_result = City.get_or_create(city, province_id)
                    new_city_id = city_result.id if hasattr(city_result, 'id') else city_result

                if old_city_id != new_city_id:
                    self.city_id = new_city_id
                    db.session.commit()

                    # Obtener nombre de nueva ciudad para el historial
                    new_city = db.session.get(City, new_city_id)
                    new_city_name = new_city.name if new_city else None

                    # Buscar o crear ActionType
                    action_type = ActionType.find_by_name('city_changed')
                    if not action_type:
                        action_type = ActionType.create(
                            name='city_changed',
                            description=f"Cambio de ciudad"
                        )

                    # Crear SiteHistory
                    SiteHistory.create(
                        site_id=self.id,
                        user_id=user.id,
                        action_type_id=action_type.id,
                        description=f"'{old_city_name}' → '{new_city_name}'"
                    )

            # ========================================
            # 8. ACTUALIZAR ESTADO DE CONSERVACIÓN
            # ========================================
            if conservation_status is not None:
                old_status_id = self.conservation_status_id
                old_status_name = self.conservation_status_rel.name if self.conservation_status_rel else None

                # Resolver estado de conservación
                new_status_id = None
                if isinstance(conservation_status, ConservationStatus):
                    new_status_id = conservation_status.id
                elif isinstance(conservation_status, int):
                    new_status_id = conservation_status
                else:
                    status_result = ConservationStatus.get_or_create(conservation_status)
                    new_status_id = status_result.id if hasattr(status_result, 'id') else status_result

                if old_status_id != new_status_id:
                    self.conservation_status_id = new_status_id
                    db.session.commit()

                    # Obtener nombre del nuevo estado para el historial
                    new_status = db.session.get(ConservationStatus, new_status_id)
                    new_status_name = new_status.name if new_status else None

                    # Buscar o crear ActionType
                    action_type = ActionType.find_by_name('conservation_status_changed')
                    if not action_type:
                        action_type = ActionType.create(
                            name='conservation_status_changed',
                            description=f"Cambio de estado de conservación"
                        )

                    # Crear SiteHistory
                    SiteHistory.create(
                        site_id=self.id,
                        user_id=user.id,
                        action_type_id=action_type.id,
                        description=f"'{old_status_name}' → '{new_status_name}'"
                    )

            # ========================================
            # 9. ACTUALIZAR CATEGORÍA
            # ========================================
            if category is not None:
                old_category_id = self.category_id
                old_category_name = self.category_rel.name if self.category_rel else None

                # Resolver categoría
                new_category_id = None
                if isinstance(category, SiteCategory):
                    new_category_id = category.id
                elif isinstance(category, int):
                    new_category_id = category
                else:
                    category_result = SiteCategory.get_or_create(category)
                    new_category_id = category_result.id if hasattr(category_result, 'id') else category_result

                if old_category_id != new_category_id:
                    self.category_id = new_category_id
                    db.session.commit()

                    # Obtener nombre de nueva categoría para el historial
                    new_category = db.session.get(SiteCategory, new_category_id)
                    new_category_name = new_category.name if new_category else None

                    # Buscar o crear ActionType
                    action_type = ActionType.find_by_name('category_changed')
                    if not action_type:
                        action_type = ActionType.create(
                            name='category_changed',
                            description=f"Cambio de categoría"
                        )

                    # Crear SiteHistory
                    SiteHistory.create(
                        site_id=self.id,
                        user_id=user.id,
                        action_type_id=action_type.id,
                        description=f"'{old_category_name}' → '{new_category_name}'"
                    )

            # ========================================
            # 10. ACTUALIZAR TAGS
            # ========================================
            if tag_ids is not None:
                old_tag_ids = sorted([tag.id for tag in self.tags]) if hasattr(self, 'tags') and self.tags else []
                old_tag_names = [tag.name for tag in self.tags] if hasattr(self, 'tags') and self.tags else []
                new_tag_ids = sorted([int(tid) for tid in tag_ids if tid and str(tid).isdigit()])

                if old_tag_ids != new_tag_ids:
                    try:
                        self.sync_tags(new_tag_ids)
                        db.session.commit()

                        # Obtener nombres de nuevos tags para el historial
                        new_tag_names = [tag.name for tag in self.tags] if hasattr(self, 'tags') else []

                        # Buscar o crear ActionType
                        action_type = ActionType.find_by_name('tags_changed')
                        if not action_type:
                            action_type = ActionType.create(
                                name='tags_changed',
                                description=f"Cambio de tags"
                            )

                        # Crear SiteHistory
                        SiteHistory.create(
                            site_id=self.id,
                            user_id=user.id,
                            action_type_id=action_type.id,
                            description=f"[{', '.join(old_tag_names)}] → [{', '.join(new_tag_names)}]"
                        )

                    except Exception as e:
                        db.session.rollback()
                        raise ValueError(f"Error al actualizar tags: {str(e)}")

            return self

        except IntegrityError as e:
            db.session.rollback()
            raise ValueError(f"Error de integridad en la base de datos: {str(e)}")
        except Exception as e:
            db.session.rollback()
            raise ValueError(f"Error al actualizar el sitio: {str(e)}")

    def _format_id_field_change(self, field_name, old_id, new_id):
        """
        Formatea cambios en campos ID para mostrar nombres legibles
        """
        try:
            if field_name == 'city_id':
                old_name = db.session.get(City, old_id).name if old_id else 'N/A'
                new_name = db.session.get(City, new_id).name if new_id else 'N/A'
                return f"ciudad: '{old_name}' → '{new_name}'"

            elif field_name == 'conservation_status_id':
                old_name = db.session.get(ConservationStatus, old_id).name if old_id else 'N/A'
                new_name = db.session.get(ConservationStatus, new_id).name if new_id else 'N/A'
                return f"estado_conservación: '{old_name}' → '{new_name}'"

            elif field_name == 'category_id':
                old_name = db.session.get(SiteCategory, old_id).name if old_id else 'N/A'
                new_name = db.session.get(SiteCategory, new_id).name if new_id else 'N/A'
                return f"categoría: '{old_name}' → '{new_name}'"

            else:
                return f"{field_name}: {old_id} → {new_id}"

        except Exception:
            return f"{field_name}: {old_id} → {new_id}"

    def _get_or_create_action_type(self, action_name: str):
        """
        Obtiene o crea un tipo de acción siguiendo el patrón del modelo ActionType

        Args:
            action_name: Nombre de la acción (ej: 'name_change', 'tags_change')

        Returns:
            ActionType: Instancia del tipo de acción
        """
        from app.database.models.action_type import ActionType

        # Buscar si ya existe
        stmt = select(ActionType).where(ActionType.name == action_name)
        action_type = db.session.execute(stmt).scalar_one_or_none()

        if not action_type:
            # Crear la descripción automáticamente
            field_name = action_name.replace('_change', '').replace('_', ' ').title()
            description = f"Cambio en el campo: {field_name}"

            # Crear nuevo tipo de acción
            action_type = ActionType(
                name=action_name,
                description=description
            )
            db.session.add(action_type)
            db.session.flush()  # Para obtener el ID

        return action_type

    @classmethod
    def find(cls, site_id: int, include_deleted: bool = False, include_stats: bool = True) -> Optional["HistoricSite"]:
        """Busca un sitio histórico por su ID"""
        if not include_stats:
            exec_options = {"include_deleted": True} if include_deleted else {}
            return db.session.get(cls, site_id, execution_options=exec_options)

        from app.database.models.review import Review
        from app.database.models.review_status import ReviewStatus

        accepted_status_id = (
            select(ReviewStatus.id)
            .where(ReviewStatus.name == 'aceptada')
            .scalar_subquery()
        )

        reviews_count_subq = (
            select(func.count(Review.id))
            .where(
                and_(
                    Review.historic_site_id == cls.id,
                    Review.status_id == accepted_status_id
                )
            )
            .correlate(cls)
            .scalar_subquery()
        )

        reviews_avg_subq = (
            select(func.coalesce(func.avg(Review.rating), 0.0))
            .where(
                and_(
                    Review.historic_site_id == cls.id,
                    Review.status_id == accepted_status_id
                )
            )
            .correlate(cls)
            .scalar_subquery()
        )

        stmt = select(cls, reviews_count_subq, reviews_avg_subq).where(cls.id == site_id)

        result = db.session.execute(stmt).first()

        if result:
            site = result[0]
            site._reviews_count = result[1] or 0
            site._reviews_average = float(result[2]) if result[2] else 0.0
            return site
        return None


    @classmethod
    def get_updatable_fields(cls):
        """Retorna los campos que pueden ser actualizados directamente"""
        return [
            'name', 'brief_description', 'full_description',
            'latitude', 'longitude', 'inauguration_year', 'is_visible'
        ]

    @classmethod
    def get_special_fields(cls):
        """Retorna los campos que requieren procesamiento especial"""
        return [
            'tag_ids', 'city', 'province', 'conservation_status', 'category'
        ]

    @classmethod
    def _resolve_city(cls, city, province=None):
        """Resuelve el ID de la ciudad"""
        from app.database.models.city import City
        from app.database.models.province import Province

        if not city:
            raise ValueError("Ciudad es requerida")

        # Si ya es un ID
        if isinstance(city, int):
            city_obj = db.session.get(City, city)
            if not city_obj:
                raise ValueError(f"Ciudad con ID {city} no encontrada")
            return city

        # Si es un nombre de ciudad
        if isinstance(city, str):
            city_name = city.strip()

            # Buscar por nombre
            query = select(City).where(City.name.ilike(f"%{city_name}%"))

            # Si se especifica provincia, filtrar por ella también
            if province:
                if isinstance(province, int):
                    query = query.where(City.province_id == province)
                elif isinstance(province, str):
                    query = query.join(Province).where(Province.name.ilike(f"%{province.strip()}%"))

            cities = db.session.execute(query).scalars().all()

            if not cities:
                # Si no existe, crear la ciudad (y provincia si es necesario)
                return cls._create_city_if_needed(city_name, province)
            elif len(cities) == 1:
                return cities[0].id
            else:
                # Múltiples coincidencias
                city_names = [f"{c.name} ({c.province.name if c.province else 'Sin provincia'})" for c in cities]
                raise ValueError(f"Múltiples ciudades encontradas para '{city_name}': {', '.join(city_names)}")

        raise ValueError(f"Formato de ciudad inválido: {city}")

    @classmethod
    def _create_city_if_needed(cls, city_name: str, province=None):
        """Crea una ciudad (y provincia si es necesario) si no existe"""
        from app.database.models.city import City
        from app.database.models.province import Province

        province_id = None

        if province:
            if isinstance(province, int):
                province_id = province
            elif isinstance(province, str):
                # Buscar o crear provincia
                province_obj = db.session.execute(
                    select(Province).where(Province.name.ilike(f"%{province.strip()}%"))
                ).scalar_one_or_none()

                if not province_obj:
                    # Crear nueva provincia
                    province_obj = Province(name=province.strip())
                    db.session.add(province_obj)
                    db.session.flush()

                province_id = province_obj.id

        # Crear nueva ciudad
        city_obj = City(
            name=city_name,
            province_id=province_id
        )
        db.session.add(city_obj)
        db.session.flush()

        return city_obj.id

    @classmethod
    def _resolve_conservation_status(cls, conservation_status):
        """Resuelve el ID del estado de conservación"""
        from app.database.models.conservation_status import ConservationStatus

        if not conservation_status:
            raise ValueError("Estado de conservación es requerido")

        # Si ya es un ID
        if isinstance(conservation_status, int):
            status = db.session.get(ConservationStatus, conservation_status)
            if not status:
                raise ValueError(f"Estado de conservación con ID {conservation_status} no encontrado")
            return conservation_status

        # Si es un nombre
        if isinstance(conservation_status, str):
            status = db.session.execute(
                select(ConservationStatus).where(
                    ConservationStatus.name.ilike(f"%{conservation_status.strip()}%")
                )
            ).scalar_one_or_none()

            if not status:
                raise ValueError(f"Estado de conservación '{conservation_status}' no encontrado")

            return status.id

        raise ValueError(f"Formato de estado de conservación inválido: {conservation_status}")

    @classmethod
    def _resolve_category(cls, category):
        """Resuelve el ID de la categoría"""
        from app.database.models.site_category import SiteCategory

        if not category:
            raise ValueError("Categoría es requerida")

        # Si ya es un ID
        if isinstance(category, int):
            cat = db.session.get(SiteCategory, category)
            if not cat:
                raise ValueError(f"Categoría con ID {category} no encontrada")
            return category

        # Si es un nombre
        if isinstance(category, str):
            cat = db.session.execute(
                select(SiteCategory).where(
                    SiteCategory.name.ilike(f"%{category.strip()}%")
                )
            ).scalar_one_or_none()

            if not cat:
                raise ValueError(f"Categoría '{category}' no encontrada")

            return cat.id

        raise ValueError(f"Formato de categoría inválido: {category}")

    @classmethod
    def get_sites_with_creators(cls, **filters):
        """Obtiene sitios con información del creador en una sola consulta"""
        from app.database.models.action_type import ActionType

        stmt = (
            select(cls, User.id.label('creator_id'), User.first_name, User.last_name, User.email)
            .join(SiteHistory, cls.id == SiteHistory.site_id)
            .join(ActionType, SiteHistory.action_type_id == ActionType.id)
            .join(User, SiteHistory.user_id == User.id)
            .where(ActionType.name == 'create')  # ✅ Usar 'create'
        )

        # Aplicar filtros si se proporcionan
        if 'is_visible' in filters and filters['is_visible'] is not None:
            stmt = stmt.where(cls.is_visible == filters['is_visible'])

        if 'category_id' in filters and filters['category_id']:
            stmt = stmt.where(cls.category_id == filters['category_id'])

        if 'conservation_status_id' in filters and filters['conservation_status_id']:
            stmt = stmt.where(cls.conservation_status_id == filters['conservation_status_id'])

        stmt = stmt.order_by(cls.created_at.desc())

        result = db.session.execute(stmt).all()

        # Procesamos los resultados para agregar la info del creador en cache
        sites = []
        for row in result:
            site = row[0]
            # Creamos un objeto User ligero para el cache
            creator = User()
            creator.id = row.creator_id
            creator.first_name = row.first_name
            creator.last_name = row.last_name
            creator.email = row.email

            # Guardamos en cache para evitar consultas adicionales
            site._created_by_cache = creator
            sites.append(site)

        return sites

    def add_tag(self, tag):
        """Añade un tag al sitio si no lo tiene ya"""
        if tag not in self.tags:
            self.tags.append(tag)

    def remove_tag(self, tag):
        """Remueve un tag del sitio"""
        if tag in self.tags:
            self.tags.remove(tag)

    def sync_tags(self, tag_ids):
        from app.database.models.tag import Tag
        from sqlalchemy import select

        self.tags.clear()

        if tag_ids:
            valid_tag_ids = [int(tag_id) for tag_id in tag_ids if tag_id and str(tag_id).isdigit()]

            if valid_tag_ids:
                # Usar select() en lugar de Tag.query
                tags = db.session.execute(
                    select(Tag).where(Tag.id.in_(valid_tag_ids))
                ).scalars().all()

                for tag in tags:
                    self.tags.append(tag)

        db.session.flush()

    def log_modification(self, user, action_type_id: int, description: str = None):
        """Registra una modificación en el historial"""
        from app.database.models.site_history import SiteHistory
        from app.database.models.user import User
        history_entry = SiteHistory(
            site_id=self.id,
            user_id=user.id if isinstance(user, User) else user,
            action_type_id=action_type_id,
            description=description
        )
        db.session.add(history_entry)

        # ✅ Limpiar cache después de agregar nueva entrada
        self._clear_cache()

    def soft_delete(self, user):
        """Marca como borrado"""

        from app.database.models.user import User
        if isinstance(user, User):
            user_id = user.id
        elif isinstance(user, int):
            u = User.find_by_id(user)
            if not u:
                raise ValueError(f"Usuario con ID {user} no encontrado")
            user_id = u.id
        else:
            raise ValueError("El usuario debe ser una instancia de User o un ID entero")

        from app.database.models.action_type import ActionType
        action_type = ActionType.find_by_name('delete')
        action_type: ActionType
        self.log_modification(
            user=user_id,
            action_type_id=action_type.id,
            description=f"Registro marcado como eliminado"
        )
        self.deleted = True
        db.session.commit()

    def restore(self, user):
        """Restaura el registro"""

        from app.database.models.user import User
        if isinstance(user, User):
            user_id = user.id
        elif isinstance(user, int):
            u = User.find_by_id(user)
            if not u:
                raise ValueError(f"Usuario con ID {user} no encontrado")
            user_id = u.id
        else:
            raise ValueError("El usuario debe ser una instancia de User o un ID entero")

        from app.database.models.action_type import ActionType
        action_type = ActionType.find_by_name('restore')
        action_type: ActionType
        self.log_modification(
            user=user_id,
            action_type_id=action_type.id,
            description=f"Registro marcado como restaurado"
        )

        self.deleted = False
        db.session.commit()

    def _clear_cache(self):
        """✅ NUEVO: Limpia el cache de propiedades calculadas"""
        for attr in ['_created_by_cache', '_last_modified_by_cache', '_last_modified_at_cache']:
            if hasattr(self, attr):
                delattr(self, attr)

    def set_conservation_status_by_name(self, status_name: str):
        """Establece el estado de conservación por nombre"""
        from app.database.models.conservation_status import ConservationStatus
        status = db.session.execute(
            select(ConservationStatus).where(ConservationStatus.name == status_name)
        ).scalar_one_or_none()

        if status:
            self.conservation_status_id = status.id
        else:
            raise ValueError(f"Estado de conservación no encontrado: {status_name}")

    def set_category_by_name(self, category_name: str):
        """Establece la categoría por nombre"""
        from app.database.models.site_category import SiteCategory
        category = db.session.execute(
            select(SiteCategory).where(SiteCategory.name == category_name)
        ).scalar_one_or_none()

        if category:
            self.category_id = category.id
        else:
            raise ValueError(f"Categoría no encontrada: {category_name}")

    @classmethod
    def search_sites(cls, latitude: float = None, longitude: float = None, radius_km: float = None,
                     text: str = None, city: str = None, province_id: int = None,
                     tags: list = None, conservation_status_id: int = None,
                     category_id: int = None, date_from: datetime = None,
                     date_to: datetime = None, is_visible: bool = None,
                     page: int = 1, per_page: int = 25,
                     order_by: str = 'created_at', order_direction: str = 'desc', force_limit: bool = True,
                     include_deleted: bool = False, favorites_by_user_id: int = None):
        """
        Búsqueda avanzada de sitios históricos con filtro opcional de proximidad.
        """
        import math
        from app.database.models.city import City
        from geoalchemy2 import functions as geo_func
        from geoalchemy2.types import Geography

        # Preparar execution_options
        exec_options = {"include_deleted": True} if include_deleted else {}

        stmt = select(cls)
        conditions = []

        # Flags para joins
        city_joined = False
        favorites_joined = False

        # Filtro de proximidad con radio circular
        if latitude is not None and longitude is not None and radius_km is not None:
            center_point = func.ST_GeomFromText(f'POINT({longitude} {latitude})', 4326)
            distance_meters = geo_func.ST_Distance(
                geo_func.ST_Transform(cls.location, 4326).cast(Geography),
                center_point.cast(Geography)
            )
            radius_meters = radius_km * 1000
            conditions.append(distance_meters <= radius_meters)

        if text:
            text_filter = f'%{text.strip()}%'
            conditions.append(
                or_(
                    cls.name.ilike(text_filter),
                    cls.brief_description.ilike(text_filter)
                )
            )

        if city:
            stmt = stmt.join(City, cls.city_id == City.id)
            city_joined = True
            conditions.append(City.name.ilike(f'%{city.strip()}%'))

        if province_id:
            if not city_joined:
                stmt = stmt.join(City, cls.city_id == City.id)
                city_joined = True
            conditions.append(City.province_id == province_id)

        if conservation_status_id:
            conditions.append(cls.conservation_status_id == conservation_status_id)

        if category_id:
            conditions.append(cls.category_id == category_id)

        if is_visible is not None:
            conditions.append(cls.is_visible == is_visible)

        if date_from:
            conditions.append(cls.created_at >= date_from)

        if date_to:
            from datetime import timedelta
            date_to_end = date_to + timedelta(days=1)
            conditions.append(cls.created_at < date_to_end)

        if favorites_by_user_id:
            from app.database.models.favorite import Favorite
            stmt = stmt.join(Favorite, cls.id == Favorite.historic_site_id)
            favorites_joined = True
            conditions.append(Favorite.public_user_id == favorites_by_user_id)

        if tags:
            from app.database.models.tag import Tag
            if all(isinstance(t, int) for t in tags):
                stmt = stmt.join(cls.tags).where(Tag.id.in_(tags))
            elif all(isinstance(t, str) for t in tags):
                stmt = stmt.join(cls.tags).where(Tag.name.in_(tags))

        if conditions:
            stmt = stmt.where(and_(*conditions))

        stmt = stmt.distinct()

        if order_by == 'reviews_average':
            # Crear subquery para calcular el promedio de reviews aceptadas
            from app.database.models.review_status import ReviewStatus

            accepted_status_id = (
                select(ReviewStatus.id)
                .where(ReviewStatus.name == 'aceptada')
                .scalar_subquery()
            )

            reviews_avg_subq = (
                select(
                    Review.historic_site_id,
                    func.coalesce(func.avg(Review.rating), 0.0).label('avg_rating')
                )
                .where(Review.status_id == accepted_status_id)
                .group_by(Review.historic_site_id)
                .subquery()
            )

            # Join con la subquery de promedios
            stmt = stmt.outerjoin(reviews_avg_subq, cls.id == reviews_avg_subq.c.historic_site_id)

            # Ordenar por el promedio calculado
            order_column = func.coalesce(reviews_avg_subq.c.avg_rating, 0.0)

        elif order_by == 'city':
            if not city_joined:
                stmt = stmt.join(City, cls.city_id == City.id)
                city_joined = True
            order_column = City.name
        else:
            order_column = getattr(cls, order_by, cls.created_at)

        if order_direction.lower() == 'asc':
            stmt = stmt.order_by(order_column.asc())
        else:
            stmt = stmt.order_by(order_column.desc())

        # Agregar ordenamiento secundario por fecha de creación para estabilidad
        if order_by != 'created_at':
            stmt = stmt.order_by(cls.created_at.desc())

        if force_limit:
            per_page = min(per_page, 25)

        count_stmt = select(func.count(func.distinct(cls.id)))
        count_city_joined = False
        count_favorites_joined = False

        if latitude is not None and longitude is not None and radius_km is not None:
            count_stmt = count_stmt.select_from(cls)
            center_point = func.ST_GeomFromText(f'POINT({longitude} {latitude})', 4326)
            distance_meters = geo_func.ST_Distance(
                geo_func.ST_Transform(cls.location, 4326).cast(Geography),
                center_point.cast(Geography)
            )
            radius_meters = radius_km * 1000
            count_stmt = count_stmt.where(distance_meters <= radius_meters)

        if city or province_id or order_by == 'city':
            if not hasattr(count_stmt, 'select_from') or count_stmt.froms == ():
                count_stmt = count_stmt.select_from(cls)
            count_stmt = count_stmt.join(City, cls.city_id == City.id)
            count_city_joined = True

        if favorites_by_user_id:
            from app.database.models.favorite import Favorite
            if not count_favorites_joined:
                count_stmt = count_stmt.join(Favorite, cls.id == Favorite.historic_site_id)
                count_favorites_joined = True

        if tags:
            from app.database.models.tag import Tag
            count_stmt = count_stmt.join(cls.tags)
            if all(isinstance(t, int) for t in tags):
                count_stmt = count_stmt.where(Tag.id.in_(tags))
            elif all(isinstance(t, str) for t in tags):
                count_stmt = count_stmt.where(Tag.name.in_(tags))

        if conditions:
            count_stmt = count_stmt.where(and_(*conditions))

        # Ejecutar count
        total = db.session.execute(count_stmt, execution_options=exec_options).scalar()

        # Calcular offset
        offset = (page - 1) * per_page

        # Ejecutar query principal
        stmt = stmt.limit(per_page).offset(offset)
        items = db.session.execute(stmt, execution_options=exec_options).unique().scalars().all()

        class SimplePagination:
            def __init__(self, items, page, per_page, total):
                self.items = items
                self.page = page
                self.per_page = per_page
                self.total = total
                self.pages = math.ceil(total / per_page) if per_page > 0 else 0
                self.has_prev = page > 1
                self.has_next = page < self.pages
                self.prev_num = page - 1 if self.has_prev else None
                self.next_num = page + 1 if self.has_next else None
                self.first = (page - 1) * per_page + 1 if total > 0 else 0
                self.last = min(page * per_page, total)

            def iter_pages(self, left_edge=2, left_current=2, right_current=3, right_edge=2):
                last = 0
                for num in range(1, self.pages + 1):
                    if (num <= left_edge or
                            (num >= self.page - left_current and num <= self.page + right_current) or
                            num > self.pages - right_edge):
                        if last + 1 != num:
                            yield None
                        yield num
                        last = num

        return SimplePagination(items, page, per_page, total)

    @classmethod
    def get_sites_by_conservation_status_id(cls, status_id: int):
        """Obtiene sitios por ID de estado de conservación"""
        stmt = select(cls).where(cls.conservation_status_id == status_id).order_by(cls.name.asc())
        return db.session.execute(stmt).scalars().all()

    @classmethod
    def get_sites_by_category_id(cls, category_id: int):
        """Obtiene sitios por ID de categoría"""
        stmt = select(cls).where(cls.category_id == category_id).order_by(cls.name.asc())
        return db.session.execute(stmt).scalars().all()

    @classmethod
    def count_by_conservation_status(cls):
        """Cuenta sitios por estado de conservación"""
        from app.database.models.conservation_status import ConservationStatus

        stmt = (
            select(ConservationStatus.name, db.func.count(cls.id))
            .join(ConservationStatus, cls.conservation_status_id == ConservationStatus.id)
            .group_by(ConservationStatus.id, ConservationStatus.name)
        )

        result = {}
        for name, count in db.session.execute(stmt):
            result[name] = count

        return result

    @classmethod
    def count_by_category(cls):
        """Cuenta sitios por categoría"""
        from app.database.models.site_category import SiteCategory

        stmt = (
            select(SiteCategory.name, db.func.count(cls.id))
            .join(SiteCategory, cls.category_id == SiteCategory.id)
            .group_by(SiteCategory.id, SiteCategory.name)
        )

        result = {}
        for name, count in db.session.execute(stmt):
            result[name] = count

        return result

    @classmethod
    def get_visible_sites(cls, limit: int = None):
        """Obtiene sitios visibles"""
        stmt = select(cls).where(cls.is_visible == True).order_by(cls.created_at.desc())
        if limit:
            stmt = stmt.limit(limit)
        return db.session.execute(stmt).scalars().all()

    @classmethod
    def get_sites_by_province(cls, province: str):
        """Obtiene sitios por provincia"""
        stmt = select(cls).where(cls.province.ilike(f'%{province.strip()}%')).order_by(cls.name.asc())
        return db.session.execute(stmt).scalars().all()

    @classmethod
    def get_sites_by_city(cls, city: str):
        """Obtiene sitios por ciudad"""
        stmt = select(cls).where(cls.city.ilike(f'%{city.strip()}%')).order_by(cls.name.asc())
        return db.session.execute(stmt).scalars().all()

    @classmethod
    def get_sites_in_radius(cls, latitude: float, longitude: float, radius_km: float):
        """
        Obtiene sitios dentro de un radio circular usando cálculo de distancia espacial.

        Args:
            latitude: Latitud del centro
            longitude: Longitud del centro
            radius_km: Radio en kilómetros

        Returns:
            Query filtrado por distancia (sin ejecutar)
        """
        from geoalchemy2 import functions as geo_func

        # Crear punto central
        center_point = func.ST_GeomFromText(f'POINT({longitude} {latitude})', 4326)

        # Calcular distancia en metros (ST_Distance en geography devuelve metros)
        # Convertir location a geography para cálculo preciso de distancia
        distance_meters = geo_func.ST_Distance(
            geo_func.ST_Transform(cls.location, 4326).cast(Geography),
            center_point.cast(Geography)
        )

        # Filtrar por radio (convertir km a metros)
        radius_meters = radius_km * 1000

        return distance_meters <= radius_meters

    @classmethod
    def get_recent_sites(cls, days: int = 30, is_visible: bool = True):
        """Obtiene sitios creados recientemente"""
        from datetime import timedelta
        cutoff_date = datetime.now(timezone.utc) - timedelta(days=days)

        conditions = [cls.created_at >= cutoff_date]
        if is_visible is not None:
            conditions.append(cls.is_visible == is_visible)

        stmt = select(cls).where(and_(*conditions)).order_by(cls.created_at.desc())
        return db.session.execute(stmt).scalars().all()

    @classmethod
    def count_by_visibility(cls):
        """Cuenta sitios por visibilidad"""
        visible_stmt = select(db.func.count(cls.id)).where(cls.is_visible == True)
        hidden_stmt = select(db.func.count(cls.id)).where(cls.is_visible == False)

        visible_count = db.session.execute(visible_stmt).scalar()
        hidden_count = db.session.execute(hidden_stmt).scalar()

        return {
            'visible': visible_count,
            'hidden': hidden_count,
            'total': visible_count + hidden_count
        }

    def delete(self):
        """Elimina el sitio de la base de datos"""
        self.deleted = True
        db.session.commit()

    def toggle_visible(self):
        """Alterna el estado de visibilidad del sitio"""
        self.is_visible = not self.is_visible
        db.session.commit()
        return self.is_visible

    def to_dict(self, include_relations: bool = False) -> dict:
        """Convierte el sitio a diccionario"""
        data = {
            'id': self.id,
            'name': self.name,
            'brief_description': self.brief_description,
            'full_description': self.full_description,
            'city': self.city,
            'province': self.province,
            'latitude': self.latitude,  # ✅ Usa la property
            'longitude': self.longitude,  # ✅ Usa la property
            'conservation_status_id': self.conservation_status_id,
            'conservation_status': self.conservation_status,
            'category_id': self.category_id,
            'category': self.category,
            'inauguration_year': self.inauguration_year,
            'is_visible': self.is_visible,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
            'cover': next(img.to_dict() for img in self.images if img.is_cover) if self.images else None,
            'images': [img.to_dict() for img in self.images if img.is_cover == False],
        }

        if include_relations:
            data['tags'] = [tag.name for tag in self.tags]
            data['created_by'] = self.created_by.get_full_name() if self.created_by else None
            data['last_modified_by'] = self.last_modified_by.get_full_name() if self.last_modified_by else None
            data['last_modified_at'] = self.last_modified_at.isoformat() if self.last_modified_at else None

            # limit to 3 rewiews for brevity
            data['reviews'] = [review.to_dict() for review in self.get_latest_reviews(limit=3)]

            data['conservation_status_full'] = {
                'id': self.conservation_status_rel.id,
                'name': self.conservation_status_rel.name
            } if self.conservation_status_rel else None

            data['category_full'] = {
                'id': self.category_rel.id,
                'name': self.category_rel.name
            } if self.category_rel else None

        return data

    # Métodos de la segunda etapa, los pongo acá abajo
    # para separar un poco y saber que esto es lo nuevo.
    # Se supone que lo de atrás, no debería romperse nada.
    def get_reviews_paginated(self, page: int = 1, per_page: int = 20,
                              status: str = 'aceptada'):
        """Obtiene reviews paginadas sin cargar todas en memoria"""
        from app.database.models.review_status import ReviewStatus
        from app.database.models.review import Review

        query = self.reviews

        # Filtrar por estado
        if status:
            review_status = ReviewStatus.find_by_name(status)
            if review_status:
                query = query.filter(Review.status_id == review_status.id)

        # Contar (eficiente, no carga datos)
        total = query.count()
        total_pages = max(1, (total + per_page - 1) // per_page)

        # Paginar y ordenar
        offset = (page - 1) * per_page
        reviews = (query
                   .order_by(Review.created_at.desc())
                   .limit(per_page)
                   .offset(offset)
                   .all())

        return {
            'data': reviews,
            'page': page,
            'per_page': per_page,
            'total': total,
            'total_pages': total_pages,
            'has_next': page < total_pages,
            'has_prev': page > 1
        }


    def get_reviews_average(self) -> float | None:
        """
        Calcula el promedio de calificaciones de las reseñas aceptadas
        Returns None si no hay reseñas aceptadas
        """
        from app.database.models.review_status import ReviewStatus
        from app.database.models.review import Review

        accepted_status = ReviewStatus.find_by_name('aceptada')
        if not accepted_status:
            return None

        stmt = select(func.avg(Review.rating)).where(
            and_(
                Review.historic_site_id == self.id,
                Review.status_id == accepted_status.id
            )
        )
        result = db.session.execute(stmt).scalar()
        return float(result) if result is not None else None

    def get_reviews_count(self) -> int:
        """
        Retorna el total de reseñas aceptadas
        """
        from app.database.models.review_status import ReviewStatus
        from app.database.models.review import Review

        accepted_status = ReviewStatus.find_by_name('aceptada')
        if not accepted_status:
            return 0

        stmt = select(func.count(Review.id)).where(
            and_(
                Review.historic_site_id == self.id,
                Review.status_id == accepted_status.id
            )
        )
        return db.session.execute(stmt).scalar() or 0

    def get_accepted_reviews_count(self) -> int:
        """Cuenta solo reviews aceptadas sin cargarlas"""
        from app.database.models.review_status import ReviewStatus
        from app.database.models.review import Review

        accepted_status = ReviewStatus.find_by_name('aceptada')
        if not accepted_status:
            return 0

        return self.reviews.filter(Review.status_id == accepted_status.id).count()

    def get_latest_reviews(self, limit: int = 5, status: str = 'aceptada'):
        """Obtiene las últimas N reviews sin cargar todas"""
        from app.database.models.review_status import ReviewStatus
        from app.database.models.review import Review

        query = self.reviews

        if status:
            review_status = ReviewStatus.find_by_name(status)
            if review_status:
                query = query.filter(Review.status_id == review_status.id)

        return query.order_by(Review.created_at.desc()).limit(limit).all()

    def get_accepted_reviews(self):
        """
        Obtiene todas las reseñas aceptadas del sitio
        """
        from app.database.models.review_status import ReviewStatus
        from app.database.models.review import Review

        accepted_status = ReviewStatus.find_by_name('aceptada')
        if not accepted_status:
            return []

        stmt = select(Review).where(
            and_(
                Review.historic_site_id == self.id,
                Review.status_id == accepted_status.id
            )
        ).order_by(Review.created_at.desc())

        return db.session.execute(stmt).scalars().all()

    def get_cover_image(self):
        """
        Obtiene la imagen de portada del sitio
        """
        from app.database.models.site_image import SiteImage
        return SiteImage.get_cover_image(self.id)

    def get_images_count(self) -> int:
        """
        Retorna el total de imágenes del sitio
        """
        from app.database.models.site_image import SiteImage
        return SiteImage.count_by_site(self.id)

    def can_add_image(self) -> bool:
        """
        Verifica si se puede agregar una imagen más al sitio (máximo 10)
        """
        return self.get_images_count() < 10

    # Métodos de favoritos
    def get_favorites(self, page: int = 1, per_page: int = 25):
        """Obtiene todos los usuarios que tienen este sitio como favorito (paginado)"""
        from app.database.models.favorite import Favorite
        return Favorite.get_site_favorites(self.id, page, per_page)

    def get_favorites_count(self) -> int:
        """Retorna cuántos usuarios tienen este sitio como favorito"""
        from app.database.models.favorite import Favorite
        return Favorite.count_site_favorites(self.id)

    def is_favorited_by(self, public_user_id: int) -> bool:
        """Verifica si un usuario tiene este sitio como favorito"""
        from app.database.models.favorite import Favorite
        return Favorite.find_favorite(public_user_id, self.id) is not None

    def __repr__(self) -> str:
        return f'<HistoricSite {self.name}>'