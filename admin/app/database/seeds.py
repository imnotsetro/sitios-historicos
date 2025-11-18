from app.database.database import db
from sqlalchemy import select
from datetime import datetime, timezone, timedelta
import random


def create_initial_data():
    """Crea datos iniciales del sistema"""

    try:
        from app.database.models.user import User
        from app.database.models.permission import Permission
        from app.database.models.role import Role
        from app.database.models.feature_flag import FeatureFlag
        from app.database.models.conservation_status import ConservationStatus
        from app.database.models.site_category import SiteCategory
        from app.database.models.action_type import ActionType

        print("📄 Iniciando creación de datos iniciales...")

        # ============================================================================
        # 1. CREAR ESTADOS DE CONSERVACIÓN
        # ============================================================================
        print("Creando estados de conservación...")

        conservation_statuses_data = [
            {'name': 'Bueno'},
            {'name': 'Regular'},
            {'name': 'Malo'}
        ]

        conservation_statuses = {}
        for status_data in conservation_statuses_data:
            stmt = select(ConservationStatus).where(ConservationStatus.name == status_data['name'])
            existing_status = db.session.execute(stmt).scalar_one_or_none()

            if not existing_status:
                status = ConservationStatus(**status_data)
                db.session.add(status)
                conservation_statuses[status_data['name']] = status
                print(f"  Estado de conservación creado: {status_data['name']}")
            else:
                conservation_statuses[status_data['name']] = existing_status
                print(f"  Estado de conservación ya existe: {status_data['name']}")

        db.session.flush()

        # ============================================================================
        # 2. CREAR CATEGORÍAS DE SITIOS
        # ============================================================================
        print("Creando categorías de sitios...")

        site_categories_data = [
            {'name': 'Arquitectura'},
            {'name': 'Infraestructura'},
            {'name': 'Sitio arqueológico'},
            {'name': 'Monumento'},
            {'name': 'Sitio cultural'},
            {'name': 'Sitio religioso'}
        ]

        site_categories = {}
        for category_data in site_categories_data:
            stmt = select(SiteCategory).where(SiteCategory.name == category_data['name'])
            existing_category = db.session.execute(stmt).scalar_one_or_none()

            if not existing_category:
                category = SiteCategory(**category_data)
                db.session.add(category)
                site_categories[category_data['name']] = category
                print(f"  Categoría creada: {category_data['name']}")
            else:
                site_categories[category_data['name']] = existing_category
                print(f"  Categoría ya existe: {category_data['name']}")

        db.session.flush()

        # ============================================================================
        # 3. CREAR TIPOS DE ACCIONES
        # ============================================================================
        print("Creando tipos de acciones...")

        action_types_data = [
            {'name': 'create', 'description': 'Creación de un nuevo sitio histórico'},
            {'name': 'edit', 'description': 'Modificación de datos de un sitio histórico'},
            {'name': 'delete', 'description': 'Eliminación de un sitio histórico'},
            {'name': 'restore','description': 'Restauración de un sitio histórico'},
            {'name': 'status_change', 'description': 'Cambio en el estado de conservación'},
            {'name': 'tags_change', 'description': 'Modificación de las etiquetas asociadas'},
            {'name': 'images_change', 'description': 'Modificación de las imágenes del sitio'},
            {'name': 'visibility_change', 'description': 'Cambio en la visibilidad pública del sitio'}
        ]

        action_types = {}
        for action_data in action_types_data:
            stmt = select(ActionType).where(ActionType.name == action_data['name'])
            existing_action = db.session.execute(stmt).scalar_one_or_none()

            if not existing_action:
                action_type = ActionType(**action_data)
                db.session.add(action_type)
                action_types[action_data['name']] = action_type
                print(f"  Tipo de acción creado: {action_data['name']}")
            else:
                action_types[action_data['name']] = existing_action
                print(f"  Tipo de acción ya existe: {action_data['name']}")

        db.session.flush()

        # ============================================================================
        # 4. CREAR PERMISOS
        # ============================================================================
        print("\n📋 Creando permisos...")

        permissions_data = [
            # Usuarios
            ('user_index', 'Listar usuarios'),
            ('user_show', 'Ver detalle de usuario'),
            ('user_create', 'Crear usuario'),
            ('user_update', 'Actualizar usuario'),
            ('user_destroy', 'Eliminar usuario'),
            ('user_block', 'Bloquear Usuario'),
            ('user_unblock', 'Desbloquear Usuario'),

            # Sitios históricos
            ('historic_site_index', 'Listar sitios históricos'),
            ('historic_site_show', 'Ver detalle de sitio histórico'),
            ('historic_site_create', 'Crear sitio histórico'),
            ('historic_site_update', 'Actualizar sitio histórico'),
            ('historic_site_delete', 'Eliminar sitio histórico'),
            ('historic_site_restore', 'Restaurar un sitio historico eliminado'),
            ('historic_site_export', 'Exportar sitios históricos'),
            ('historic_site_history_index', 'Ver historial de sitios históricos'),
            ('historic_site_validate', 'Ver los sitios históricos pendientes de validación'),
            ('historic_site_approve', 'Aprobar validacion de sitio histórico'),
            ('historic_site_reject', 'Rechazar validacion de sitio histórico'),

            # Moderación de comentarios
            ('review_index', 'Listar reseñas de sitios históricos'),
            ('review_accept', 'Aceptar reseñas de sitios históricos'),
            ('review_delete', 'Eliminar reseñas de sitios históricos'),
            ('review_reject', 'Rechazar reseñas de sitios históricos'),
            ('review_show', 'Ver detalle de reseña de sitio histórico'),

            # Tags
            ('tag_index', 'Listar tags'),
            ('tag_create', 'Crear tag'),
            ('tag_update', 'Actualizar tag'),
            ('tag_delete', 'Eliminar tag'),

            # Feature flags
            ('feature_flag_index', 'Ver feature flags'),
            ('feature_flag_update', 'Modificar feature flags'),

            # Historial
            ('site_history_index', 'Ver historial de sitios'),
        ]

        permissions = {}
        for permission_name, description in permissions_data:
            stmt = select(Permission).where(Permission.name == permission_name)
            existing_permission = db.session.execute(stmt).scalar_one_or_none()

            if not existing_permission:
                permission = Permission(name=permission_name, description=description)
                db.session.add(permission)
                permissions[permission_name] = permission
                print(f"  ✅ Permiso creado: {permission_name}")
            else:
                permissions[permission_name] = existing_permission
                print(f"  ⭐ Permiso ya existe: {permission_name}")

        db.session.flush()

        # ============================================================================
        # 5. CREAR ROLES
        # ============================================================================
        print("\n👤 Creando roles...")

        roles_data = [
            ('Moderador', 'Moderador con permisos limitados para gestionar contenido'),
            ('Editor', 'Editor con permisos para gestionar sitios y tags'),
            ('Administrador', 'Administrador con permisos completos excepto feature flags'),
        ]

        roles = {}
        for role_name, description in roles_data:
            stmt = select(Role).where(Role.name == role_name)
            existing_role = db.session.execute(stmt).scalar_one_or_none()

            if not existing_role:
                role = Role(name=role_name, description=description)
                db.session.add(role)
                roles[role_name] = role
                print(f"  ✅ Rol creado: {role_name}")
            else:
                roles[role_name] = existing_role
                print(f"  ⭐ Rol ya existe: {role_name}")

        db.session.flush()

        # ============================================================================
        # 6. ASIGNAR PERMISOS A ROLES
        # ============================================================================
        print("\n🔗 Asignando permisos a roles...")

        role_permissions_mapping = {
            'Moderador': [
                'historic_site_index', 'historic_site_show',
                'review_moderate'
            ],
            'Editor': [
                'historic_site_index', 'historic_site_show', 'historic_site_create',
                'historic_site_update', 'historic_site_validate', 'historic_site_approve',
                'historic_site_reject', 'tag_index', 'tag_create', 'tag_update',
                'tag_delete', 'historic_site_history_index',
                'review_index', 'review_accept', 'review_delete', 'review_reject', 'review_show'
            ],
            'Administrador': [
                'user_index', 'user_show', 'user_create', 'user_update', 'user_destroy', 'user_block', 'user_unblock',
                'historic_site_index', 'historic_site_show', 'historic_site_create',
                'historic_site_update', 'historic_site_delete', 'historic_site_restore', 'historic_site_export',
                'tag_index', 'tag_create', 'tag_update', 'tag_delete',
                'historic_site_history_index', 'historic_site_validate',
                'historic_site_approve', 'historic_site_reject',
                'review_index', 'review_accept', 'review_delete', 'review_reject', 'review_show'
            ]
        }

        for role_name, permission_names in role_permissions_mapping.items():
            role = roles[role_name]
            for permission_name in permission_names:
                if permission_name in permissions:
                    permission = permissions[permission_name]
                    if permission not in role.permissions:
                        role.add_permission(permission)
                        print(f"  ✅ {role_name} -> {permission_name}")
                    else:
                        print(f"  ⭐ {role_name} ya tiene -> {permission_name}")

        # ============================================================================
        # 7. CREAR FEATURE FLAGS
        # ============================================================================
        print("\n🚩 Creando feature flags...")

        feature_flags_data = [
            ('admin_maintenance_mode', 'Modo mantenimiento administración',
             'Deshabilita temporalmente el sitio de administración'),
            ('portal_maintenance_mode', 'Modo mantenimiento portal',
             'Deshabilita temporalmente el portal público'),
            ('reviews_enabled', 'Permitir nuevas reseñas',
             'Habilita/deshabilita creación y visualización de reseñas'),
        ]

        for name, title, description in feature_flags_data:
            existing_flag = db.session.execute(
                select(FeatureFlag).where(FeatureFlag.name == name)
            ).scalar_one_or_none()

            if not existing_flag:
                flag = FeatureFlag(name=name, title=title, description=description)
                db.session.add(flag)
                print(f"  Feature flag creado: {name}")
            else:
                print(f"  Feature flag ya existe: {name}")

        # ============================================================================
        # 8. CREAR USUARIOS CON CONTRASEÑAS SEGURAS
        # ============================================================================
        print("\n👥 Creando usuarios...")

        # Usuario System Admin
        stmt = select(User).where(User.email == 'system@admin.com')
        if not db.session.execute(stmt).scalar_one_or_none():
            admin_role = roles['Administrador']
            system_admin = User(
                email='system@admin.com',
                first_name='System',
                last_name='Administrator',
                password='PasswordSystemAdminSuperSegura',
                role_id=admin_role.id,
                is_system_admin=True
            )
            db.session.add(system_admin)
            print("  ✅ Usuario System Admin creado: system@admin.com")
        else:
            print("  ⭐ Usuario System Admin ya existe: system@admin.com")

        # Usuario Administrador
        stmt = select(User).where(User.email == 'admin@sistema.com')
        if not db.session.execute(stmt).scalar_one_or_none():
            admin_role = roles['Administrador']
            admin_user = User(
                email='admin@sistema.com',
                first_name='Administrador',
                last_name='Sistema',
                password='PasswordAdminSuperSegura',
                role_id=admin_role.id
            )
            db.session.add(admin_user)
            print("  ✅ Usuario Administrador creado: admin@sistema.com")
        else:
            print("  ⭐ Usuario Administrador ya existe: admin@sistema.com")

        # Usuario Editor
        stmt = select(User).where(User.email == 'editor@sistema.com')
        if not db.session.execute(stmt).scalar_one_or_none():
            editor_role = roles['Editor']
            editor_user = User(
                email='editor@sistema.com',
                first_name='Editor',
                last_name='Sistema',
                password='PasswordEditorSuperSegura',
                role_id=editor_role.id
            )
            db.session.add(editor_user)
            print("  ✅ Usuario Editor creado: editor@sistema.com")
        else:
            print("  ⭐ Usuario Editor ya existe: editor@sistema.com")

        # Usuario Moderador
        stmt = select(User).where(User.email == 'moderador@sistema.com')
        if not db.session.execute(stmt).scalar_one_or_none():
            moderador_role = roles['Moderador']
            moderador_user = User(
                email='moderador@sistema.com',
                first_name='Moderador',
                last_name='Sistema',
                password='PasswordModeradorSuperSegura',
                role_id=moderador_role.id
            )
            db.session.add(moderador_user)
            print("  ✅ Usuario Editor creado: moderador@sistema.com")
        else:
            print("  ⭐ Usuario Editor ya existe: moderador@sistema.com")

        # ============================================================================
        # 9. CREAR PROVINCIAS Y CIUDADES DE ARGENTINA
        # ============================================================================
        print("\n🇦🇷 Creando provincias y ciudades de Argentina...")
        create_argentina_provinces_and_cities()

        # ============================================================================
        # 10. CREAR TAGS INICIALES
        # ============================================================================
        print("\n🏷️ Creando tags iniciales...")

        from app.database.models.tag import Tag

        tags_data = [
            'Colonial', 'Arquitectura religiosa', 'Monumento histórico', 'Siglo XIX',
            'Siglo XX', 'Guerra de la Independencia', 'Patrimonio cultural',
            'Arte colonial', 'Neoclásico', 'Neogótico', 'Art Déco', 'Barroco',
            'Renacentista', 'Modernismo', 'Industrial', 'Ferroviario', 'Militar',
            'Educativo', 'Gubernamental', 'Teatros', 'Museos', 'Plazas',
            'Parques históricos', 'Cementerios históricos', 'Puentes históricos',
            'Estaciones de tren', 'Fortalezas', 'Iglesias', 'Catedrales', 'Capillas',
            'Conventos', 'Palacios', 'Casonas', 'Pueblos originarios', 'Arqueología',
            'Sitio precolombino', 'Petroglifos', 'Ruinas jesuíticas', 'Inmigración',
            'Italiano', 'Español', 'Francés', 'Alemán', 'Británico',
            'Revolución de Mayo', 'Época de Rosas', 'Generación del 80',
            'Peronismo histórico', 'Dictadura militar', 'Guerra de Malvinas'
        ]

        tags_created = 0
        for tag_name in tags_data:
            tag = Tag.get_or_create(tag_name)

            if tag.id is None:
                tags_created += 1
                if tags_created % 10 == 0:
                    print(f"  {tags_created} tags procesados...")

        db.session.flush()

        total_tags = db.session.execute(select(Tag)).scalars().all()
        print(f"  ✅ Tags nuevos creados: {tags_created}")
        print(f"  📊 Total tags en BD: {len(total_tags)}")

        # ============================================================================
        # 11. CREAR SITIOS HISTÓRICOS CON FECHAS VARIADAS
        # ============================================================================
        print("\n🏛️ Creando sitios históricos...")
        create_historic_sites_with_history()

        # ============================================================================
        # 12. COMMIT FINAL
        # ============================================================================
        db.session.commit()

        print("\n✅ ¡Datos iniciales creados correctamente!")
        print("\n👥 Usuarios disponibles:")
        print("   🔧 System Admin: system@admin.com / SysAdm!n2024#Secure")
        print("   ⚙️ Administrador: admin@sistema.com / Admin2024!Histor")
        print("   📝 Editor: editor@sistema.com / Edit0r2024!Sites")
        print("   👤 Público: usuario@publico.com / User2024!Public")
        print("   👥 Otros usuarios: usuario1@gmail.com / (Nombre)(Inicial)2024!Web")

        print(f"\n📊 Estadísticas:")
        print(f"   - Permisos: {len(permissions)} creados")
        print(f"   - Roles: {len(roles)} creados")
        print(f"   - Feature Flags: {len(feature_flags_data)} creados")

        user_count = db.session.execute(select(User)).scalars().all()
        print(f"   - Usuarios: {len(user_count)} en total")

        return True

    except Exception as e:
        print(f"\n❌ Error al crear datos iniciales: {e}")
        print(f"🔍 Tipo de error: {type(e).__name__}")
        db.session.rollback()
        import traceback
        print("\n🛠 Traceback completo:")
        traceback.print_exc()
        raise


