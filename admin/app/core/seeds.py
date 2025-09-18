from datetime import datetime, timezone
from .database import db
from sqlalchemy import select


def create_initial_data():
    """Crea datos iniciales del sistema"""

    try:
        from .models.user import User, Permission, Role
        from .models.feature_flag import FeatureFlag

        print("🔄 Iniciando creación de datos iniciales...")

        # ============================================================================
        # 1. CREAR PERMISOS
        # ============================================================================
        print("📋 Creando permisos...")

        permissions_data = [
            # Usuarios
            ('user_index', 'Listar usuarios'),
            ('user_show', 'Ver detalle de usuario'),
            ('user_new', 'Crear usuario'),
            ('user_update', 'Actualizar usuario'),
            ('user_destroy', 'Eliminar usuario'),

            # Sitios históricos
            ('site_index', 'Listar sitios históricos'),
            ('site_show', 'Ver detalle de sitio histórico'),
            ('site_new', 'Crear sitio histórico'),
            ('site_update', 'Actualizar sitio histórico'),
            ('site_destroy', 'Eliminar sitio histórico'),
            ('site_export', 'Exportar sitios históricos'),

            # Tags
            ('tag_index', 'Listar tags'),
            ('tag_new', 'Crear tag'),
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
                print(f"  ⏭️  Permiso ya existe: {permission_name}")

        # Flush para obtener IDs de permisos
        db.session.flush()

        # ============================================================================
        # 2. CREAR ROLES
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
                print(f"  ⏭️  Rol ya existe: {role_name}")

        # Flush para obtener IDs de roles
        db.session.flush()

        # ============================================================================
        # 3. ASIGNAR PERMISOS A ROLES
        # ============================================================================
        print("\n🔗 Asignando permisos a roles...")

        role_permissions_mapping = {
            'Usuario público': [
                # Los usuarios públicos no tienen permisos en la aplicación privada
            ],
            'Editor': [
                'site_index', 'site_show', 'site_new', 'site_update',
                'tag_index', 'tag_new', 'tag_update', 'tag_destroy',
                'site_history_index'
            ],
            'Administrador': [
                # Todos los permisos excepto feature flags
                'user_index', 'user_show', 'user_new', 'user_update', 'user_destroy',
                'site_index', 'site_show', 'site_new', 'site_update', 'site_destroy', 'site_export',
                'tag_index', 'tag_new', 'tag_update', 'tag_destroy',
                'site_history_index'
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
                        print(f"  ⏭️  {role_name} ya tiene -> {permission_name}")

        # ============================================================================
        # 4. CREAR FEATURE FLAGS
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

        for flag_id, name, description in feature_flags_data:
            # ✅ SQLAlchemy 2.0+ sintaxis
            existing_flag = db.session.get(FeatureFlag, flag_id)

            if not existing_flag:
                flag = FeatureFlag(id=flag_id, name=name, description=description)
                db.session.add(flag)
                print(f"  ✅ Feature flag creado: {flag_id}")
            else:
                print(f"  ⏭️  Feature flag ya existe: {flag_id}")

        # ============================================================================
        # 5. CREAR USUARIOS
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
            print("  ⏭️  Usuario System Admin ya existe: system@admin.com")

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
            print("  ⏭️  Usuario Administrador ya existe: admin@sistema.com")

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
            print("  ⏭️  Usuario Editor ya existe: editor@sistema.com")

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
            print("  ⏭️  Usuario Público ya existe: usuario@publico.com")

        # ============================================================================
        # 6. COMMIT FINAL
        # ============================================================================
        db.session.commit()

        print("\n✅ ¡Datos iniciales creados correctamente!")
        print("\n👥 Usuarios disponibles:")
        print("   🔧 System Admin: system@admin.com / admin123456 (acceso total)")
        print("   ⚙️  Administrador: admin@sistema.com / admin123")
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


def reset_database():
    """
    ⚠️ PELIGRO: Borra toda la base de datos y la recrea desde cero
    Solo usar en desarrollo
    """
    try:
        print("⚠️  ATENCIÓN: Borrando toda la base de datos...")

        # Importar modelos para que SQLAlchemy los reconozca
        from .models import user, tag, historic_site, feature_flag

        # Borrar todas las tablas
        db.drop_all()
        print("🗑️  Todas las tablas borradas")

        # Recrear todas las tablas
        db.create_all()
        print("🏗️  Todas las tablas recreadas")

        # Crear datos iniciales
        create_initial_data()

        print("✅ Base de datos reseteada completamente")
        return True

    except Exception as e:
        print(f"❌ Error al resetear base de datos: {e}")
        db.session.rollback()
        raise


def verify_initial_data():
    """
    Verifica que los datos iniciales estén correctamente creados
    """
    try:
        from .models.user import User, Role, Permission
        from .models.feature_flag import FeatureFlag

        print("🔍 Verificando datos iniciales...")

        # ✅ SQLAlchemy 2.0+ sintaxis
        # Verificar usuarios
        users = db.session.execute(select(User)).scalars().all()
        print(f"👥 Usuarios encontrados: {len(users)}")
        for user in users:
            print(f"   - {user.email} ({user.get_role_name()}) {'[SYSTEM ADMIN]' if user.is_system_admin else ''}")

        # Verificar roles
        roles = db.session.execute(select(Role)).scalars().all()
        print(f"\n👤 Roles encontrados: {len(roles)}")
        for role in roles:
            print(f"   - {role.name}: {len(role.permissions)} permisos")

        # Verificar permisos
        permissions = db.session.execute(select(Permission)).scalars().all()
        print(f"\n📋 Permisos encontrados: {len(permissions)}")

        # Verificar feature flags
        flags = db.session.execute(select(FeatureFlag)).scalars().all()
        print(f"\n🚩 Feature flags encontrados: {len(flags)}")
        for flag in flags:
            status = "ON" if flag.is_enabled else "OFF"
            print(f"   - {flag.id}: {status}")

        # Verificar permisos de system admin
        stmt = select(User).where(User.email == 'system@admin.com')
        system_admin = db.session.execute(stmt).scalar_one_or_none()

        if system_admin:
            print(f"\n🔧 Verificando System Admin:")
            print(f"   - ¿Puede listar usuarios? {system_admin.has_permission('user_index')}")
            print(f"   - ¿Puede gestionar feature flags? {system_admin.has_permission('feature_flag_update')}")
            print(f"   - ¿Acceso total? {system_admin.is_system_admin}")

        print("\n✅ Verificación completada")
        return True

    except Exception as e:
        print(f"❌ Error en verificación: {e}")
        return False