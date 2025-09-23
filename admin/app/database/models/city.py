from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Integer, DateTime, ForeignKey, select, and_
from typing import TYPE_CHECKING, Union

from admin.app.database.database import db, Base

if TYPE_CHECKING:
    from admin.app.database.models.province import Province
    from admin.app.database.models.historic_site import HistoricSite

class City(Base):
    """Modelo de Ciudad"""
    __tablename__ = 'cities'

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(100), index=True)
    province_id: Mapped[int] = mapped_column(Integer, ForeignKey('provinces.id'), index=True)

    # Relaciones
    province: Mapped["Province"] = relationship(
        "Province",
        back_populates="cities"
    )

    historic_sites: Mapped[list["HistoricSite"]] = relationship(
        "HistoricSite",
        back_populates="city_rel"
    )

    def __init__(self, name: str, province_id: int):
        self.name = name.strip()
        self.province_id = province_id

    @classmethod
    def create(cls, name: str, province_id: int):
        """Crea una nueva ciudad"""
        city = cls(name=name, province_id=province_id)
        db.session.add(city)
        db.session.flush()

        return city

    @classmethod
    def find(cls, id):
        """Busca una ciudad por su ID"""
        stmt = select(cls).where(cls.id == id)
        return db.session.execute(stmt).scalar_one_or_none()

    @classmethod
    def get_or_create(cls, name: str, province: Union["Province", int, str]):
        """Busca una ciudad por su nombre y provincia (objeto, id o nombre), si no existe la crea"""
        from admin.app.database.models.province import Province
        province_id = None

        if isinstance(province, Province):
            province_id = province.id
        elif isinstance(province, int):
            province_id = province
        elif isinstance(province, str):
            from admin.app.database.models.province import Province
            province_id = Province.get_or_create(name=province).id

        stmt = select(cls).where(
            and_(
                # el nombre a buscar debe coincidir exactamente
                cls.name == name.strip(),
                cls.province_id == province_id
            )
        )

        city = db.session.execute(stmt).scalar_one_or_none()
        if not city:
            city = cls.create(name=name, province_id=province_id)

        return city

    @classmethod
    def get_by_province(cls, province_id: int):
        """Obtiene todas las ciudades de una provincia"""
        stmt = select(cls).where(cls.province_id == province_id).order_by(cls.name.asc())
        return db.session.execute(stmt).scalars().all()

    def get_full_name(self) -> str:
        """Retorna el nombre completo: "Ciudad, Provincia" """
        return f"{self.name}, {self.province.name}" if self.province else self.name

    def to_dict(self, include_province: bool = False) -> dict:
        """Convierte la ciudad a diccionario"""
        data = {
            'id': self.id,
            'name': self.name,
            'full_name': self.get_full_name(),
            'province': self.province.to_dict()
        }

        return data

    def __repr__(self) -> str:
        province_name = self.province.name if self.province else "Unknown"
        return f'<City {self.name}, {province_name}>'
