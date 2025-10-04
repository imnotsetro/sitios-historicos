from app.database.database import db
from sqlalchemy import select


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
            {
                'name': 'Bueno'
            },
            {
                'name': 'Regular'
            },
            {
                'name': 'Malo'
            }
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
            {
                'name': 'Arquitectura'
            },
            {
                'name': 'Infraestructura'
            },
            {
                'name': 'Sitio arqueológico'
            },
            {
                'name': 'Monumento'
            },
            {
                'name': 'Sitio cultural'
            },
            {
                'name': 'Sitio religioso'
            }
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
            {
                'name': 'create',
                'description': 'Creación de un nuevo sitio histórico'
            },
            {
                'name': 'edit',
                'description': 'Modificación de datos de un sitio histórico'
            },
            {
                'name': 'delete',
                'description': 'Eliminación de un sitio histórico'
            },
            {
                'name': 'status_change',
                'description': 'Cambio en el estado de conservación'
            },
            {
                'name': 'tags_change',
                'description': 'Modificación de las etiquetas asociadas'
            },
            {
                'name': 'images_change',
                'description': 'Modificación de las imágenes del sitio'
            },
            {
                'name': 'visibility_change',
                'description': 'Cambio en la visibilidad pública del sitio'
            }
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
            # ✅ SQLAlchemy 2.0+ sintaxis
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

        # Flush para obtener IDs de permisos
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
            # ✅ SQLAlchemy 2.0+ sintaxis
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

        # Flush para obtener IDs de roles
        db.session.flush()

        # ============================================================================
        # 6. ASIGNAR PERMISOS A ROLES
        # ============================================================================
        print("\n🔗 Asignando permisos a roles...")

        role_permissions_mapping = {
            'Usuario público': [
                # Los usuarios públicos no tienen permisos en la aplicación privada
            ],
            'Editor': [
                'historic_site_index', 'historic_site_show', 'historic_site_create', 'historic_site_update', 'historic_site_validate', 'historic_site_approve', 'historic_site_reject',
                'tag_index', 'tag_create', 'tag_update', 'tag_destroy',
                'historic_site_history_index'
            ],
            'Administrador': [
                # Todos los permisos excepto feature flags
                'user_index', 'user_show', 'user_create', 'user_update', 'user_destroy',
                'historic_site_index', 'historic_site_show', 'historic_site_create', 'historic_site_update', 'historic_site_destroy', 'historic_site_export',
                'tag_index', 'tag_create', 'tag_update', 'tag_destroy',
                'historic_site_history_index', 'historic_site_validate', 'historic_site_approve', 'historic_site_reject',
            ]
        }

        # Asignar permisos a cada rol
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
        # 8. CREAR USUARIOS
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
                password='admin123456',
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
                password='admin123',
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
                password='editor123',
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
                password='user123',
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

        # Dominios válidos para usar en emails de prueba
        dominios = ['gmail.com', 'yahoo.com', 'outlook.com', 'hotmail.com']

        # Distribuir roles: 10 Administradores, 20 Editores, 27 Usuarios públicos
        roles_distribucion = (
                ['Administrador'] * 10 +
                ['Editor'] * 20 +
                ['Usuario público'] * 27
        )

        usuarios_creados = 0
        for i in range(57):
            dominio = dominios[i % len(dominios)]
            email = f'usuario{i + 1}@{dominio}'

            stmt = select(User).where(User.email == email)
            if not db.session.execute(stmt).scalar_one_or_none():
                nombre = nombres[i % len(nombres)]
                apellido = apellidos[i % len(apellidos)]
                rol_nombre = roles_distribucion[i]

                nuevo_usuario = User(
                    email=email,
                    first_name=nombre,
                    last_name=apellido,
                    password=f'user{i + 1}123',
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
        print("\n🏷️  Creando tags iniciales...")

        from app.database.models.tag import Tag

        tags_data = [
            'Colonial',
            'Arquitectura religiosa',
            'Monumento histórico',
            'Siglo XIX',
            'Siglo XX',
            'Guerra de la Independencia',
            'Patrimonio cultural',
            'Arte colonial',
            'Neoclásico',
            'Neogótico',
            'Art Déco',
            'Barroco',
            'Renacentista',
            'Modernismo',
            'Industrial',
            'Ferroviario',
            'Militar',
            'Educativo',
            'Gubernamental',
            'Teatros',
            'Museos',
            'Plazas',
            'Parques históricos',
            'Cementerios históricos',
            'Puentes históricos',
            'Estaciones de tren',
            'Fortalezas',
            'Iglesias',
            'Catedrales',
            'Capillas',
            'Conventos',
            'Palacios',
            'Casonas',
            'Pueblos originarios',
            'Arqueología',
            'Sitio precolombino',
            'Petroglifos',
            'Ruinas jesuíticas',
            'Inmigración',
            'Italiano',
            'Español',
            'Francés',
            'Alemán',
            'Británico',
            'Revolución de Mayo',
            'Época de Rosas',
            'Generación del 80',
            'Peronismo histórico',
            'Dictadura militar',
            'Guerra de Malvinas'
        ]

        tags_created = 0
        for tag_name in tags_data:
            tag = Tag.get_or_create(tag_name)

            if tag.id is None:  # Nuevo tag
                tags_created += 1
                if tags_created % 10 == 0:
                    print(f"  {tags_created} tags procesados...")

        db.session.flush()

        total_tags = db.session.execute(select(Tag)).scalars().all()
        print(f"  ✅ Tags nuevos creados: {tags_created}")
        print(f"  📊 Total tags en BD: {len(total_tags)}")

        # ============================================================================
        # 11. CREAR SITIOS HISTÓRICOS
        # ============================================================================
        print("\n🏛️ Creando sitios históricos...")
        create_historic_sites()

        # ============================================================================
        # 12. COMMIT FINAL
        # ============================================================================
        db.session.commit()

        print("\n✅ ¡Datos iniciales creados correctamente!")
        print("\n👥 Usuarios disponibles:")
        print("   🔧 System Admin: system@admin.com / admin123456 (acceso total)")
        print("   ⚙️ Administrador: admin@sistema.com / admin123")
        print("   📝 Editor: editor@sistema.com / editor123")
        print("   👤 Público: usuario@publico.com / user123")

        print(f"\n📊 Estadísticas:")
        print(f"   - Permisos: {len(permissions)} creados")
        print(f"   - Roles: {len(roles)} creados")
        print(f"   - Feature Flags: {len(feature_flags_data)} creados")

        # ✅ SQLAlchemy 2.0+ sintaxis para count
        user_count = db.session.execute(select(User)).scalars().all()
        print(f"   - Usuarios: {len(user_count)} en total")

        return True

    except Exception as e:
        print(f"\n❌ Error al crear datos iniciales: {e}")
        print(f"🔍 Tipo de error: {type(e).__name__}")

        # Hacer rollback de la transacción
        db.session.rollback()

        # Imprimir traceback completo para debugging
        import traceback
        print("\n🐛 Traceback completo:")
        traceback.print_exc()

        # Re-lanzar la excepción
        raise


def create_argentina_provinces_and_cities():
    """Crea todas las provincias de Argentina y sus principales ciudades"""

    try:
        from app.database.models.province import Province
        from app.database.models.city import City

        # Datos de provincias y ciudades de Argentina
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
            "Catamarca": [
                "San Fernando del Valle de Catamarca", "Andalgalá", "Belén", "Santa María", "Tinogasta",
                "Recreo", "Valle Viejo", "Fray Mamerto Esquiú", "La Paz", "Pomán",
                "Ancasti", "El Alto", "Paclín", "Antofagasta de la Sierra", "Fiambalá",
                "Londres", "Aconquija", "Capayán", "Hualfín", "Poman",
                "Saujil", "Tapso", "Icaño", "Corral Quemado", "Mutquín"
            ],
            "Chaco": [
                "Resistencia", "Barranqueras", "Fontana", "Puerto Vilelas", "Presidencia Roque Sáenz Peña",
                "Villa Ángela", "Charata", "General José de San Martín", "Machagai", "Quitilipi",
                "Las Breñas", "Villa Berthet", "Coronel Du Graty", "Corzuela", "General Pinedo",
                "Hermoso Campo", "La Tigra", "Lapachito", "Makallé", "Margarita Belén",
                "Napenay", "Puerto Bermejo", "Taco Pozo", "Tres Isletas", "Villa Río Bermejito"
            ],
            "Chubut": [
                "Rawson", "Comodoro Rivadavia", "Puerto Madryn", "Trelew", "Esquel",
                "Dolavon", "Gaiman", "Puerto Pirámides", "El Bolsón", "Cholila",
                "El Maitén", "Tecka", "José de San Martín", "Río Mayo", "Sarmiento",
                "Camarones", "Rada Tilly", "Lago Puelo", "Epuyén", "El Hoyo",
                "Cushamen", "Languiñeo", "Paso de Indios", "Telsen", "Gastre"
            ],
            "Córdoba": [
                "Córdoba", "Villa Carlos Paz", "Río Cuarto", "San Francisco", "Villa María",
                "Alta Gracia", "La Falda", "Jesús María", "Bell Ville", "Marcos Juárez",
                "Villa Nueva", "Villa Allende", "La Calera", "Cosquín", "Cruz del Eje",
                "Laboulaye", "Villa Dolores", "Arroyito", "Morteros", "Las Varillas",
                "General Cabrera", "Huinca Renancó", "Río Tercero", "Villa del Rosario", "Dean Funes"
            ],
            "Corrientes": [
                "Corrientes", "Goya", "Paso de los Libres", "Mercedes", "Curuzú Cuatiá",
                "Esquina", "Monte Caseros", "Saladas", "Santo Tomé", "Bella Vista",
                "Ituzaingó", "Alvear", "Sauce", "La Cruz", "Virasoro",
                "Colonia Liebig", "Gobernador Martínez", "Itatí", "Empedrado", "San Roque",
                "Felipe Yofre", "Chavarría", "Perugorría", "Carolina", "Yofre"
            ],
            "Entre Ríos": [
                "Paraná", "Concordia", "Gualeguaychú", "Uruguay", "Gualeguay",
                "Victoria", "Diamante", "La Paz", "Villaguay", "Federal",
                "Chajarí", "San Salvador", "Colón", "Concepción del Uruguay", "Crespo",
                "Nogoyá", "Bovril", "Hasenkamp", "Hernández", "Lucas González",
                "Maciá", "Rosario del Tala", "Santa Elena", "Seguí", "Villa Elisa"
            ],
            "Formosa": [
                "Formosa", "Clorinda", "Pirané", "Ibarreta", "El Colorado",
                "Laguna Blanca", "Ingeniero Juárez", "Las Lomitas", "Comandante Fontana", "General Belgrano",
                "Misión Tacaaglé", "Riacho He-Hé", "Estanislao del Campo", "Gran Guardia", "Pozo del Mortero",
                "Villa Dos Trece", "General Mansilla", "San Hilario", "Villa Escolar", "Bartolomé de las Casas",
                "Siete Palmas", "Tres Lagunas", "Buena Vista", "Mayor Vicente Villafañe", "Subteniente Perín"
            ],
            "Jujuy": [
                "San Salvador de Jujuy", "Palpalá", "Libertador General San Martín", "Perico", "San Pedro",
                "Tilcara", "Humahuaca", "La Quiaca", "Abra Pampa", "Purmamarca",
                "El Carmen", "Fraile Pintado", "Calilegua", "Yuto", "Volcán",
                "Maimará", "Uquía", "Tumbaya", "Susques", "Rinconada",
                "Santa Catalina", "Cochinoca", "Casabindo", "Coranzulí", "Valle Grande"
            ],
            "La Pampa": [
                "Santa Rosa", "General Pico", "Toay", "Eduardo Castex", "Realicó",
                "Intendente Alvear", "General Acha", "Macachín", "Victorica", "Ingeniero Luiggi",
                "Villa Mercedes", "Catriló", "Winifreda", "Doblas", "Guatraché",
                "Jacinto Aráuz", "Miguel Cané", "Parera", "Quemú Quemú", "Rancul",
                "Rolón", "Trenel", "Uriburu", "Vértiz", "Lonquimay"
            ],
            "La Rioja": [
                "La Rioja", "Chilecito", "Aimogasta", "Chamical", "Chepes",
                "Villa Unión", "Nonogasta", "Sanagasta", "Famatina", "Campanas",
                "Patquía", "Vinchina", "Villa Castelli", "Milagro", "Tama",
                "Arauco", "Castro Barros", "Coronel Felipe Varela", "General Belgrano", "General Juan Facundo Quiroga",
                "General Lamadrid", "General Ocampo", "General Ángel Vicente Peñaloza", "Independencia",
                "Rosario Vera Peñaloza"
            ],
            "Mendoza": [
                "Mendoza", "Godoy Cruz", "Guaymallén", "Las Heras", "Maipú",
                "San Rafael", "General Alvear", "Malargüe", "Tupungato", "San Martín",
                "Rivadavia", "Junín", "La Paz", "Santa Rosa", "Lavalle",
                "Luján de Cuyo", "San Carlos", "Tunuyán", "Uspallata", "Cacheuta",
                "Potrerillos", "Villa Nueva", "Palmira", "Russell", "Rodeo del Medio"
            ],
            "Misiones": [
                "Posadas", "Oberá", "Eldorado", "Puerto Iguazú", "Apóstoles",
                "Montecarlo", "Garupá", "Leandro N. Alem", "Puerto Rico", "Jardín América",
                "Aristóbulo del Valle", "Campo Grande", "Dos de Mayo", "Gobernador Roca", "Libertad",
                "San Ignacio", "San Pedro", "Santa Ana", "Wanda", "Colonia Wanda",
                "Puerto Libertad", "Puerto Piray", "San Antonio", "Santo Pipó", "Tres Capones"
            ],
            "Neuquén": [
                "Neuquén", "Cipolletti", "Plottier", "Centenario", "San Martín de los Andes",
                "Villa La Angostura", "Zapala", "Cutral Có", "Rincón de los Sauces", "Chos Malal",
                "Junín de los Andes", "Plaza Huincul", "Loncopué", "Picún Leufú", "San Patricio del Chañar",
                "Vista Alegre", "Senillosa", "Añelo", "Buta Ranquil", "Chorriaca",
                "El Cholar", "Las Lajas", "Piedra del Águila", "Villa El Chocón", "Mariano Moreno"
            ],
            "Río Negro": [
                "Viedma", "San Carlos de Bariloche", "General Roca", "Cipolletti", "Villa Regina",
                "Río Colorado", "Allen", "Choele Choel", "Cinco Saltos", "Catriel",
                "El Bolsón", "Villa la Angostura", "Ingeniero Huergo", "Fernández Oro", "General Godoy",
                "Lamarque", "Luis Beltrán", "Mainqué", "Pilcaniyeu", "San Antonio Oeste",
                "Sierra Grande", "Valcheta", "Villa Mascardi", "Comallo", "Dina Huapi"
            ],
            "Salta": [
                "Salta", "San Ramón de la Nueva Orán", "Tartagal", "Metán", "Cafayate",
                "General Güemes", "Joaquín V. González", "Embarcación", "Rosario de Lerma", "El Carmen",
                "Pichanal", "Campo Quijano", "General Mosconi", "Coronel Moldes", "El Galpón",
                "Hipólito Yrigoyen", "Profesor Salvador Mazza", "Aguaray", "Cerrillos", "Chicoana",
                "Coronel Juan Solá", "General Ballivián", "General José de San Martín", "Guachipas", "Iruya"
            ],
            "San Juan": [
                "San Juan", "Rawson", "Chimbas", "Rivadavia", "Santa Lucía",
                "Pocito", "Albardón", "Angaco", "Calingasta", "Capital",
                "Caucete", "Iglesia", "Jáchal", "San Martín", "Sarmiento",
                "Ullum", "Valle Fértil", "Zonda", "Carpintería", "Colangüil",
                "Iglesia", "Jáchal", "Las Flores", "Media Agua", "Rodeo",
            ],
            "San Luis": [
                "San Luis", "Villa Mercedes", "Merlo", "La Toma", "Justo Daract",
                "Tilisarao", "Villa de la Quebrada", "Concarán", "Santa Rosa del Conlara", "Quines",
                "Nueva Galia", "Candelaria", "Arizona", "Bagual", "Balde",
                "Batavia", "Beazley", "Buena Esperanza", "Carolina", "Cortaderas",
                "El Trapiche", "El Volcán", "Fortuna", "Fraga", "Juan Jorba"
            ],
            "Santa Cruz": [
                "Río Gallegos", "Calafate", "Puerto Deseado", "Río Turbio", "Las Heras",
                "Pico Truncado", "Puerto San Julián", "Gobernador Gregores", "28 de Noviembre", "Caleta Olivia",
                "Puerto Santa Cruz", "Comandante Luis Piedrabuena", "El Chaltén", "El Calafate", "Tres Lagos",
                "Hipólito Yrigoyen", "Jaramillo", "Koluel Kaike", "La Esperanza", "Lago Argentino",
                "Lago Posadas", "Las Horquetas", "Los Antiguos", "Perito Moreno", "Puerto Coig"
            ],
            "Santa Fe": [
                "Santa Fe", "Rosario", "Villa Gobernador Gálvez", "Venado Tuerto", "Reconquista",
                "Rafaela", "Villa Constitución", "Esperanza", "Santo Tomé", "San Lorenzo",
                "Casilda", "Firmat", "Cañada de Gómez", "Funes", "Gálvez",
                "Las Parejas", "Pérez", "Roldán", "San Javier", "Sauce Viejo",
                "Totoras", "Villa María", "Capitán Bermúdez", "Coronda", "Frontera"
            ],
            "Santiago del Estero": [
                "Santiago del Estero", "La Banda", "Termas de Río Hondo", "Añatuya", "Quimilí",
                "Frías", "Monte Quemado", "Fernández", "Clodomira", "Villa Ojo de Agua",
                "Campo Gallo", "Bandera", "Suncho Corral", "Tintina", "Nueva Esperanza",
                "Pinto", "Ojo de Agua", "Sumampa", "Villa Atamisqui", "Colonia Dora",
                "Beltrán", "Los Juríes", "Pampa de los Guanacos", "Real Sayana", "Villa Unión"
            ],
            "Tierra del Fuego": [
                "Ushuaia", "Río Grande", "Tolhuin", "Puerto Almanza", "Puerto Williams",
                "Estancia Harberton", "Lago Escondido", "Lago Fagnano", "Paso Garibaldi", "Bahía Lapataia",
                "Canal Beagle", "Estancia María Behety", "Estancia Viamonte", "Cabo San Pablo", "Punta Arenas",
                "Río Chico", "Río Fuego", "Río Ewan", "Cabo Domingo", "Península Mitre",
                "Isla de los Estados", "Puerto Español", "San Sebastián", "Primera Argentina", "Río Claro"
            ],
            "Tucumán": [
                "San Miguel de Tucumán", "Banda del Río Salí", "Yerba Buena", "Tafí Viejo", "Concepción",
                "Aguilares", "Monteros", "Famaillá", "Lules", "Simoca",
                "Bella Vista", "Juan Bautista Alberdi", "La Cocha", "Trancas", "Tafí del Valle",
                "Burruyacú", "Cruz Alta", "Graneros", "Leales", "Río Chico",
                "Chicligasta", "Famabalasto", "Gastona", "Las Talitas", "Villa Mariano Moreno"
            ]
        }

        provinces_created = 0
        cities_created = 0

        for province_name, cities_list in argentina_data.items():
            # Crear o obtener provincia
            province = Province.get_or_create(province_name)

            if province.id is None:  # Nueva provincia
                db.session.flush()  # Para obtener el ID
                provinces_created += 1
                print(f"  Provincia creada: {province_name}")
            else:
                print(f"  Provincia ya existe: {province_name}")

            # Crear ciudades para esta provincia
            for city_name in cities_list:
                city = City.get_or_create(city_name, province.id)

                if city.id is None:  # Nueva ciudad
                    cities_created += 1
                    if cities_created % 50 == 0:  # Log cada 50 ciudades
                        print(f"    {cities_created} ciudades procesadas...")

        print(f"Provincias nuevas: {provinces_created}")
        print(f"Ciudades nuevas: {cities_created}")

        # Verificar totales
        total_provinces = db.session.execute(select(Province)).scalars().all()
        total_cities = db.session.execute(select(City)).scalars().all()

        print(f"Total provincias en BD: {len(total_provinces)}")
        print(f"Total ciudades en BD: {len(total_cities)}")

        return True

    except Exception as e:
        print(f"Error al crear provincias y ciudades: {e}")
        print(f"Tipo de error: {type(e).__name__}")

        # Hacer rollback de la transacción
        db.session.rollback()

        # Imprimir traceback completo para debugging
        import traceback
        print("Traceback completo:")
        traceback.print_exc()

        # Re-lanzar la excepción
        raise