def create_argentina_provinces_and_cities():
    """Crea todas las provincias de Argentina y sus principales ciudades"""
    try:
        from app.database.models.province import Province
        from app.database.models.city import City

        argentina_data = {
            "Buenos Aires": [
                "La Plata", "Mar del Plata", "Bahía Blanca", "Quilmes", "Avellaneda",
                "San Isidro", "Lanús", "Morón", "Tigre", "Vicente López",
                "Tandil", "Olavarría", "Pergamino", "Junín", "Necochea",
                "Tres Arroyos", "Azul", "Chivilcoy", "Mercedes", "Luján",
                "San Nicolás", "Campana", "Zárate", "Pilar", "Escobar"
            ],
            "Ciudad Autónoma de Buenos Aires": [
                "Retiro", "San Nicolás", "Monserrat", "San Telmo", "La Boca",
                "Barracas", "Parque Patricios", "Nueva Pompeya", "Constitución", "San Cristóbal",
                "Balvanera", "Recoleta", "Palermo", "Villa Crespo", "Almagro",
                "Caballito", "Flores", "Parque Chacabuco", "Villa Soldati", "Villa Lugano",
                "Villa Riachuelo", "Mataderos", "Liniers", "Vélez Sarsfield", "Versalles"
            ],
            "Córdoba": [
                "Córdoba", "Villa Carlos Paz", "Río Cuarto", "San Francisco", "Villa María",
                "Alta Gracia", "La Falda", "Jesús María", "Bell Ville", "Marcos Juárez",
                "Villa Nueva", "Villa Allende", "La Calera", "Cosquín", "Cruz del Eje",
                "Laboulaye", "Villa Dolores", "Arroyito", "Morteros", "Las Varillas",
                "General Cabrera", "Huinca Renancó", "Río Tercero", "Villa del Rosario", "Dean Funes"
            ],
            "Santa Fe": [
                "Santa Fe", "Rosario", "Villa Gobernador Gálvez", "Venado Tuerto", "Reconquista",
                "Rafaela", "Villa Constitución", "Esperanza", "Santo Tomé", "San Lorenzo",
                "Casilda", "Firmat", "Cañada de Gómez", "Funes", "Gálvez",
                "Las Parejas", "Pérez", "Roldán", "San Javier", "Sauce Viejo",
                "Totoras", "Villa María", "Capitán Bermúdez", "Coronda", "Frontera"
            ],
            "Mendoza": [
                "Mendoza", "Godoy Cruz", "Guaymallén", "Las Heras", "Maipú",
                "San Rafael", "General Alvear", "Malargüe", "Tupungato", "San Martín",
                "Rivadavia", "Junín", "La Paz", "Santa Rosa", "Lavalle",
                "Luján de Cuyo", "San Carlos", "Tunuyán", "Uspallata", "Cacheuta",
                "Potrerillos", "Villa Nueva", "Palmira", "Russell", "Rodeo del Medio"
            ],
            "Tucumán": [
                "San Miguel de Tucumán", "Banda del Río Salí", "Yerba Buena", "Tafí Viejo", "Concepción",
                "Aguilares", "Monteros", "Famaillá", "Lules", "Simoca",
                "Bella Vista", "Juan Bautista Alberdi", "La Cocha", "Trancas", "Tafí del Valle",
                "Burruyacú", "Cruz Alta", "Graneros", "Leales", "Río Chico",
                "Chicligasta", "Famabalasto", "Gastona", "Las Talitas", "Villa Mariano Moreno"
            ],
            "Salta": [
                "Salta", "San Ramón de la Nueva Orán", "Tartagal", "Metán", "Cafayate",
                "General Güemes", "Joaquín V. González", "Embarcación", "Rosario de Lerma", "El Carmen",
                "Pichanal", "Campo Quijano", "General Mosconi", "Coronel Moldes", "El Galpón",
                "Hipólito Yrigoyen", "Profesor Salvador Mazza", "Aguaray", "Cerrillos", "Chicoana",
                "Coronel Juan Solá", "General Ballivián", "General José de San Martín", "Guachipas", "Iruya"
            ],
            "Jujuy": [
                "San Salvador de Jujuy", "Palpalá", "Libertador General San Martín", "Perico", "San Pedro",
                "Tilcara", "Humahuaca", "La Quiaca", "Abra Pampa", "Purmamarca",
                "El Carmen", "Fraile Pintado", "Calilegua", "Yuto", "Volcán",
                "Maimará", "Uquía", "Tumbaya", "Susques", "Rinconada",
                "Santa Catalina", "Cochinoca", "Casabindo", "Coranzulí", "Valle Grande"
            ],
            "Misiones": [
                "Posadas", "Oberá", "Eldorado", "Puerto Iguazú", "Apóstoles",
                "Montecarlo", "Garupá", "Leandro N. Alem", "Puerto Rico", "Jardín América",
                "Aristóbulo del Valle", "Campo Grande", "Dos de Mayo", "Gobernador Roca", "Libertad",
                "San Ignacio", "San Pedro", "Santa Ana", "Wanda", "Colonia Wanda",
                "Puerto Libertad", "Puerto Piray", "San Antonio", "Santo Pipó", "Tres Capones"
            ]
        }

        provinces_created = 0
        cities_created = 0

        for province_name, cities_list in argentina_data.items():
            province = Province.get_or_create(province_name)

            if province.id is None:
                db.session.flush()
                provinces_created += 1
                print(f"  Provincia creada: {province_name}")
            else:
                print(f"  Provincia ya existe: {province_name}")

            for city_name in cities_list:
                city = City.get_or_create(city_name, province.id)

                if city.id is None:
                    cities_created += 1
                    if cities_created % 50 == 0:
                        print(f"    {cities_created} ciudades procesadas...")

        print(f"Provincias nuevas: {provinces_created}")
        print(f"Ciudades nuevas: {cities_created}")

        total_provinces = db.session.execute(select(Province)).scalars().all()
        total_cities = db.session.execute(select(City)).scalars().all()

        print(f"Total provincias en BD: {len(total_provinces)}")
        print(f"Total ciudades en BD: {len(total_cities)}")

        return True

    except Exception as e:
        print(f"Error al crear provincias y ciudades: {e}")
        db.session.rollback()
        import traceback
        traceback.print_exc()
        raise


