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
            ('historic_site_destroy', 'Eliminar sitio histórico'),
            ('historic_site_export', 'Exportar sitios históricos'),
            ('historic_site_history_index', 'Ver historial de sitios históricos'),
            ('historic_site_validate', 'Ver los sitios históricos pendientes de validación'),
            ('historic_site_approve', 'Aprobar validacion de sitio histórico'),
            ('historic_site_reject', 'Rechazar validacion de sitio histórico'),

            # Tags
            ('tag_index', 'Listar tags'),
            ('tag_create', 'Crear tag'),
            ('tag_update', 'Actualizar tag'),
            ('tag_destroy', 'Eliminar tag'),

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
            ('Usuario público', 'Usuario con acceso limitado al portal público'),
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
            'Usuario público': [],
            'Editor': [
                'historic_site_index', 'historic_site_show', 'historic_site_create',
                'historic_site_update', 'historic_site_validate', 'historic_site_approve',
                'historic_site_reject', 'tag_index', 'tag_create', 'tag_update',
                'tag_destroy', 'historic_site_history_index'
            ],
            'Administrador': [
                'user_index', 'user_show', 'user_create', 'user_update', 'user_destroy', 'user_block', 'user_unblock',
                'historic_site_index', 'historic_site_show', 'historic_site_create',
                'historic_site_update', 'historic_site_destroy', 'historic_site_export',
                'tag_index', 'tag_create', 'tag_update', 'tag_destroy',
                'historic_site_history_index', 'historic_site_validate',
                'historic_site_approve', 'historic_site_reject',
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

        # Usuario público de ejemplo
        stmt = select(User).where(User.email == 'usuario@publico.com')
        if not db.session.execute(stmt).scalar_one_or_none():
            public_role = roles['Usuario público']
            public_user = User(
                email='usuario@publico.com',
                first_name='Usuario',
                last_name='Público',
                password='User123456',
                role_id=public_role.id
            )
            db.session.add(public_user)
            print("  ✅ Usuario Público creado: usuario@publico.com")
        else:
            print("  ⭐ Usuario Público ya existe: usuario@publico.com")

        # Generar 57 usuarios adicionales
        print("\n  📊 Generando usuarios adicionales...")

        nombres = [
            'Juan', 'María', 'Carlos', 'Ana', 'Luis', 'Carmen', 'José', 'Laura',
            'Miguel', 'Isabel', 'Pedro', 'Rosa', 'Antonio', 'Elena', 'Francisco',
            'Patricia', 'Manuel', 'Lucía', 'Javier', 'Marta', 'Daniel', 'Sara',
            'Rafael', 'Paula', 'Ángel', 'Cristina', 'Sergio', 'Natalia', 'Alberto',
            'Silvia', 'Roberto', 'Andrea', 'Fernando', 'Beatriz', 'Alejandro',
            'Raquel', 'Jorge', 'Mónica', 'Enrique', 'Pilar', 'Andrés', 'Teresa',
            'Rubén', 'Nuria', 'Adrián', 'Eva', 'Víctor', 'Diana', 'Pablo',
            'Rocío', 'Diego', 'Alicia', 'Iván', 'Irene', 'Óscar', 'Clara',
            'Marcos'
        ]

        apellidos = [
            'García', 'Rodríguez', 'Martínez', 'López', 'González', 'Pérez',
            'Sánchez', 'Ramírez', 'Torres', 'Flores', 'Rivera', 'Gómez',
            'Díaz', 'Cruz', 'Morales', 'Reyes', 'Gutiérrez', 'Ortiz',
            'Jiménez', 'Hernández', 'Ruiz', 'Mendoza', 'Álvarez', 'Castillo',
            'Romero', 'Herrera', 'Medina', 'Aguilar', 'Vargas', 'Castro',
            'Ramos', 'Silva', 'Moreno', 'Muñoz', 'Delgado', 'Rojas',
            'Marín', 'Navarro', 'Vega', 'Bravo', 'Molina', 'Campos',
            'Cortés', 'Vázquez', 'Contreras', 'Espinoza', 'Pacheco', 'Santana',
            'Domínguez', 'Guerrero', 'Peña', 'León', 'Suárez', 'Cabrera',
            'Soto', 'Núñez', 'Lara'
        ]

        dominios = ['gmail.com', 'yahoo.com', 'outlook.com', 'hotmail.com']

        roles_distribucion = (
                ['Administrador'] * 1 +
                ['Editor'] * 2 +
                ['Usuario público'] * 4
        )

        usuarios_creados = 0
        for i in range(7):
            dominio = dominios[i % len(dominios)]
            email = f'usuario{i + 1}@{dominio}'

            stmt = select(User).where(User.email == email)
            if not db.session.execute(stmt).scalar_one_or_none():
                nombre = nombres[i % len(nombres)]
                apellido = apellidos[i % len(apellidos)]
                rol_nombre = roles_distribucion[i]

                # Contraseña segura pero memorable: NombreApellido2024!
                password = f'PasswordUser'

                nuevo_usuario = User(
                    email=email,
                    first_name=nombre,
                    last_name=apellido,
                    password=password,
                    role_id=roles[rol_nombre].id
                )
                db.session.add(nuevo_usuario)
                usuarios_creados += 1

        if usuarios_creados > 0:
            print(f"  ✅ {usuarios_creados} usuarios adicionales creados")
        else:
            print("  ⭐ Todos los usuarios adicionales ya existen")

        print(f"\n  📈 Total de usuarios en el sistema: 60")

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
    """Crea sitios históricos con fechas variadas y registros de historial"""
    try:
        from app.database.models.historic_site import HistoricSite
        from app.database.models.user import User
        from app.database.models.tag import Tag
        from app.database.models.action_type import ActionType

        print("\n🏛️ Creando sitios históricos con historial...")

        # Obtener usuarios para asignar como creadores y modificadores
        users = db.session.execute(select(User)).scalars().all()
        if not users:
            print("❌ No hay usuarios disponibles")
            return False

        # Obtener tags existentes
        tags = db.session.execute(select(Tag)).scalars().all()
        tag_ids = [tag.id for tag in tags]

        # Obtener action types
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
                'name': 'Palacio Barolo',
                'brief_description': 'Edificio inspirado en la Divina Comedia de Dante',
                'full_description': 'El Palacio Barolo fue diseñado por el arquitecto italiano Mario Palanti inspirándose en la Divina Comedia. Con 100 metros de altura, fue el edificio más alto de Sudamérica en su época.',
                'city': 'Monserrat',
                'province': 'Ciudad Autónoma de Buenos Aires',
                'latitude': -34.6095,
                'longitude': -58.3859,
                'conservation_status': 'Bueno',
                'category': 'Arquitectura',
                'inauguration_year': 1923,
                'is_visible': False,  # Pendiente de validación
                'tag_names': ['Italiano', 'Siglo XX', 'Patrimonio cultural'],
                'days_ago': 1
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

                # También modificar la fecha del registro de historial de creación
                if site.history:
                    site.history[0].created_at = creation_date

                db.session.flush()

                # Agregar modificaciones al historial (mismo usuario creador)
                modifications = generate_modifications_for_site(
                    site, creator, creation_date, action_types_dict, tag_ids
                )

                for mod in modifications:
                    db.session.flush()

                sites_created += 1
                print(f"  ✅ Sitio creado con historial: {site_data['name']}")

            except Exception as e:
                print(f"  ❌ Error al crear {site_data['name']}: {str(e)}")
                db.session.rollback()
                continue

        db.session.commit()

        total_sites = db.session.execute(select(HistoricSite)).scalars().all()
        print(f"\n📊 Sitios nuevos creados: {sites_created}")
        print(f"📊 Total sitios en BD: {len(total_sites)}")

        return True

    except Exception as e:
        print(f"\n❌ Error al crear sitios históricos: {e}")
        import traceback
        traceback.print_exc()
        db.session.rollback()
        return False


def generate_modifications_for_site(site, creator_user, creation_date, action_types_dict, all_tag_ids):
    """Genera modificaciones aleatorias para un sitio histórico realizadas por el mismo usuario creador"""
    from app.database.models.site_history import SiteHistory

    modifications = []
    current_date = creation_date

    # Número aleatorio de modificaciones (1 a 5)
    num_modifications = random.randint(1, 5)

    modification_types = [
        'name_changed',
        'brief_description_changed',
        'conservation_status_changed',
        'tags_changed',
        'is_visible_changed'
    ]

    for i in range(num_modifications):
        # Avanzar entre 3 y 30 días
        days_forward = random.randint(3, 30)
        current_date = current_date + timedelta(days=days_forward)

        # No superar la fecha actual
        if current_date > datetime.now(timezone.utc):
            break

        # Usar el mismo usuario creador para las modificaciones
        modifier = creator_user

        # Seleccionar tipo de modificación
        mod_type = random.choice(modification_types)

        # Crear o buscar el action type
        if mod_type not in action_types_dict:
            from app.database.models.action_type import ActionType
            action_type = ActionType.create(
                name=mod_type,
                description=f"Cambio en {mod_type.replace('_', ' ')}"
            )
            action_types_dict[mod_type] = action_type
        else:
            action_type = action_types_dict[mod_type]

        # Generar descripción según el tipo
        description = generate_modification_description(mod_type, site)

        # Crear entrada de historial
        history_entry = SiteHistory.create(
            site_id=site.id,
            user_id=modifier.id,
            action_type_id=action_type.id,
            description=description
        )

        # Modificar la fecha
        history_entry.created_at = current_date

        modifications.append(history_entry)

    return modifications


def generate_modification_description(mod_type, site):
    """Genera descripciones realistas para cada tipo de modificación"""

    descriptions = {
        'name_changed': [
            f"'{site.name}' → '{site.name} (actualizado)'",
            f"Corrección ortográfica en el nombre",
            f"Actualización del nombre oficial"
        ],
        'brief_description_changed': [
            f"Descripción actualizada con mayor detalle",
            f"Corrección de información histórica",
            f"Mejora en la redacción"
        ],
        'conservation_status_changed': [
            f"'Bueno' → 'Regular'",
            f"'Regular' → 'Bueno'",
            f"'Malo' → 'Regular'"
        ],
        'tags_changed': [
            f"Se agregaron tags: Colonial, Arquitectura religiosa",
            f"Se removió tag: Industrial",
            f"Actualización de categorización"
        ],
        'is_visible_changed': [
            f"False → True",
            f"True → False",
            f"Publicación aprobada"
        ]
    }

    return random.choice(descriptions.get(mod_type, ["Modificación realizada"]))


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