def verify_argentina_data():
    """Verifica que las provincias y ciudades estén correctamente creadas"""

    try:
        from app.database.models.province import Province
        from app.database.models.city import City

        print("Verificando datos de Argentina...")

        # Verificar provincias
        provinces = db.session.execute(select(Province).order_by(Province.name)).scalars().all()
        print(f"Provincias encontradas: {len(provinces)}")

        expected_provinces = 24  # 23 provincias + CABA
        if len(provinces) >= expected_provinces:
            print("Cantidad de provincias correcta")
        else:
            print(f"Se esperaban al menos {expected_provinces} provincias")

        # Verificar ciudades por provincia
        total_cities = 0
        provinces_with_few_cities = []

        for province in provinces:
            cities = City.get_by_province(province.id)
            city_count = len(cities)
            total_cities += city_count

            if city_count < 20:
                provinces_with_few_cities.append(f"{province.name} ({city_count})")

            print(f"   {province.name}: {city_count} ciudades")

        print(f"Total ciudades: {total_cities}")

        if provinces_with_few_cities:
            print(f"Provincias con menos de 20 ciudades:")
            for province_info in provinces_with_few_cities:
                print(f"   - {province_info}")
        else:
            print("Todas las provincias tienen al menos 20 ciudades")

        # Mostrar algunos ejemplos
        print(f"Ejemplos de ciudades:")
        for province in provinces[:3]:  # Primeras 3 provincias
            cities = City.get_by_province(province.id)
            cities_sample = cities[:5]  # Primeras 5 ciudades
            cities_names = [city.name for city in cities_sample]
            print(f"   {province.name}: {', '.join(cities_names)}...")

        print("Verificación completada")
        return True

    except Exception as e:
        print(f"Error en verificación: {e}")
        return False