def create_historic_sites_with_history():
    """Crea sitios históricos con fechas variadas y registros de historial predefinidos"""
    try:
        from app.database.models.historic_site import HistoricSite
        from app.database.models.user import User
        from app.database.models.tag import Tag
        from app.database.models.action_type import ActionType
        from app.database.models.site_history import SiteHistory

        print("\n🏛️ Creando sitios históricos con historial...")

        # Obtener usuarios para asignar como creadores
        users = db.session.execute(select(User)).scalars().all()
        if not users:
            print("❌ No hay usuarios disponibles")
            return False

        # Obtener tags existentes
        tags = db.session.execute(select(Tag)).scalars().all()
        tag_ids = [tag.id for tag in tags]

        # Cargar todos los action types existentes al inicio
        action_types_dict = {}
        all_action_types = db.session.execute(select(ActionType)).scalars().all()
        for at in all_action_types:
            action_types_dict[at.name] = at

        # Sitios históricos con datos realistas
        sites_data = [
            {
                'name': 'Casa Rosada',
                'brief_description': 'Sede del Poder Ejecutivo Nacional y símbolo de la democracia argentina',
                'full_description': 'La Casa Rosada es la sede del Poder Ejecutivo de la República Argentina. Ubicada frente a la Plaza de Mayo, este emblemático edificio de color rosa debe su tonalidad a una mezcla de cal, sangre bovina y grasa. Ha sido escenario de momentos históricos fundamentales del país.',
                'city': 'Monserrat',
                'province': 'Ciudad Autónoma de Buenos Aires',
                'latitude': -34.6083,
                'longitude': -58.3712,
                'conservation_status': 'Bueno',
                'category': 'Arquitectura',
                'inauguration_year': 1898,
                'is_visible': False,
                'tag_names': ['Colonial', 'Gubernamental', 'Monumento histórico'],
                'days_ago': 180  # 6 meses atrás
            },
            {
                'name': 'Teatro Colón',
                'brief_description': 'Uno de los teatros de ópera más importantes del mundo',
                'full_description': 'El Teatro Colón es considerado uno de los cinco mejores teatros de ópera del mundo por su acústica excepcional. Inaugurado en 1908, este majestuoso edificio combina estilos arquitectónicos italiano, francés y alemán.',
                'city': 'San Nicolás',
                'province': 'Ciudad Autónoma de Buenos Aires',
                'latitude': -34.6010,
                'longitude': -58.3832,
                'conservation_status': 'Bueno',
                'category': 'Arquitectura',
                'inauguration_year': 1908,
                'is_visible': True,
                'tag_names': ['Teatros', 'Patrimonio cultural', 'Siglo XX'],
                'days_ago': 165
            },
            {
                'name': 'Cabildo de Buenos Aires',
                'brief_description': 'Edificio colonial testigo de la Revolución de Mayo',
                'full_description': 'El Cabildo de Buenos Aires fue sede del gobierno municipal durante la época colonial. Escenario fundamental de la Revolución de Mayo de 1810, hoy funciona como museo histórico nacional.',
                'city': 'Monserrat',
                'province': 'Ciudad Autónoma de Buenos Aires',
                'latitude': -34.6080,
                'longitude': -58.3734,
                'conservation_status': 'Bueno',
                'category': 'Arquitectura',
                'inauguration_year': 1751,
                'is_visible': True,
                'tag_names': ['Colonial', 'Revolución de Mayo', 'Museos'],
                'days_ago': 150
            },
            {
                'name': 'Catedral de La Plata',
                'brief_description': 'Mayor templo neogótico de Sudamérica',
                'full_description': 'La Catedral de La Plata es la mayor iglesia neogótica de Sudamérica. Su construcción comenzó en 1884 y representa una obra maestra de la arquitectura religiosa argentina.',
                'city': 'La Plata',
                'province': 'Buenos Aires',
                'latitude': -34.9214,
                'longitude': -57.9544,
                'conservation_status': 'Bueno',
                'category': 'Sitio religioso',
                'inauguration_year': 1932,
                'is_visible': True,
                'tag_names': ['Neogótico', 'Catedrales', 'Siglo XX'],
                'days_ago': 135
            },
            {
                'name': 'Ruinas de San Ignacio Miní',
                'brief_description': 'Antigua reducción jesuítica declarada Patrimonio de la Humanidad',
                'full_description': 'Las Ruinas de San Ignacio Miní son los restos mejor conservados de las misiones jesuíticas guaraníes. Fundada en 1632, fue declarada Patrimonio de la Humanidad por la UNESCO en 1984.',
                'city': 'San Ignacio',
                'province': 'Misiones',
                'latitude': -27.2583,
                'longitude': -55.5356,
                'conservation_status': 'Regular',
                'category': 'Sitio arqueológico',
                'inauguration_year': 1632,
                'is_visible': True,
                'tag_names': ['Ruinas jesuíticas', 'Patrimonio cultural', 'Colonial'],
                'days_ago': 120
            },
            {
                'name': 'Quebrada de Humahuaca',
                'brief_description': 'Valle milenario con patrimonio cultural precolombino',
                'full_description': 'La Quebrada de Humahuaca es un valle de 155 km que ha sido ruta de intercambio cultural durante 10.000 años. Declarada Patrimonio de la Humanidad por la UNESCO.',
                'city': 'Humahuaca',
                'province': 'Jujuy',
                'latitude': -23.2042,
                'longitude': -65.3526,
                'conservation_status': 'Bueno',
                'category': 'Sitio arqueológico',
                'inauguration_year': 1900,
                'is_visible': True,
                'tag_names': ['Pueblos originarios', 'Patrimonio cultural', 'Sitio precolombino'],
                'days_ago': 105
            },
            {
                'name': 'Casa de Tucumán',
                'brief_description': 'Lugar donde se declaró la Independencia Argentina',
                'full_description': 'La Casa Histórica de la Independencia es el edificio colonial donde el 9 de julio de 1816 se declaró la independencia de las Provincias Unidas del Río de la Plata.',
                'city': 'San Miguel de Tucumán',
                'province': 'Tucumán',
                'latitude': -26.8241,
                'longitude': -65.2048,
                'conservation_status': 'Bueno',
                'category': 'Arquitectura',
                'inauguration_year': 1816,
                'is_visible': True,
                'tag_names': ['Colonial', 'Guerra de la Independencia', 'Monumento histórico'],
                'days_ago': 90
            },
            {
                'name': 'Cementerio de la Recoleta',
                'brief_description': 'Necrópolis monumental con esculturas de valor artístico',
                'full_description': 'El Cementerio de la Recoleta es uno de los más famosos del mundo. Alberga las tumbas de personajes históricos argentinos como Eva Perón, con mausoleos de gran valor arquitectónico.',
                'city': 'Recoleta',
                'province': 'Ciudad Autónoma de Buenos Aires',
                'latitude': -34.5876,
                'longitude': -58.3936,
                'conservation_status': 'Bueno',
                'category': 'Sitio cultural',
                'inauguration_year': 1822,
                'is_visible': True,
                'tag_names': ['Cementerios históricos', 'Patrimonio cultural', 'Siglo XIX'],
                'days_ago': 75
            },
            {
                'name': 'Estancia Jesuítica de Alta Gracia',
                'brief_description': 'Complejo jesuítico colonial del siglo XVII',
                'full_description': 'La Estancia Jesuítica de Alta Gracia forma parte del conjunto de estancias jesuíticas de Córdoba, declaradas Patrimonio de la Humanidad. Museo del Che Guevara funciona en parte del edificio.',
                'city': 'Alta Gracia',
                'province': 'Córdoba',
                'latitude': -31.6537,
                'longitude': -64.4319,
                'conservation_status': 'Bueno',
                'category': 'Arquitectura',
                'inauguration_year': 1643,
                'is_visible': True,
                'tag_names': ['Ruinas jesuíticas', 'Colonial', 'Museos'],
                'days_ago': 60
            },
            {
                'name': 'Puente Carretero',
                'brief_description': 'Histórico puente ferroviario sobre el río Paraná',
                'full_description': 'El Puente Carretero conecta Santa Fe con Paraná. Construido entre 1924 y 1927, fue un hito de la ingeniería argentina y símbolo del desarrollo ferroviario nacional.',
                'city': 'Santa Fe',
                'province': 'Santa Fe',
                'latitude': -31.6667,
                'longitude': -60.7000,
                'conservation_status': 'Regular',
                'category': 'Infraestructura',
                'inauguration_year': 1927,
                'is_visible': True,
                'tag_names': ['Puentes históricos', 'Ferroviario', 'Industrial'],
                'days_ago': 45
            },
            {
                'name': 'Catedral de Córdoba',
                'brief_description': 'Principal templo católico de la provincia de Córdoba',
                'full_description': 'La Catedral de Córdoba es un templo católico de estilo barroco y neoclásico. Su construcción se inició en 1577 y es uno de los edificios religiosos más antiguos de Argentina.',
                'city': 'Córdoba',
                'province': 'Córdoba',
                'latitude': -31.4201,
                'longitude': -64.1888,
                'conservation_status': 'Bueno',
                'category': 'Sitio religioso',
                'inauguration_year': 1784,
                'is_visible': True,
                'tag_names': ['Barroco', 'Catedrales', 'Colonial'],
                'days_ago': 30
            },
            {
                'name': 'Basílica de Luján',
                'brief_description': 'Principal santuario mariano de Argentina',
                'full_description': 'La Basílica de Nuestra Señora de Luján es el mayor templo neogótico de Argentina y Sudamérica. Es el principal centro de peregrinación católica del país, visitado por millones de fieles anualmente.',
                'city': 'Luján',
                'province': 'Buenos Aires',
                'latitude': -34.5708,
                'longitude': -59.1214,
                'conservation_status': 'Bueno',
                'category': 'Sitio religioso',
                'inauguration_year': 1935,
                'is_visible': True,
                'tag_names': ['Neogótico', 'Arquitectura religiosa', 'Siglo XX'],
                'days_ago': 15
            },
            {
                'name': 'Manzana Jesuítica',
                'brief_description': 'Conjunto arquitectónico colonial en Córdoba',
                'full_description': 'La Manzana Jesuítica comprende la Iglesia de la Compañía, la Universidad Nacional de Córdoba (la más antigua del país) y el Colegio Nacional de Monserrat. Patrimonio Mundial UNESCO.',
                'city': 'Córdoba',
                'province': 'Córdoba',
                'latitude': -31.4200,
                'longitude': -64.1887,
                'conservation_status': 'Bueno',
                'category': 'Arquitectura',
                'inauguration_year': 1599,
                'is_visible': True,
                'tag_names': ['Ruinas jesuíticas', 'Colonial', 'Educativo'],
                'days_ago': 7
            },
            {
                'name': 'Caminito',
                'brief_description': 'Museo a cielo abierto en el barrio de La Boca',
                'full_description': 'Caminito es una calle museo y paseo cultural en La Boca. Sus coloridas casas de chapa pintadas son símbolo de la cultura porteña y la inmigración italiana.',
                'city': 'La Boca',
                'province': 'Ciudad Autónoma de Buenos Aires',
                'latitude': -34.6345,
                'longitude': -58.3631,
                'conservation_status': 'Regular',
                'category': 'Sitio cultural',
                'inauguration_year': 1959,
                'is_visible': True,
                'tag_names': ['Inmigración', 'Italiano', 'Patrimonio cultural'],
                'days_ago': 3
            },
            {
                'name': 'Obelisco de Buenos Aires',
                'brief_description': 'Ícono arquitectónico de la ciudad de Buenos Aires',
                'full_description': 'El Obelisco fue construido en 1936 para conmemorar el cuarto centenario de la primera fundación de Buenos Aires. Con 67.5 metros de altura, es uno de los monumentos más emblemáticos de la ciudad.',
                'city': 'San Nicolás',
                'province': 'Ciudad Autónoma de Buenos Aires',
                'latitude': -34.6037,
                'longitude': -58.3816,
                'conservation_status': 'Bueno',
                'category': 'Monumento',
                'inauguration_year': 1936,
                'is_visible': True,
                'tag_names': ['Monumento histórico', 'Siglo XX', 'Arquitectura'],
                'days_ago': 200
            },
            {
                'name': 'Museo Histórico Nacional',
                'brief_description': 'Principal museo de historia argentina',
                'full_description': 'Fundado en 1889, el Museo Histórico Nacional del Cabildo y de la Revolución de Mayo conserva importantes testimonios de la historia argentina desde la época colonial hasta el siglo XX.',
                'city': 'San Telmo',
                'province': 'Ciudad Autónoma de Buenos Aires',
                'latitude': -34.6216,
                'longitude': -58.3671,
                'conservation_status': 'Bueno',
                'category': 'Sitio cultural',
                'inauguration_year': 1889,
                'is_visible': True,
                'tag_names': ['Museos', 'Siglo XIX', 'Patrimonio cultural'],
                'days_ago': 195
            },
            {
                'name': 'Pirámide de Mayo',
                'brief_description': 'Primer monumento nacional argentino',
                'full_description': 'La Pirámide de Mayo fue construida en 1811 para celebrar el primer aniversario de la Revolución de Mayo. Es el primer monumento patrio de Argentina y se encuentra en el centro de la Plaza de Mayo.',
                'city': 'Monserrat',
                'province': 'Ciudad Autónoma de Buenos Aires',
                'latitude': -34.6082,
                'longitude': -58.3726,
                'conservation_status': 'Bueno',
                'category': 'Monumento',
                'inauguration_year': 1811,
                'is_visible': True,
                'tag_names': ['Revolución de Mayo', 'Monumento histórico', 'Siglo XIX'],
                'days_ago': 190
            },
            {
                'name': 'Catedral Metropolitana de Buenos Aires',
                'brief_description': 'Principal templo católico de Argentina',
                'full_description': 'La Catedral Metropolitana es la iglesia principal de Buenos Aires y sede del arzobispado. Alberga el mausoleo del General José de San Martín. Su construcción comenzó en 1752.',
                'city': 'Monserrat',
                'province': 'Ciudad Autónoma de Buenos Aires',
                'latitude': -34.6076,
                'longitude': -58.3737,
                'conservation_status': 'Bueno',
                'category': 'Sitio religioso',
                'inauguration_year': 1822,
                'is_visible': True,
                'tag_names': ['Colonial', 'Catedrales', 'Arquitectura religiosa'],
                'days_ago': 185
            },
            {
                'name': 'Palacio del Congreso Nacional',
                'brief_description': 'Sede del Poder Legislativo Nacional',
                'full_description': 'El Palacio del Congreso fue inaugurado en 1906 y es sede de la Cámara de Diputados y del Senado. Su arquitectura ecléctica combina elementos neoclásicos y academicistas.',
                'city': 'Balvanera',
                'province': 'Ciudad Autónoma de Buenos Aires',
                'latitude': -34.6098,
                'longitude': -58.3925,
                'conservation_status': 'Bueno',
                'category': 'Arquitectura',
                'inauguration_year': 1906,
                'is_visible': True,
                'tag_names': ['Gubernamental', 'Siglo XX', 'Neoclásico'],
                'days_ago': 175
            },
            {
                'name': 'Biblioteca Nacional',
                'brief_description': 'Mayor repositorio bibliográfico del país',
                'full_description': 'La Biblioteca Nacional Mariano Moreno, fundada en 1810, es la biblioteca más importante de Argentina. El edificio actual, de estilo brutalista, fue inaugurado en 1992.',
                'city': 'Recoleta',
                'province': 'Ciudad Autónoma de Buenos Aires',
                'latitude': -34.5866,
                'longitude': -58.3924,
                'conservation_status': 'Bueno',
                'category': 'Sitio cultural',
                'inauguration_year': 1992,
                'is_visible': True,
                'tag_names': ['Educativo', 'Patrimonio cultural', 'Modernismo'],
                'days_ago': 170
            },
            {
                'name': 'Museo de Arte Latinoamericano (MALBA)',
                'brief_description': 'Principal museo de arte latinoamericano',
                'full_description': 'El MALBA, inaugurado en 2001, alberga la colección de arte latinoamericano del siglo XX más importante de la región, con obras de Frida Kahlo, Diego Rivera y Antonio Berni.',
                'city': 'Palermo',
                'province': 'Ciudad Autónoma de Buenos Aires',
                'latitude': -34.5773,
                'longitude': -58.4054,
                'conservation_status': 'Bueno',
                'category': 'Sitio cultural',
                'inauguration_year': 2001,
                'is_visible': True,
                'tag_names': ['Museos', 'Arte colonial', 'Siglo XX'],
                'days_ago': 160
            },
            {
                'name': 'Palacio de Aguas Corrientes',
                'brief_description': 'Edificio monumental de la antigua empresa de agua',
                'full_description': 'El Palacio de Aguas Corrientes, construido entre 1887 y 1894, es un ejemplo del eclecticismo arquitectónico. Su fachada está decorada con 300,000 piezas cerámicas importadas.',
                'city': 'Balvanera',
                'province': 'Ciudad Autónoma de Buenos Aires',
                'latitude': -34.5984,
                'longitude': -58.4004,
                'conservation_status': 'Bueno',
                'category': 'Arquitectura',
                'inauguration_year': 1894,
                'is_visible': True,
                'tag_names': ['Industrial', 'Siglo XIX', 'Patrimonio cultural'],
                'days_ago': 155
            },
            {
                'name': 'Puente de la Mujer',
                'brief_description': 'Puente peatonal giratorio en Puerto Madero',
                'full_description': 'Diseñado por el arquitecto Santiago Calatrava e inaugurado en 2001, el Puente de la Mujer es un puente peatonal giratorio que se ha convertido en símbolo de Puerto Madero.',
                'city': 'Puerto Madero',
                'province': 'Ciudad Autónoma de Buenos Aires',
                'latitude': -34.6076,
                'longitude': -58.3638,
                'conservation_status': 'Bueno',
                'category': 'Infraestructura',
                'inauguration_year': 2001,
                'is_visible': True,
                'tag_names': ['Puentes históricos', 'Modernismo', 'Siglo XX'],
                'days_ago': 148
            },
            {
                'name': 'Fragata ARA Presidente Sarmiento',
                'brief_description': 'Buque escuela histórico de la Armada Argentina',
                'full_description': 'La Fragata Sarmiento fue construida en 1897 y realizó 37 viajes alrededor del mundo como buque escuela. Actualmente es un museo flotante en Puerto Madero.',
                'city': 'Puerto Madero',
                'province': 'Ciudad Autónoma de Buenos Aires',
                'latitude': -34.6131,
                'longitude': -58.3649,
                'conservation_status': 'Bueno',
                'category': 'Sitio cultural',
                'inauguration_year': 1897,
                'is_visible': True,
                'tag_names': ['Museos', 'Militar', 'Siglo XIX'],
                'days_ago': 142
            },
            {
                'name': 'Estadio Monumental',
                'brief_description': 'Estadio histórico sede del Mundial 78',
                'full_description': 'El Estadio Monumental Antonio Vespucio Liberti fue inaugurado en 1938 y fue sede de la final del Mundial de Fútbol 1978. Es uno de los estadios más grandes de América del Sur.',
                'city': 'Belgrano',
                'province': 'Ciudad Autónoma de Buenos Aires',
                'latitude': -34.5453,
                'longitude': -58.4498,
                'conservation_status': 'Bueno',
                'category': 'Sitio cultural',
                'inauguration_year': 1938,
                'is_visible': True,
                'tag_names': ['Siglo XX', 'Patrimonio cultural', 'Modernismo'],
                'days_ago': 138
            },
            {
                'name': 'Jardín Botánico Carlos Thays',
                'brief_description': 'Espacio verde histórico con especies de todo el mundo',
                'full_description': 'Creado en 1898 por el paisajista Carlos Thays, el Jardín Botánico alberga más de 5,000 especies vegetales de los cinco continentes en 7 hectáreas.',
                'city': 'Palermo',
                'province': 'Ciudad Autónoma de Buenos Aires',
                'latitude': -34.5833,
                'longitude': -58.4167,
                'conservation_status': 'Regular',
                'category': 'Sitio cultural',
                'inauguration_year': 1898,
                'is_visible': True,
                'tag_names': ['Parques históricos', 'Siglo XIX', 'Patrimonio cultural'],
                'days_ago': 130
            },
            {
                'name': 'Palacio San Martín',
                'brief_description': 'Sede del Ministerio de Relaciones Exteriores',
                'full_description': 'El Palacio San Martín fue construido entre 1905 y 1909 como residencia de la familia Anchorena. Desde 1936 es sede de la Cancillería argentina.',
                'city': 'Retiro',
                'province': 'Ciudad Autónoma de Buenos Aires',
                'latitude': -34.5932,
                'longitude': -58.3788,
                'conservation_status': 'Bueno',
                'category': 'Arquitectura',
                'inauguration_year': 1909,
                'is_visible': True,
                'tag_names': ['Palacios', 'Gubernamental', 'Siglo XX'],
                'days_ago': 125
            },
            {
                'name': 'Mercado de San Telmo',
                'brief_description': 'Mercado histórico de 1897',
                'full_description': 'El Mercado de San Telmo es uno de los mercados cubiertos más antiguos de Buenos Aires. Construido en 1897, mantiene su estructura original de hierro y es centro de la vida del barrio.',
                'city': 'San Telmo',
                'province': 'Ciudad Autónoma de Buenos Aires',
                'latitude': -34.6213,
                'longitude': -58.3723,
                'conservation_status': 'Bueno',
                'category': 'Arquitectura',
                'inauguration_year': 1897,
                'is_visible': True,
                'tag_names': ['Industrial', 'Siglo XIX', 'Patrimonio cultural'],
                'days_ago': 118
            },
            {
                'name': 'Confitería El Molino',
                'brief_description': 'Emblemático café frente al Congreso',
                'full_description': 'La Confitería El Molino, inaugurada en 1916, fue durante décadas el café más elegante de Buenos Aires. Su arquitectura art nouveau es un emblema del barrio del Congreso.',
                'city': 'Balvanera',
                'province': 'Ciudad Autónoma de Buenos Aires',
                'latitude': -34.6094,
                'longitude': -58.3932,
                'conservation_status': 'Regular',
                'category': 'Arquitectura',
                'inauguration_year': 1916,
                'is_visible': False,
                'tag_names': ['Art Déco', 'Siglo XX', 'Patrimonio cultural'],
                'days_ago': 112
            },
            {
                'name': 'Puente Nicolás Avellaneda',
                'brief_description': 'Puente transbordador histórico',
                'full_description': 'El Puente Nicolás Avellaneda, inaugurado en 1940, es un puente transbordador de estilo industrial que une La Boca con Isla Maciel. Es uno de los pocos de su tipo en el mundo.',
                'city': 'La Boca',
                'province': 'Ciudad Autónoma de Buenos Aires',
                'latitude': -34.6394,
                'longitude': -58.3594,
                'conservation_status': 'Regular',
                'category': 'Infraestructura',
                'inauguration_year': 1940,
                'is_visible': True,
                'tag_names': ['Puentes históricos', 'Industrial', 'Siglo XX'],
                'days_ago': 105
            },
            {
                'name': 'Facultad de Derecho UBA',
                'brief_description': 'Edificio histórico de estilo neoclásico',
                'full_description': 'La Facultad de Derecho de la Universidad de Buenos Aires, inaugurada en 1949, es un edificio monumental de estilo neoclásico que ocupa una manzana entera.',
                'city': 'Recoleta',
                'province': 'Ciudad Autónoma de Buenos Aires',
                'latitude': -34.5839,
                'longitude': -58.3972,
                'conservation_status': 'Bueno',
                'category': 'Arquitectura',
                'inauguration_year': 1949,
                'is_visible': True,
                'tag_names': ['Educativo', 'Neoclásico', 'Siglo XX'],
                'days_ago': 98
            },
            {
                'name': 'Café Tortoni',
                'brief_description': 'Café histórico más antiguo de Buenos Aires',
                'full_description': 'El Café Tortoni fue fundado en 1858 y es el café más antiguo de Buenos Aires. Ha sido punto de encuentro de artistas, intelectuales y políticos durante más de 160 años.',
                'city': 'Monserrat',
                'province': 'Ciudad Autónoma de Buenos Aires',
                'latitude': -34.6081,
                'longitude': -58.3782,
                'conservation_status': 'Bueno',
                'category': 'Sitio cultural',
                'inauguration_year': 1858,
                'is_visible': True,
                'tag_names': ['Patrimonio cultural', 'Siglo XIX', 'Italiano'],
                'days_ago': 92
            },
            {
                'name': 'Basílica del Santísimo Sacramento',
                'brief_description': 'Templo neorrománico en Retiro',
                'full_description': 'La Basílica del Santísimo Sacramento, inaugurada en 1916, fue construida por la familia Anchorena. Su arquitectura neorrománica la convierte en una de las iglesias más bellas de Buenos Aires.',
                'city': 'Retiro',
                'province': 'Ciudad Autónoma de Buenos Aires',
                'latitude': -34.5917,
                'longitude': -58.3787,
                'conservation_status': 'Bueno',
                'category': 'Sitio religioso',
                'inauguration_year': 1916,
                'is_visible': True,
                'tag_names': ['Arquitectura religiosa', 'Siglo XX', 'Neoclásico'],
                'days_ago': 85
            },
            {
                'name': 'Parque Tres de Febrero',
                'brief_description': 'Parque histórico conocido como Bosques de Palermo',
                'full_description': 'El Parque Tres de Febrero, inaugurado en 1875, es el parque más grande de Buenos Aires con 25 hectáreas. Fue diseñado por Domingo Faustino Sarmiento.',
                'city': 'Palermo',
                'province': 'Ciudad Autónoma de Buenos Aires',
                'latitude': -34.5703,
                'longitude': -58.4148,
                'conservation_status': 'Bueno',
                'category': 'Sitio cultural',
                'inauguration_year': 1875,
                'is_visible': True,
                'tag_names': ['Parques históricos', 'Siglo XIX', 'Patrimonio cultural'],
                'days_ago': 80
            },
            {
                'name': 'Estación de Retiro',
                'brief_description': 'Conjunto de tres estaciones ferroviarias históricas',
                'full_description': 'Las tres estaciones de Retiro (Mitre, Belgrano y San Martín) fueron construidas entre 1908 y 1915. Representan el apogeo del ferrocarril argentino de capitales británicos.',
                'city': 'Retiro',
                'province': 'Ciudad Autónoma de Buenos Aires',
                'latitude': -34.5915,
                'longitude': -58.3747,
                'conservation_status': 'Regular',
                'category': 'Infraestructura',
                'inauguration_year': 1915,
                'is_visible': True,
                'tag_names': ['Estaciones de tren', 'Ferroviario', 'Británico'],
                'days_ago': 73
            },
            {
                'name': 'Planetario Galileo Galilei',
                'brief_description': 'Primer planetario de Latinoamérica',
                'full_description': 'El Planetario Galileo Galilei fue inaugurado en 1966 y es el más antiguo de América Latina. Su arquitectura moderna cuenta con una cúpula de 20 metros de diámetro.',
                'city': 'Palermo',
                'province': 'Ciudad Autónoma de Buenos Aires',
                'latitude': -34.5695,
                'longitude': -58.4116,
                'conservation_status': 'Bueno',
                'category': 'Sitio cultural',
                'inauguration_year': 1966,
                'is_visible': True,
                'tag_names': ['Educativo', 'Modernismo', 'Siglo XX'],
                'days_ago': 68
            },
            {
                'name': 'Iglesia de San Ignacio',
                'brief_description': 'Templo colonial más antiguo de Buenos Aires',
                'full_description': 'La Iglesia de San Ignacio, construida entre 1710 y 1734, es el edificio colonial más antiguo que se conserva en Buenos Aires. Fue parte de la Manzana de las Luces.',
                'city': 'Monserrat',
                'province': 'Ciudad Autónoma de Buenos Aires',
                'latitude': -34.6128,
                'longitude': -58.3743,
                'conservation_status': 'Bueno',
                'category': 'Sitio religioso',
                'inauguration_year': 1734,
                'is_visible': True,
                'tag_names': ['Colonial', 'Barroco', 'Iglesias'],
                'days_ago': 62
            },
            {
                'name': 'Facultad de Ingeniería UBA',
                'brief_description': 'Edificio histórico frente a Plaza Las Heras',
                'full_description': 'La Facultad de Ingeniería de la UBA, inaugurada en 1912, ocupa el antiguo edificio de la Penitenciaría Nacional. Su torre es un ícono del barrio de Recoleta.',
                'city': 'Recoleta',
                'province': 'Ciudad Autónoma de Buenos Aires',
                'latitude': -34.5881,
                'longitude': -58.3974,
                'conservation_status': 'Bueno',
                'category': 'Arquitectura',
                'inauguration_year': 1912,
                'is_visible': True,
                'tag_names': ['Educativo', 'Siglo XX', 'Patrimonio cultural'],
                'days_ago': 55
            },
            {
                'name': 'Palacio Paz - Círculo Militar',
                'brief_description': 'Palacio de estilo francés sede del Círculo Militar',
                'full_description': 'El Palacio Paz fue construido entre 1902 y 1914 como residencia de José C. Paz. Desde 1938 es sede del Círculo Militar y museo de armas históricas.',
                'city': 'Retiro',
                'province': 'Ciudad Autónoma de Buenos Aires',
                'latitude': -34.5957,
                'longitude': -58.3808,
                'conservation_status': 'Bueno',
                'category': 'Arquitectura',
                'inauguration_year': 1914,
                'is_visible': True,
                'tag_names': ['Palacios', 'Francés', 'Generación del 80'],
                'days_ago': 50
            },
            {
                'name': 'Hospital Rivadavia',
                'brief_description': 'Hospital histórico de estilo francés',
                'full_description': 'El Hospital Rivadavia, inaugurado en 1887, es uno de los hospitales públicos más antiguos de Buenos Aires. Su arquitectura de estilo francés es notable.',
                'city': 'Caballito',
                'province': 'Ciudad Autónoma de Buenos Aires',
                'latitude': -34.6102,
                'longitude': -58.4367,
                'conservation_status': 'Regular',
                'category': 'Arquitectura',
                'inauguration_year': 1887,
                'is_visible': True,
                'tag_names': ['Siglo XIX', 'Francés', 'Patrimonio cultural'],
                'days_ago': 43
            },
            {
                'name': 'Parque Lezama',
                'brief_description': 'Parque histórico en San Telmo',
                'full_description': 'El Parque Lezama es uno de los espacios verdes más antiguos de Buenos Aires. Se cree que fue el lugar de la primera fundación de la ciudad en 1536.',
                'city': 'San Telmo',
                'province': 'Ciudad Autónoma de Buenos Aires',
                'latitude': -34.6284,
                'longitude': -58.3708,
                'conservation_status': 'Regular',
                'category': 'Sitio cultural',
                'inauguration_year': 1894,
                'is_visible': True,
                'tag_names': ['Parques históricos', 'Colonial', 'Siglo XIX'],
                'days_ago': 38
            },
            {
                'name': 'Mausoleo de Belgrano',
                'brief_description': 'Tumba del creador de la bandera argentina',
                'full_description': 'El Mausoleo de Manuel Belgrano se encuentra en el atrio de la Iglesia de Santo Domingo. Fue inaugurado en 1903 y guarda los restos del creador de la bandera argentina.',
                'city': 'Monserrat',
                'province': 'Ciudad Autónoma de Buenos Aires',
                'latitude': -34.6116,
                'longitude': -58.3754,
                'conservation_status': 'Bueno',
                'category': 'Monumento',
                'inauguration_year': 1903,
                'is_visible': True,
                'tag_names': ['Monumento histórico', 'Guerra de la Independencia', 'Siglo XX'],
                'days_ago': 32
            },
            {
                'name': 'Galerías Pacífico',
                'brief_description': 'Centro comercial con frescos históricos',
                'full_description': 'Las Galerías Pacífico fueron inauguradas en 1896 como tienda por departamentos. Su cúpula central está decorada con frescos de artistas argentinos realizados en 1945.',
                'city': 'San Nicolás',
                'province': 'Ciudad Autónoma de Buenos Aires',
                'latitude': -34.5994,
                'longitude': -58.3751,
                'conservation_status': 'Bueno',
                'category': 'Arquitectura',
                'inauguration_year': 1896,
                'is_visible': True,
                'tag_names': ['Siglo XIX', 'Arte colonial', 'Patrimonio cultural'],
                'days_ago': 25
            },
            {
                'name': 'Usina del Arte',
                'brief_description': 'Antigua usina eléctrica convertida en centro cultural',
                'full_description': 'La Usina del Arte fue construida en 1916 como central eléctrica. En 2012 fue restaurada y convertida en un importante centro cultural con salas de conciertos.',
                'city': 'La Boca',
                'province': 'Ciudad Autónoma de Buenos Aires',
                'latitude': -34.6446,
                'longitude': -58.3625,
                'conservation_status': 'Bueno',
                'category': 'Sitio cultural',
                'inauguration_year': 1916,
                'is_visible': True,
                'tag_names': ['Industrial', 'Siglo XX', 'Patrimonio cultural'],
                'days_ago': 18
            }
        ]

        sites_created = 0

        for i, site_data in enumerate(sites_data):
            # Seleccionar usuario creador
            creator = users[i % len(users)]

            # Calcular fecha de creación
            days_ago = site_data.pop('days_ago', 30)
            creation_date = datetime.now(timezone.utc) - timedelta(days=days_ago)

            try:
                # Verificar si el sitio ya existe
                existing_site = db.session.execute(
                    select(HistoricSite).where(HistoricSite.name == site_data['name'])
                ).scalar_one_or_none()

                if existing_site:
                    print(f"  ⭐ Sitio ya existe: {site_data['name']}")
                    continue

                # Obtener IDs de tags por nombre
                tag_names = site_data.pop('tag_names', [])
                tag_ids_for_site = []
                for tag_name in tag_names:
                    tag = db.session.execute(
                        select(Tag).where(Tag.name == tag_name)
                    ).scalar_one_or_none()
                    if tag:
                        tag_ids_for_site.append(tag.id)

                # Crear el sitio
                site = HistoricSite.create(
                    user=creator,
                    tag_ids=tag_ids_for_site,
                    **site_data
                )

                # Modificar la fecha de creación manualmente
                site.created_at = creation_date
                site.updated_at = creation_date

                # Modificar la fecha del registro de historial de creación
                creation_history = db.session.execute(
                    select(SiteHistory)
                    .join(ActionType, SiteHistory.action_type_id == ActionType.id)
                    .where(
                        SiteHistory.site_id == site.id,
                        ActionType.name == 'create'
                    )
                    .order_by(SiteHistory.created_at.asc())
                    .limit(1)
                ).scalar_one_or_none()

                if creation_history:
                    creation_history.created_at = creation_date

                db.session.flush()

                # Agregar modificaciones predefinidas al historial
                modifications = generate_modifications_for_site(
                    site, creator, creation_date, action_types_dict, tag_ids
                )

                if modifications:
                    print(f"  ✅ Sitio creado con {len(modifications)} modificaciones: {site.name}")
                else:
                    print(f"  ✅ Sitio creado: {site.name}")

                sites_created += 1

            except Exception as e:
                print(f"  ❌ Error al crear {site_data.get('name', 'desconocido')}: {str(e)}")
                db.session.rollback()
                continue

        db.session.commit()

        total_sites = db.session.execute(select(HistoricSite)).scalars().unique().all()
        print(f"\n📊 Sitios nuevos creados: {sites_created}")
        print(f"📊 Total sitios en BD: {len(total_sites)}")

        # ============================================
        # CREAR DATOS NUEVOS: REVIEW STATUSES, REVIEWS E IMÁGENES
        # ============================================

        # 1. Crear estados de reseñas y usuarios
        print("\n📝 Creando estados de reseñas...")
        review_statuses = create_review_statuses()
        print("\n👥 Creando usuarios públicos...")
        public_users = create_public_users()

        # 2. Obtener sitios históricos
        from app.database.models.historic_site import HistoricSite
        all_sites = db.session.execute(select(HistoricSite)).scalars().unique().all()

        # 3. Crear reseñas con usuarios públicos
        if all_sites and public_users:
            create_reviews(all_sites, public_users)
        else:
            print("  ⚠️  No se pueden crear reseñas: faltan sitios o usuarios públicos")

        # 4. Crear imágenes para sitios históricos
        print("\n🖼️  Creando imágenes para sitios históricos...")
        create_site_images(all_sites)

        # 5. Commit
        db.session.commit()
        print("\n✨ TODOS los datos iniciales creados exitosamente")

        return True

    except Exception as e:
        print(f"\n❌ Error al crear sitios históricos: {e}")
        import traceback
        traceback.print_exc()
        db.session.rollback()
        return False

