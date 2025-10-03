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
                'historic_site_index', 'historic_site_show', 'historic_site_create', 'historic_site_update',
                'tag_index', 'tag_create', 'tag_update', 'tag_destroy',
                'historic_site_history_index'
            ],
            'Administrador': [
                # Todos los permisos excepto feature flags
                'user_index', 'user_show', 'user_create', 'user_update', 'user_destroy',
                'historic_site_index', 'historic_site_show', 'historic_site_create', 'historic_site_update', 'historic_site_destroy', 'historic_site_export',
                'tag_index', 'tag_create', 'tag_update', 'tag_destroy',
                'historic_site_history_index'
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
        # 11. COMMIT FINAL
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