def reset_database():
    """
    PELIGRO: Borra toda la base de datos y la recrea desde cero
    Solo usar en desarrollo
    """
    try:
        print("ATENCIÓN: Borrando toda la base de datos...")

        # Importar modelos para que SQLAlchemy los reconozca
        from app.database.models import user, tag, historic_site, feature_flag, province, city

        # Borrar todas las tablas
        db.drop_all()
        print("Todas las tablas borradas")

        # Recrear todas las tablas
        db.create_all()
        print("Todas las tablas recreadas")

        # Crear datos iniciales
        create_initial_data()

        print("Base de datos reseteada completamente")
        return True

    except Exception as e:
        print(f"Error al resetear base de datos: {e}")
        db.session.rollback()
        raise


def reset_provinces_and_cities():
    """
    PELIGRO: Borra todas las provincias y ciudades y las recrea
    Solo usar en desarrollo
    """
    try:
        print("ATENCIÓN: Borrando todas las provincias y ciudades...")

        # Borrar todas las ciudades primero (por la FK)
        db.session.execute(db.text("DELETE FROM cities"))
        print("Todas las ciudades borradas")

        # Borrar todas las provincias
        db.session.execute(db.text("DELETE FROM provinces"))
        print("Todas las provincias borradas")

        # Commit de la eliminación
        db.session.commit()

        # Recrear datos
        create_argentina_provinces_and_cities()

        print("Provincias y ciudades reseteadas completamente")
        return True

    except Exception as e:
        print(f"Error al resetear provincias y ciudades: {e}")
        db.session.rollback()
        raise