def generate_modifications_for_site(site, creator_user, creation_date, action_types_dict, all_tag_ids):
    """
    Genera 4 modificaciones predefinidas para cada sitio histórico:
    - 2 registros de 'edit'
    - 1 registro de 'status_change'
    - 1 registro de 'edit'

    Todos realizados por el mismo usuario que creó el sitio.
    """
    from app.database.models.site_history import SiteHistory
    from app.database.models.action_type import ActionType

    modifications = []
    current_date = creation_date

    # Definir las 4 modificaciones en orden
    modification_sequence = [
        {
            'action_type_name': 'edit',
            'description': 'Actualización de descripción breve',
            'days_after': 7
        },
        {
            'action_type_name': 'edit',
            'description': 'Corrección de datos históricos',
            'days_after': 7  # 14 días desde la creación
        },
        {
            'action_type_name': 'status_change',
            'description': 'Actualización del estado de conservación',
            'days_after': 7  # 21 días desde la creación
        },
        {
            'action_type_name': 'edit',
            'description': 'Mejora en la información del sitio',
            'days_after': 7  # 28 días desde la creación
        }
    ]

    for modification_data in modification_sequence:
        # Calcular nueva fecha (incrementar desde la última fecha)
        current_date = current_date + timedelta(days=modification_data['days_after'])

        # No superar la fecha actual
        if current_date > datetime.now(timezone.utc):
            break

        # Obtener o buscar el ActionType
        action_type_name = modification_data['action_type_name']

        if action_type_name not in action_types_dict:
            # Buscar en BD
            action_type = ActionType.find_by_name(action_type_name)
            if action_type:
                action_types_dict[action_type_name] = action_type
            else:
                # Si no existe, crearlo
                action_type = ActionType.create(
                    name=action_type_name,
                    description=f"Modificación de tipo {action_type_name}"
                )
                action_types_dict[action_type_name] = action_type
        else:
            action_type = action_types_dict[action_type_name]

        # Crear entrada de historial usando el método del modelo
        try:
            history_entry = SiteHistory.create(
                site_id=site.id,
                user_id=creator_user.id,
                action_type_id=action_type.id,
                description=modification_data['description']
            )

            # Modificar la fecha manualmente
            history_entry.created_at = current_date
            db.session.flush()

            modifications.append(history_entry)

        except Exception as e:
            print(f"    ⚠️  Error al crear historial para {site.name}: {str(e)}")
            continue

    return modifications