def verify_initial_data():
    """
    Verifica que los datos iniciales estén correctamente creados
    """
    try:
        from app.database.models.user import User, Role, Permission
        from app.database.models.feature_flag import FeatureFlag
        from app.database.models.province import Province
        from app.database.models.city import City

        print("Verificando datos iniciales...")

        # Verificar usuarios
        users = db.session.execute(select(User)).scalars().all()
        print(f"Usuarios encontrados: {len(users)}")
        for user in users:
            print(f"   - {user.email} ({user.get_role_name()}) {'[SYSTEM ADMIN]' if user.is_system_admin else ''}")

        # Verificar roles
        roles = db.session.execute(select(Role)).scalars().all()
        print(f"Roles encontrados: {len(roles)}")
        for role in roles:
            print(f"   - {role.name}: {len(role.permissions)} permisos")

        # Verificar permisos
        permissions = db.session.execute(select(Permission)).scalars().all()
        print(f"Permisos encontrados: {len(permissions)}")

        # Verificar feature flags
        flags = db.session.execute(select(FeatureFlag)).scalars().all()
        print(f"Feature flags encontrados: {len(flags)}")
        for flag in flags:
            status = "ON" if flag.is_enabled else "OFF"
            print(f"   - {flag.name}: {status}")

        # Verificar provincias y ciudades
        provinces = db.session.execute(select(Province)).scalars().all()
        cities = db.session.execute(select(City)).scalars().all()
        print(f"Provincias encontradas: {len(provinces)}")
        print(f"Ciudades encontradas: {len(cities)}")

        # Verificar permisos de system admin
        stmt = select(User).where(User.email == 'system@admin.com')
        system_admin = db.session.execute(stmt).scalar_one_or_none()

        if system_admin:
            print(f"Verificando System Admin:")
            print(f"   - ¿Puede listar usuarios? {system_admin.has_permission('user_index')}")
            print(f"   - ¿Puede gestionar feature flags? {system_admin.has_permission('feature_flag_update')}")
            print(f"   - ¿Acceso total? {system_admin.is_system_admin}")

        print("Verificación completada")
        return True

    except Exception as e:
        print(f"Error en verificación: {e}")
        return False