def _get_random_tags(tag_ids, preferred_tag_names):
    """Helper para obtener IDs de tags, priorizando los nombres preferidos"""
    from app.database.models.tag import Tag
    from sqlalchemy import select

    result_ids = []

    for tag_name in preferred_tag_names:
        tag = db.session.execute(
            select(Tag).where(Tag.name == tag_name)
        ).scalar_one_or_none()

        if tag:
            result_ids.append(tag.id)

    if len(result_ids) < 3 and tag_ids:
        available_ids = [tid for tid in tag_ids if tid not in result_ids]
        additional_count = min(3 - len(result_ids), len(available_ids))
        result_ids.extend(random.sample(available_ids, additional_count))

    return result_ids


def reset_database():
    """PELIGRO: Borra toda la base de datos y la recrea desde cero"""
    try:
        print("ATENCIÓN: Borrando toda la base de datos...")

        from app.database.models import user, tag, historic_site, feature_flag, province, city

        db.drop_all()
        print("Todas las tablas borradas")

        db.create_all()
        print("Todas las tablas recreadas")

        create_initial_data()

        print("Base de datos reseteada completamente")
        return True

    except Exception as e:
        print(f"Error al resetear base de datos: {e}")
        db.session.rollback()
        raise


# ===================================================================
# SEEDERS PARA REVIEWS E IMÁGENES
# AGREGAR ESTAS FUNCIONES AL ARCHIVO seeds.py
# ===================================================================

def create_review_statuses():
    """Crea los estados de reseñas"""
    from app.database.models.review_status import ReviewStatus

    print("\n📝 Creando estados de reseñas...")

    statuses_data = [
        {'name': 'pendiente'},
        {'name': 'aceptada'},
        {'name': 'rechazada'}
    ]

    statuses = {}
    for status_data in statuses_data:
        stmt = select(ReviewStatus).where(ReviewStatus.name == status_data['name'])
        existing_status = db.session.execute(stmt).scalar_one_or_none()

        if not existing_status:
            status = ReviewStatus(**status_data)
            db.session.add(status)
            statuses[status_data['name']] = status
            print(f"  ✅ Estado de reseña creado: {status_data['name']}")
        else:
            statuses[status_data['name']] = existing_status
            print(f"  ⭐ Estado de reseña ya existe: {status_data['name']}")

    db.session.flush()
    return statuses


def create_reviews(historic_sites, public_users):
    """
    Crea reseñas de ejemplo para los sitios históricos

    Args:
        historic_sites: Lista de sitios históricos
        public_users: Lista de usuarios públicos
    """
    from app.database.models.review import Review
    from app.database.models.review_status import ReviewStatus

    print("\n⭐ Creando reseñas de ejemplo...")

    # Obtener estados
    pending_status = ReviewStatus.find_by_name('pendiente')
    accepted_status = ReviewStatus.find_by_name('aceptada')
    rejected_status = ReviewStatus.find_by_name('rechazada')

    if not all([pending_status, accepted_status, rejected_status]):
        print("  ❌ Error: Estados de reseñas no encontrados")
        return False

    # Comentarios de ejemplo
    comments_pool = [
        "Un lugar absolutamente fascinante con una historia increíble. La arquitectura es impresionante y te transporta a otra época. Definitivamente vale la pena visitarlo.",
        "Excelente sitio histórico, muy bien conservado. La visita guiada fue muy informativa y el personal muy amable. Lo recomiendo ampliamente para toda la familia.",
        "Me encantó visitar este lugar. Las vistas son espectaculares y aprendes mucho sobre la historia local. Es un must-see si estás en la zona.",
        "Buen lugar para conocer la historia de la región. Aunque podría estar mejor señalizado, la experiencia general fue muy positiva y educativa.",
        "Increíble experiencia cultural. El sitio está muy bien mantenido y se nota el esfuerzo de conservación. Los guías son muy conocedores del tema.",
        "Un poco decepcionante. Esperaba más información histórica y mejores instalaciones. Sin embargo, el lugar en sí tiene mucho potencial.",
        "Lugar hermoso con gran valor histórico. Perfecto para pasar la tarde y tomar fotografías. La entrada es accesible y hay facilidades para visitantes.",
        "Muy recomendable para los amantes de la historia. El sitio está cargado de historias fascinantes y la atmósfera es única. Volveré sin duda.",
        "Buena experiencia en general, aunque las instalaciones necesitan algunas mejoras. El valor histórico del sitio es indiscutible y merece ser visitado.",
        "Simplemente maravilloso. Cada rincón cuenta una historia y la preservación es ejemplar. Un tesoro que debemos cuidar entre todos.",
        "Interesante desde el punto de vista histórico, pero la presentación podría mejorar. Aún así, es un lugar que vale la pena conocer al menos una vez.",
        "Excelente para una salida educativa. Los niños disfrutaron mucho y aprendieron bastante sobre nuestra historia. Muy bien organizado el recorrido.",
        "Un sitio con mucha historia que contar. La conservación podría ser mejor en algunas áreas, pero en general es una visita que vale la pena hacer.",
        "Impresionante sitio histórico que refleja la riqueza cultural de nuestra región. La visita fue enriquecedora y muy bien documentada.",
        "Lugar tranquilo y lleno de historia. Ideal para desconectar y aprender. Las explicaciones son claras y el entorno es muy agradable.",
    ]

    rejection_reasons = [
        "Contenido inapropiado u ofensivo",
        "Información falsa o engañosa sobre el sitio",
        "Reseña que no aporta valor informativo",
        "Lenguaje inadecuado o spam",
        "Comentario fuera de contexto del sitio histórico"
    ]

    reviews_created = 0

    # Convertir a lista si es necesario
    if isinstance(public_users, dict):
        user_list = list(public_users.values())
    elif isinstance(public_users, list):
        user_list = public_users
    else:
        print("  ❌ Formato de public_users no válido")
        return False

    if not user_list:
        print("  ❌ No hay usuarios públicos disponibles para crear reseñas")
        return False

    # Crear reseñas para cada sitio (entre 2 y 5 reseñas por sitio)
    for site in historic_sites:
        num_reviews = random.randint(2, 5)

        # Seleccionar usuarios aleatorios sin repetir
        selected_users = random.sample(
            user_list,
            min(num_reviews, len(user_list))
        )

        for user in selected_users:
            # Verificar que no exista ya una reseña de este usuario para este sitio
            existing_review = Review.find_by_user_and_site(user.id, site.id)
            if existing_review:
                continue

            # Distribuir estados: 60% aceptadas, 25% pendientes, 15% rechazadas
            rand = random.random()
            if rand < 0.60:
                status = accepted_status
                rating = random.randint(3, 5)  # Ratings más altos para aceptadas
                rejection_reason = None
            elif rand < 0.85:
                status = pending_status
                rating = random.randint(2, 5)
                rejection_reason = None
            else:
                status = rejected_status
                rating = random.randint(1, 3)  # Ratings más bajos para rechazadas
                rejection_reason = random.choice(rejection_reasons)

            comment = random.choice(comments_pool)

            try:
                review = Review(
                    rating=rating,
                    comment=comment,
                    public_user_id=user.id,
                    historic_site_id=site.id,
                    status_id=status.id
                )

                if rejection_reason:
                    review.rejection_reason = rejection_reason

                # Crear fecha aleatoria entre la creación del sitio y ahora
                days_after_site = random.randint(1, 60)
                review_date = site.created_at + timedelta(days=days_after_site)

                # No superar la fecha actual
                if review_date > datetime.now(timezone.utc):
                    review_date = datetime.now(timezone.utc) - timedelta(days=random.randint(1, 30))

                review.created_at = review_date
                review.updated_at = review_date

                db.session.add(review)
                reviews_created += 1

            except Exception as e:
                print(f"  ⚠️  Error al crear reseña para {site.name}: {str(e)}")
                continue

    db.session.flush()
    print(f"  ✅ {reviews_created} reseñas creadas exitosamente")
    return True