def create_historic_sites():
    """Crea sitios históricos de prueba para Argentina"""

    try:
        from app.database.models.historic_site import HistoricSite
        from app.database.models.user import User
        from app.database.models.tag import Tag
        from app.database.models.conservation_status import ConservationStatus
        from app.database.models.site_category import SiteCategory
        from sqlalchemy import select

        print("\n🏛️  Creando sitios históricos...")

        # Obtener usuarios para asignar como creadores
        users = db.session.execute(select(User)).scalars().all()
        if not users:
            print("❌ No hay usuarios disponibles")
            return False

        # Obtener tags existentes
        tags = db.session.execute(select(Tag)).scalars().all()
        tag_ids = [tag.id for tag in tags]

        # Datos de sitios históricos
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
                'is_visible': True,
                'tag_ids': _get_random_tags(tag_ids, ['Colonial', 'Gubernamental', 'Monumento histórico'])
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
                'tag_ids': _get_random_tags(tag_ids, ['Teatros', 'Patrimonio cultural', 'Siglo XX'])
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
                'tag_ids': _get_random_tags(tag_ids, ['Colonial', 'Revolución de Mayo', 'Museos'])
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
                'tag_ids': _get_random_tags(tag_ids, ['Neogótico', 'Catedrales', 'Siglo XX'])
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
                'tag_ids': _get_random_tags(tag_ids, ['Ruinas jesuíticas', 'Patrimonio cultural', 'Colonial'])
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
                'tag_ids': _get_random_tags(tag_ids,
                                                 ['Pueblos originarios', 'Patrimonio cultural', 'Sitio precolombino'])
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
                'tag_ids': _get_random_tags(tag_ids,
                                                 ['Colonial', 'Guerra de la Independencia', 'Monumento histórico'])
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
                'tag_ids': _get_random_tags(tag_ids,
                                                 ['Cementerios históricos', 'Patrimonio cultural', 'Siglo XIX'])
            },
            {
                'name': 'Estancia Jesuitica de Alta Gracia',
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
                'tag_ids': _get_random_tags(tag_ids, ['Ruinas jesuíticas', 'Colonial', 'Museos'])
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
                'tag_ids': _get_random_tags(tag_ids, ['Puentes históricos', 'Ferroviario', 'Industrial'])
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
                'tag_ids': _get_random_tags(tag_ids, ['Barroco', 'Catedrales', 'Colonial'])
            },
            {
                'name': 'Museo del Fin del Mundo',
                'brief_description': 'Antiguo Banco Nación en el confín austral',
                'full_description': 'El Museo del Fin del Mundo funciona en el edificio del antiguo Banco de la Nación Argentina. Alberga objetos históricos de la región fueguina y testimonios de los pueblos originarios.',
                'city': 'Ushuaia',
                'province': 'Tierra del Fuego',
                'latitude': -54.8072,
                'longitude': -68.3023,
                'conservation_status': 'Bueno',
                'category': 'Arquitectura',
                'inauguration_year': 1912,
                'is_visible': True,
                'tag_ids': _get_random_tags(tag_ids, ['Museos', 'Pueblos originarios', 'Siglo XX'])
            },
            {
                'name': 'Palacio San José',
                'brief_description': 'Residencia histórica del General Urquiza',
                'full_description': 'El Palacio San José fue la residencia del General Justo José de Urquiza. Construido entre 1848 y 1858, es uno de los ejemplos más notables de arquitectura palaciega argentina.',
                'city': 'Concepción del Uruguay',
                'province': 'Entre Ríos',
                'latitude': -32.4667,
                'longitude': -58.3167,
                'conservation_status': 'Bueno',
                'category': 'Arquitectura',
                'inauguration_year': 1858,
                'is_visible': True,
                'tag_ids': _get_random_tags(tag_ids, ['Palacios', 'Siglo XIX', 'Museos'])
            },
            {
                'name': 'Cañón del Atuel',
                'brief_description': 'Formación geológica con petroglifos indígenas',
                'full_description': 'El Cañón del Atuel es un valle rocoso con importante patrimonio arqueológico. Contiene petroglifos y pictografías de pueblos originarios que habitaron la región hace más de mil años.',
                'city': 'San Rafael',
                'province': 'Mendoza',
                'latitude': -34.7167,
                'longitude': -68.5167,
                'conservation_status': 'Regular',
                'category': 'Sitio arqueológico',
                'inauguration_year': 1000,
                'is_visible': True,
                'tag_ids': _get_random_tags(tag_ids, ['Petroglifos', 'Pueblos originarios', 'Arqueología'])
            },
            {
                'name': 'Convento de San Francisco',
                'brief_description': 'Monumento histórico nacional de Salta',
                'full_description': 'El Convento de San Francisco de Salta es un conjunto arquitectónico colonial con una torre de 53 metros, la más alta de Sudamérica en su estilo. Alberga imágenes religiosas del siglo XVII.',
                'city': 'Salta',
                'province': 'Salta',
                'latitude': -24.7858,
                'longitude': -65.4106,
                'conservation_status': 'Bueno',
                'category': 'Sitio religioso',
                'inauguration_year': 1625,
                'is_visible': True,
                'tag_ids': _get_random_tags(tag_ids, ['Conventos', 'Colonial', 'Arquitectura religiosa'])
            },
            {
                'name': 'Monumento al Ejército de los Andes',
                'brief_description': 'Homenaje a las fuerzas libertadoras del General San Martín',
                'full_description': 'El Monumento al Ejército de los Andes es un conjunto escultórico que honra a las tropas que cruzaron la Cordillera bajo el mando del General San Martín en 1817.',
                'city': 'Mendoza',
                'province': 'Mendoza',
                'latitude': -32.8895,
                'longitude': -68.8458,
                'conservation_status': 'Bueno',
                'category': 'Monumento',
                'inauguration_year': 1914,
                'is_visible': True,
                'tag_ids': _get_random_tags(tag_ids,
                                                 ['Guerra de la Independencia', 'Monumento histórico', 'Siglo XX'])
            },
            {
                'name': 'Estación Retiro',
                'brief_description': 'Terminal ferroviaria histórica de Buenos Aires',
                'full_description': 'La Estación Retiro es un complejo de tres terminales ferroviarias construidas a principios del siglo XX. Representa la época dorada del ferrocarril argentino con arquitectura de inspiración británica.',
                'city': 'Retiro',
                'province': 'Ciudad Autónoma de Buenos Aires',
                'latitude': -34.5915,
                'longitude': -58.3747,
                'conservation_status': 'Regular',
                'category': 'Infraestructura',
                'inauguration_year': 1915,
                'is_visible': True,
                'tag_ids': _get_random_tags(tag_ids, ['Estaciones de tren', 'Ferroviario', 'Británico'])
            },
            {
                'name': 'Pucará de Tilcara',
                'brief_description': 'Fortificación precolombina en la Quebrada de Humahuaca',
                'full_description': 'El Pucará de Tilcara es una antigua fortificación de los pueblos originarios omaguacas. Data del siglo XII y fue un importante centro urbano prehispánico.',
                'city': 'Tilcara',
                'province': 'Jujuy',
                'latitude': -23.5767,
                'longitude': -65.3956,
                'conservation_status': 'Regular',
                'category': 'Sitio arqueológico',
                'inauguration_year': 1200,
                'is_visible': True,
                'tag_ids': _get_random_tags(tag_ids, ['Fortalezas', 'Pueblos originarios', 'Sitio precolombino'])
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
                'tag_ids': _get_random_tags(tag_ids, ['Neogótico', 'Arquitectura religiosa', 'Siglo XX'])
            },
            {
                'name': 'Casino y Hotel Provincial',
                'brief_description': 'Emblemático edificio de estilo art decó en Mar del Plata',
                'full_description': 'El Casino y Hotel Provincial de Mar del Plata es un ícono arquitectónico de la ciudad. Inaugurado en 1939, representa el esplendor del art decó y la época dorada del turismo marplatense.',
                'city': 'Mar del Plata',
                'province': 'Buenos Aires',
                'latitude': -38.0023,
                'longitude': -57.5442,
                'conservation_status': 'Bueno',
                'category': 'Arquitectura',
                'inauguration_year': 1939,
                'is_visible': True,
                'tag_ids': _get_random_tags(tag_ids, ['Art Déco', 'Siglo XX', 'Patrimonio cultural'])
            },
            {
                'name': 'Capilla de Candonga',
                'brief_description': 'Joya del barroco jesuítico en Córdoba',
                'full_description': 'La Capilla de Candonga es parte de la Estancia Jesuítica Santa Catalina. Es considerada una obra maestra del barroco americano y forma parte del Patrimonio Mundial de la UNESCO.',
                'city': 'Santa Catalina',
                'province': 'Córdoba',
                'latitude': -31.0833,
                'longitude': -64.4333,
                'conservation_status': 'Bueno',
                'category': 'Sitio religioso',
                'inauguration_year': 1754,
                'is_visible': True,
                'tag_ids': _get_random_tags(tag_ids, ['Barroco', 'Ruinas jesuíticas', 'Capillas'])
            },
            {
                'name': 'Museo Malvinas e Islas del Atlántico Sur',
                'brief_description': 'Homenaje a los caídos en la Guerra de Malvinas',
                'full_description': 'El Museo Malvinas rinde homenaje a los combatientes de la Guerra de 1982. Exhibe objetos históricos, testimonios y documentación sobre el conflicto del Atlántico Sur.',
                'city': 'Retiro',
                'province': 'Ciudad Autónoma de Buenos Aires',
                'latitude': -34.5880,
                'longitude': -58.3713,
                'conservation_status': 'Bueno',
                'category': 'Sitio cultural',
                'inauguration_year': 2014,
                'is_visible': True,
                'tag_ids': _get_random_tags(tag_ids, ['Guerra de Malvinas', 'Museos', 'Militar'])
            },
            {
                'name': 'Faro del Fin del Mundo',
                'brief_description': 'Faro histórico en la Isla de los Estados',
                'full_description': 'El Faro del Fin del Mundo, inmortalizado por Julio Verne, se encuentra en la Isla de los Estados. Es un símbolo de la navegación austral y guía de barcos en uno de los pasos más peligrosos.',
                'city': 'Isla de los Estados',
                'province': 'Tierra del Fuego',
                'latitude': -54.8722,
                'longitude': -63.7889,
                'conservation_status': 'Regular',
                'category': 'Infraestructura',
                'inauguration_year': 1884,
                'is_visible': True,
                'tag_ids': _get_random_tags(tag_ids, ['Siglo XIX', 'Patrimonio cultural', 'Industrial'])
            },
            {
                'name': 'Plaza de Mayo',
                'brief_description': 'Plaza histórica epicentro de la vida política argentina',
                'full_description': 'La Plaza de Mayo es el espacio público más emblemático de Argentina. Escenario de eventos históricos fundamentales desde la colonia hasta la actualidad, rodea la Pirámide de Mayo de 1811.',
                'city': 'Monserrat',
                'province': 'Ciudad Autónoma de Buenos Aires',
                'latitude': -34.6082,
                'longitude': -58.3726,
                'conservation_status': 'Bueno',
                'category': 'Sitio cultural',
                'inauguration_year': 1580,
                'is_visible': True,
                'tag_ids': _get_random_tags(tag_ids, ['Plazas', 'Revolución de Mayo', 'Colonial'])
            },
            {
                'name': 'Parque Nacional Los Glaciares',
                'brief_description': 'Área protegida con glaciares milenarios',
                'full_description': 'El Parque Nacional Los Glaciares alberga testimonios geológicos de la última glaciación. El Glaciar Perito Moreno es una de las maravillas naturales más visitadas del mundo.',
                'city': 'El Calafate',
                'province': 'Santa Cruz',
                'latitude': -50.4947,
                'longitude': -73.0453,
                'conservation_status': 'Bueno',
                'category': 'Sitio cultural',
                'inauguration_year': 1937,
                'is_visible': True,
                'tag_ids': _get_random_tags(tag_ids, ['Parques históricos', 'Patrimonio cultural', 'Siglo XX'])
            },
            {
                'name': 'Museo Evita',
                'brief_description': 'Museo dedicado a Eva Perón',
                'full_description': 'El Museo Evita funciona en el antiguo Hogar de Tránsito N°2 de la Fundación Eva Perón. Exhibe objetos personales, vestidos y documentos de la vida de Eva Duarte de Perón.',
                'city': 'Palermo',
                'province': 'Ciudad Autónoma de Buenos Aires',
                'latitude': -34.5833,
                'longitude': -58.4167,
                'conservation_status': 'Bueno',
                'category': 'Sitio cultural',
                'inauguration_year': 2002,
                'is_visible': True,
                'tag_ids': _get_random_tags(tag_ids, ['Peronismo histórico', 'Museos', 'Siglo XX'])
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
                'tag_ids': _get_random_tags(tag_ids, ['Ruinas jesuíticas', 'Colonial', 'Educativo'])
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
                'is_visible': True,
                'tag_ids': _get_random_tags(tag_ids, ['Italiano', 'Siglo XX', 'Patrimonio cultural'])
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
                'tag_ids': _get_random_tags(tag_ids, ['Inmigración', 'Italiano', 'Patrimonio cultural'])
            },
            {
                'name': 'Palacio Paz',
                'brief_description': 'Residencia palaciega de estilo francés',
                'full_description': 'El Palacio Paz es una mansión de estilo academicista francés construida para el empresario José C. Paz. Hoy es sede del Círculo Militar y un museo de armas y objetos históricos.',
                'city': 'Retiro',
                'province': 'Ciudad Autónoma de Buenos Aires',
                'latitude': -34.5957,
                'longitude': -58.3808,
                'conservation_status': 'Bueno',
                'category': 'Arquitectura',
                'inauguration_year': 1914,
                'is_visible': True,
                'tag_ids': _get_random_tags(tag_ids, ['Palacios', 'Francés', 'Generación del 80'])
            },
            {
                'name': 'Fuerte de Barragán',
                'brief_description': 'Fortaleza colonial del siglo XVIII',
                'full_description': 'El Fuerte de Barragán es una construcción militar colonial ubicada en Ensenada. Fue clave en la defensa del Río de la Plata durante las invasiones inglesas de 1806 y 1807.',
                'city': 'Ensenada',
                'province': 'Buenos Aires',
                'latitude': -34.8667,
                'longitude': -57.9167,
                'conservation_status': 'Regular',
                'category': 'Sitio arqueológico',
                'inauguration_year': 1745,
                'is_visible': True,
                'tag_ids': _get_random_tags(tag_ids, ['Fortalezas', 'Colonial', 'Militar'])
            }
        ]

        sites_created = 0

        for i, site_data in enumerate(sites_data):
            # Asignar un usuario creador rotativo
            user = users[i % len(users)]

            try:
                # Verificar si el sitio ya existe
                existing_site = db.session.execute(
                    select(HistoricSite).where(HistoricSite.name == site_data['name'])
                ).scalar_one_or_none()

                if existing_site:
                    print(f"  ⭐ Sitio ya existe: {site_data['name']}")
                    continue

                HistoricSite.create(
                    user=user,
                    **site_data
                )

                sites_created += 1
                print(f"  ✅ Sitio creado: {site_data['name']}")

            except Exception as e:
                print(f"  ❌ Error al crear {site_data['name']}: {str(e)}")
                continue

        # Verificar total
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


def _get_random_tags(tag_ids, preferred_tag_names):
    """Helper para obtener IDs de tags, priorizando los nombres preferidos"""
    from app.database.models.tag import Tag
    from sqlalchemy import select
    import random

    result_ids = []

    # Intentar obtener los tags preferidos
    for tag_name in preferred_tag_names:
        tag = db.session.execute(
            select(Tag).where(Tag.name == tag_name)
        ).scalar_one_or_none()

        if tag:
            result_ids.append(tag.id)

    # Si no se encontraron suficientes, agregar algunos aleatorios
    if len(result_ids) < 3 and tag_ids:
        available_ids = [tid for tid in tag_ids if tid not in result_ids]
        additional_count = min(3 - len(result_ids), len(available_ids))
        result_ids.extend(random.sample(available_ids, additional_count))

    return result_ids