def create_site_images(historic_sites):
    """
    Crea imágenes de ejemplo para los sitios históricos

    Args:
        historic_sites: Lista de sitios históricos
    """
    from app.database.models.site_image import SiteImage

    print("\n🖼️  Creando imágenes de ejemplo para sitios...")

    # URLs de imágenes de ejemplo (puedes usar placeholders o URLs reales)
    image_base_urls = [
        "https://images.unsplash.com/photo-1555881400-74d7acaacd8b",  # Arquitectura histórica
        "https://images.unsplash.com/photo-1564760055775-d63b17a55c44",  # Monumento
        "https://images.unsplash.com/photo-1566073771259-6a8506099945",  # Sitio histórico
        "https://images.unsplash.com/photo-1518709268805-4e9042af9f23",  # Castillo
        "https://images.unsplash.com/photo-1533929736458-ca588d08c8be",  # Ruinas
        "https://images.unsplash.com/photo-1431274172761-fca41d930114",  # Arquitectura clásica
        "https://images.unsplash.com/photo-1513635269975-59663e0ac1ad",  # Lugar histórico
    ]

    descriptions_pool = [
        "Vista principal del sitio",
        "Detalle arquitectónico destacado",
        "Vista panorámica del conjunto",
        "Interior del edificio principal",
        "Fachada lateral del monumento",
        "Vista desde el exterior",
        "Detalle de elementos decorativos",
        "Vista nocturna del sitio",
        "Perspectiva aérea",
        "Entrada principal",
    ]

    images_created = 0

    for site in historic_sites:
        # Cada sitio tendrá entre 3 y 7 imágenes
        num_images = random.randint(3, 7)

        for i in range(num_images):
            # Seleccionar URL aleatoria con parámetros únicos
            base_url = random.choice(image_base_urls)
            # Agregar parámetros para hacer URLs únicas
            url = f"{base_url}?w=800&h=600&fit=crop&site={site.id}&img={i}"

            description = random.choice(descriptions_pool)

            # La primera imagen será siempre la portada
            is_cover = (i == 0)

            try:
                image = SiteImage(
                    title=f"Imagen {i + 1}",
                    url=url,
                    description=description,
                    display_order=i,
                    is_cover=is_cover,
                    historic_site_id=site.id
                )

                # Fecha de creación aleatoria después de la creación del sitio
                days_after_site = random.randint(0, 30)
                image_date = site.created_at + timedelta(days=days_after_site)

                if image_date > datetime.now(timezone.utc):
                    image_date = datetime.now(timezone.utc)

                image.created_at = image_date
                image.updated_at = image_date

                db.session.add(image)
                images_created += 1

            except Exception as e:
                print(f"  ⚠️  Error al crear imagen para {site.name}: {str(e)}")
                continue

    db.session.flush()
    print(f"  ✅ {images_created} imágenes creadas exitosamente")
    return True


def create_public_users():
    """Crea usuarios públicos de ejemplo"""
    from app.database.models.public_user import PublicUser

    print("\n👥 Creando usuarios públicos...")

    # Lista de usuarios con emails de dominios válidos
    users_data = [
        {"name": "María González", "email": "maria.gonzalez@gmail.com"},
        {"name": "Juan Pérez", "email": "juan.perez@gmail.com"},
        {"name": "Ana Martínez", "email": "ana.martinez@hotmail.com"},
        {"name": "Carlos Rodríguez", "email": "carlos.rodriguez@gmail.com"},
        {"name": "Laura Fernández", "email": "laura.fernandez@yahoo.com"},
        {"name": "Diego López", "email": "diego.lopez@gmail.com"},
        {"name": "Sofía García", "email": "sofia.garcia@outlook.com"},
        {"name": "Miguel Sánchez", "email": "miguel.sanchez@gmail.com"},
        {"name": "Valentina Díaz", "email": "valentina.diaz@hotmail.com"},
        {"name": "Mateo Romero", "email": "mateo.romero@gmail.com"},
        {"name": "Camila Torres", "email": "camila.torres@yahoo.com"},
        {"name": "Santiago Ruiz", "email": "santiago.ruiz@gmail.com"},
        {"name": "Isabella Moreno", "email": "isabella.moreno@outlook.com"},
        {"name": "Sebastián Castro", "email": "sebastian.castro@gmail.com"},
        {"name": "Martina Ortiz", "email": "martina.ortiz@hotmail.com"},
        {"name": "Lucas Silva", "email": "lucas.silva@gmail.com"},
        {"name": "Emma Ramírez", "email": "emma.ramirez@yahoo.com"},
        {"name": "Benjamín Flores", "email": "benjamin.flores@gmail.com"},
        {"name": "Lucía Vega", "email": "lucia.vega@outlook.com"},
        {"name": "Nicolás Mendoza", "email": "nicolas.mendoza@gmail.com"},
        {"name": "Mía Herrera", "email": "mia.herrera@hotmail.com"},
        {"name": "Thiago Vargas", "email": "thiago.vargas@gmail.com"},
        {"name": "Catalina Medina", "email": "catalina.medina@yahoo.com"},
        {"name": "Agustín Núñez", "email": "agustin.nunez@gmail.com"},
        {"name": "Victoria Cruz", "email": "victoria.cruz@outlook.com"},
        {"name": "Felipe Gutiérrez", "email": "felipe.gutierrez@gmail.com"},
        {"name": "Renata Jiménez", "email": "renata.jimenez@hotmail.com"},
        {"name": "Joaquín Morales", "email": "joaquin.morales@gmail.com"},
        {"name": "Julieta Reyes", "email": "julieta.reyes@yahoo.com"},
        {"name": "Tomás Campos", "email": "tomas.campos@gmail.com"},
    ]

    # Avatares de ejemplo (URLs de servicios de avatares aleatorios)
    avatar_services = [
        "https://api.dicebear.com/7.x/avataaars/svg?seed=",
        "https://api.dicebear.com/7.x/bottts/svg?seed=",
        "https://api.dicebear.com/7.x/personas/svg?seed=",
        "https://ui-avatars.com/api/?name=",
    ]

    public_users_created = []

    for user_data in users_data:
        name = user_data["name"]
        email = user_data["email"]

        # Verificar si ya existe
        existing = PublicUser.find_by_email(email)
        if existing:
            print(f"  ⭐ Usuario público ya existe: {name}")
            public_users_created.append(existing)
            continue

        # Generar avatar aleatorio
        avatar_service = random.choice(avatar_services)
        avatar_seed = name.replace(" ", "+")
        avatar = f"{avatar_service}{avatar_seed}"

        try:
            public_user = PublicUser.create(
                name=name,
                email=email,
                avatar=avatar
            )

            public_users_created.append(public_user)
            print(f"  ✅ Usuario público creado: {name} ({email})")

        except Exception as e:
            print(f"  ⚠️  Error al crear usuario público {name}: {str(e)}")
            continue

    print(f"\n📊 Total usuarios públicos: {len(public_users_created)}")

    return public_users_created