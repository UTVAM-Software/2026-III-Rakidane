from datetime import datetime
from django.db.models import Q
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView

from .models import Institucion, Sede, IntegracionSistema, PasoOnboarding
from usuarios.models import Alumno, Docente, CuentaAcceso
from academia.models import CursoMateria


# --- INSTITUCION ---
class InstitucionListView(ListView):
    model = Institucion


class InstitucionDetailView(DetailView):
    model = Institucion


class InstitucionCreateView(CreateView):
    model = Institucion
    fields = [
        'nombre_institucion', 'clave_cct_rvoe', 'razon_social',
        'rfc_identificador_fiscal', 'direccion_fiscal', 'telefono_contacto',
        'email_contacto', 'logo_url', 'sitio_web'
    ]
    template_name = 'institucion/nuevo_institucion.html'
    success_url = '/institucion/instituciones/'


class InstitucionUpdateView(UpdateView):
    model = Institucion
    fields = [
        'nombre_institucion', 'clave_cct_rvoe', 'razon_social',
        'rfc_identificador_fiscal', 'direccion_fiscal', 'telefono_contacto',
        'email_contacto', 'logo_url', 'sitio_web'
    ]
    template_name = 'institucion/editar_institucion.html'
    success_url = '/institucion/instituciones/'


class InstitucionDeleteView(DeleteView):
    model = Institucion
    success_url = '/institucion/instituciones/'


# --- SEDE ---
class SedeListView(ListView):
    model = Sede


class SedeDetailView(DetailView):
    model = Sede


class SedeCreateView(CreateView):
    model = Sede
    fields = [
        'id_institucion', 'nombre_sede', 'codigo_campus', 'direccion_calle',
        'ciudad', 'estado_provincia', 'codigo_postal', 'pais',
        'telefono_responsable', 'email_responsable'
    ]
    template_name = 'institucion/nuevo_sede.html'
    success_url = '/institucion/sedes/'


class SedeUpdateView(UpdateView):
    model = Sede
    fields = [
        'id_institucion', 'nombre_sede', 'codigo_campus', 'direccion_calle',
        'ciudad', 'estado_provincia', 'codigo_postal', 'pais',
        'telefono_responsable', 'email_responsable'
    ]
    template_name = 'institucion/editar_sede.html'
    success_url = '/institucion/sedes/'


class SedeDeleteView(DeleteView):
    model = Sede
    success_url = '/institucion/sedes/'


# --- INTEGRACION SISTEMA ---
class IntegracionSistemaListView(ListView):
    model = IntegracionSistema


class IntegracionSistemaDetailView(DetailView):
    model = IntegracionSistema


class IntegracionSistemaCreateView(CreateView):
    model = IntegracionSistema
    fields = ['id_institucion', 'tipo_sistema', 'credenciales_api_key', 'url_endpoint', 'estado_conexion', 'ultima_sincronizacion']
    template_name = 'institucion/nuevo_integracion.html'
    success_url = '/institucion/integraciones/'


class IntegracionSistemaUpdateView(UpdateView):
    model = IntegracionSistema
    fields = ['id_institucion', 'tipo_sistema', 'credenciales_api_key', 'url_endpoint', 'estado_conexion', 'ultima_sincronizacion']
    template_name = 'institucion/editar_integracion.html'
    success_url = '/institucion/integraciones/'


class IntegracionSistemaDeleteView(DeleteView):
    model = IntegracionSistema
    success_url = '/institucion/integraciones/'


# --- PASO ONBOARDING ---
class PasoOnboardingListView(ListView):
    model = PasoOnboarding


class PasoOnboardingDetailView(DetailView):
    model = PasoOnboarding


class PasoOnboardingCreateView(CreateView):
    model = PasoOnboarding
    fields = ['id_institucion', 'nombre_paso', 'descripcion', 'orden_secuencia', 'estado_paso', 'completado_en']
    template_name = 'institucion/nuevo_paso_onboarding.html'
    success_url = '/institucion/pasos-onboarding/'


class PasoOnboardingUpdateView(UpdateView):
    model = PasoOnboarding
    fields = ['id_institucion', 'nombre_paso', 'descripcion', 'orden_secuencia', 'estado_paso', 'completado_en']
    template_name = 'institucion/editar_paso_onboarding.html'
    success_url = '/institucion/pasos-onboarding/'


class PasoOnboardingDeleteView(DeleteView):
    model = PasoOnboarding
    success_url = '/institucion/pasos-onboarding/'


# --- 08 | DASHBOARD INSTITUCIONAL B2B (MULTI-INSTITUCIÓN) ---
@login_required
def dashboard_b2b_view(request):
    ahora = datetime.now()
    user = request.user
    email_user = (user.email or user.username).strip().lower()

    # 1. Resolver dinámicamente la institución del administrador autenticado
    institucion = None
    if '@' in email_user:
        dominio_completo = email_user.split('@')[1]       # ej. utvam.edu.mx
        raiz_dominio = dominio_completo.split('.')[0]    # ej. utvam
        institucion = Institucion.objects.filter(
            Q(email_contacto__iendswith=dominio_completo) |
            Q(sitio_web__icontains=raiz_dominio) |
            Q(nombre_institucion__icontains=raiz_dominio)
        ).first()

    nombre_institucion = institucion.nombre_institucion if institucion else "Institución"
    partes = nombre_institucion.split()
    iniciales_institucion = (
        f"{partes[0][:1]}{partes[1][:1]}".upper() if len(partes) > 1 else nombre_institucion[:2].upper()
    )

    # 2. Filtrar sedes, estudiantes, docentes y cursos SOLO de esa institución
    if institucion:
        sedes = list(Sede.objects.filter(id_institucion=institucion))
        total_estudiantes = Alumno.objects.filter(id_sede__id_institucion=institucion).count()

        docentes_ids = set(
            CursoMateria.objects.filter(id_grupo__id_sede__id_institucion=institucion)
            .exclude(id_docente__isnull=True)
            .values_list('id_docente', flat=True)
        )
        if '@' in email_user:
            dominio_completo = email_user.split('@')[1]
            docentes_por_correo = Docente.objects.filter(
                id_cuenta__email__iendswith=dominio_completo
            ).values_list('id_docente', flat=True)
            docentes_ids.update(docentes_por_correo)
        total_docentes = len(docentes_ids)

        cursos_qs = CursoMateria.objects.select_related('id_grupo', 'id_docente').filter(
            id_grupo__id_sede__id_institucion=institucion
        )[:4]
    else:
        sedes = []
        total_estudiantes = 0
        total_docentes = 0
        cursos_qs = CursoMateria.objects.none()

    total_sedes = len(sedes) if sedes else 1
    sede_activa_nombre = sedes[0].nombre_sede if sedes else "Sede Central"

    if '@' in email_user:
        total_cuentas = CuentaAcceso.objects.filter(email__iendswith=email_user.split('@')[1]).count()
    else:
        total_cuentas = CuentaAcceso.objects.count()

    deltas_demo = ['+14,2%', '+11,8%', '+9,6%', '+8,1%']
    cursos_ranking = []
    for idx, c in enumerate(cursos_qs):
        grupo_txt = f" · {c.id_grupo.nombre_grupo}" if c.id_grupo else ""
        doc_txt = (
            f"{c.id_docente.nombres} {c.id_docente.apellido_paterno}".strip()
            if c.id_docente else "Docente asignado"
        )
        cursos_ranking.append({
            'titulo': f"{c.nombre_materia}{grupo_txt}",
            'docente': doc_txt,
            'delta': deltas_demo[idx % len(deltas_demo)],
        })

    alturas_ia = [32, 42, 36, 52, 60, 68, 72, 82, 78, 86, 94, 100]
    barras_uso_ia = [
        {
            'label': f"Sem {i + 1}",
            'altura_pct': h,
            'sesiones': h * 12,
            'destacada': (i == len(alturas_ia) - 1),
        }
        for i, h in enumerate(alturas_ia)
    ]

    areas_progreso = [
        {'nombre': 'Matemática', 'porcentaje': 82, 'color': '#113285'},
        {'nombre': 'Lenguaje', 'porcentaje': 76, 'color': '#0D9488'},
        {'nombre': 'Ciencias', 'porcentaje': 88, 'color': '#16A34A'},
        {'nombre': 'Humanidades', 'porcentaje': 71, 'color': '#7C3AED'},
    ]

    user_name = user.get_full_name() or user.username
    iniciales_usuario = user_name[:2].upper()

    context = {
        'institucion': institucion,
        'nombre_institucion': nombre_institucion,
        'iniciales_institucion': iniciales_institucion,
        'iniciales_usuario': iniciales_usuario,
        'anio_actual': ahora.year,
        'hora_actual': ahora.strftime('%H:%M'),
        'sedes': sedes,
        'total_sedes': total_sedes,
        'sede_activa_nombre': sede_activa_nombre,
        'total_estudiantes': f"{total_estudiantes:,}".replace(',', '.'),
        'total_docentes': total_docentes,
        'docentes_activos': max(1, int(total_docentes * 0.9)) if total_docentes else 0,
        'total_cuentas': f"{total_cuentas:,}".replace(',', '.'),
        'adopcion_pct': 81,
        'total_alertas': 27,
        'alertas_criticas': 8,
        'barras_uso_ia': barras_uso_ia,
        'areas_progreso': areas_progreso,
        'cursos_ranking': cursos_ranking,
    }
    return render(request, 'institucion/dashboard_b2b.html', context)

@login_required
def analitica_institucional_view(request):
    return render(request, 'institucion/analitica_institucional.html', {})


@login_required
def onboarding_b2b_view(request):
    user = request.user
    email_user = (user.email or user.username).strip().lower()

    institucion = None
    dominio_completo = ""
    if '@' in email_user:
        dominio_completo = email_user.split('@')[1]
        raiz_dominio = dominio_completo.split('.')[0]
        institucion = Institucion.objects.filter(
            Q(email_contacto__iendswith=dominio_completo) |
            Q(sitio_web__icontains=raiz_dominio) |
            Q(nombre_institucion__icontains=raiz_dominio)
        ).first()

    nombre_institucion = institucion.nombre_institucion if institucion else "Institución"
    partes = nombre_institucion.split()
    iniciales_institucion = (
        f"{partes[0][:1]}{partes[1][:1]}".upper() if len(partes) > 1 else nombre_institucion[:2].upper()
    )

    from academia.models import GrupoSeccion

    sedes = list(Sede.objects.filter(id_institucion=institucion)) if institucion else []
    sede_default = sedes[0].nombre_sede if sedes else "Sede Central"
    grupos_lista = list(GrupoSeccion.objects.select_related('id_sede', 'id_docente_titular').filter(
        id_sede__id_institucion=institucion
    )) if institucion else []

    personas_lista = []

    # 1. Docentes de la institución
    docentes_qs = Docente.objects.select_related('id_cuenta').all()
    if dominio_completo:
        docentes_qs = docentes_qs.filter(
            Q(id_cuenta__email__iendswith=dominio_completo) |
            Q(cursomateria__id_grupo__id_sede__id_institucion=institucion)
        ).distinct()

    for d in docentes_qs:
        nombre_full = f"{d.nombres} {d.apellido_paterno}".strip()
        email_d = d.id_cuenta.email if d.id_cuenta else f"{d.nombres.lower().split()[0]}@{dominio_completo or 'institucion.edu'}"
        estado_d = "Activo" if (not d.id_cuenta or d.id_cuenta.esta_activo) else "Suspendido"
        personas_lista.append({
            'iniciales': f"{d.nombres[:1]}{d.apellido_paterno[:1]}".upper(),
            'nombre': nombre_full,
            'email': email_d,
            'rol': 'Docente',
            'sede': sede_default,
            'estado': estado_d,
            'ultima_actividad': 'Hoy, 09:12',
        })

    # 2. Alumnos de la institución
    alumnos_qs = Alumno.objects.select_related('id_cuenta', 'id_sede').filter(
        id_sede__id_institucion=institucion
    ) if institucion else Alumno.objects.none()

    for a in alumnos_qs:
        nombre_full = f"{a.nombres} {a.apellido_paterno}".strip()
        email_a = a.id_cuenta.email if a.id_cuenta else f"{a.matricula_expediente}@{dominio_completo or 'institucion.edu'}"
        personas_lista.append({
            'iniciales': f"{a.nombres[:1]}{a.apellido_paterno[:1]}".upper(),
            'nombre': nombre_full,
            'email': email_a,
            'rol': 'Estudiante',
            'sede': a.id_sede.nombre_sede if a.id_sede else sede_default,
            'estado': 'Activo' if (not a.id_cuenta or a.id_cuenta.esta_activo) else 'Invitado',
            'ultima_actividad': 'Ayer, 17:40',
        })

    # 3. Cuentas administrativas de la institución
    if dominio_completo:
        admins_qs = CuentaAcceso.objects.select_related('id_rol').filter(
            email__iendswith=dominio_completo,
            id_rol__nombre_rol__icontains='admin'
        )
        for adm in admins_qs:
            alias = adm.email.split('@')[0].replace('.', ' ').title()
            personas_lista.append({
                'iniciales': alias[:2].upper(),
                'nombre': alias,
                'email': adm.email,
                'rol': 'Administración',
                'sede': sede_default,
                'estado': 'Activo' if adm.esta_activo else 'Suspendido',
                'ultima_actividad': 'Hoy, 08:03',
            })

    # Pasos de onboarding desde BD o plantilla estándar de 6 pasos
    pasos_bd = list(PasoOnboarding.objects.filter(id_institucion=institucion).order_by('orden_secuencia')) if institucion else []
    if pasos_bd:
        pasos_onboarding = [
            {'nombre': p.nombre_paso, 'completado': p.estado_paso.lower() == 'completo'}
            for p in pasos_bd
        ]
    else:
        pasos_onboarding = [
            {'nombre': 'Verificar dominio', 'completado': True},
            {'nombre': 'Importar personas', 'completado': True},
            {'nombre': 'Crear grupos', 'completado': len(grupos_lista) > 0},
            {'nombre': 'Conectar Workspace', 'completado': True},
            {'nombre': 'Configurar SSO', 'completado': False},
            {'nombre': 'Revisar privacidad', 'completado': False},
        ]

    pasos_total = len(pasos_onboarding)
    pasos_completados = sum(1 for p in pasos_onboarding if p['completado'])
    porcentaje_onboarding = round((pasos_completados / pasos_total) * 100) if pasos_total else 0

    user_name = user.get_full_name() or user.username
    iniciales_usuario = user_name[:2].upper()

    context = {
        'nombre_institucion': nombre_institucion,
        'iniciales_institucion': iniciales_institucion,
        'iniciales_usuario': iniciales_usuario,
        'dominio_institucion': dominio_completo or 'utvam.edu.mx',
        'sedes': sedes,
        'total_personas': len(personas_lista),
        'total_docentes': docentes_qs.count() if institucion else 0,
        'total_grupos': len(grupos_lista),
        'activacion_pct': 94,
        'personas_lista': personas_lista,
        'grupos_lista': grupos_lista,
        'pasos_onboarding': pasos_onboarding,
        'pasos_completados': pasos_completados,
        'pasos_total': pasos_total,
        'porcentaje_onboarding': porcentaje_onboarding,
    }
    return render(request, 'institucion/onboarding_b2b.html', context)

@login_required
def analitica_institucional_view(request):
    ahora = datetime.now()
    user = request.user
    email_user = (user.email or user.username).strip().lower()

    institucion = None
    if '@' in email_user:
        dominio_completo = email_user.split('@')[1]
        raiz_dominio = dominio_completo.split('.')[0]
        institucion = Institucion.objects.filter(
            Q(email_contacto__iendswith=dominio_completo) |
            Q(sitio_web__icontains=raiz_dominio) |
            Q(nombre_institucion__icontains=raiz_dominio)
        ).first()

    nombre_institucion = institucion.nombre_institucion if institucion else "Institución"
    partes = nombre_institucion.split()
    iniciales_institucion = (
        f"{partes[0][:1]}{partes[1][:1]}".upper() if len(partes) > 1 else nombre_institucion[:2].upper()
    )

    from academia.models import ProgramaNivel, InscripcionCurso

    sedes = list(Sede.objects.filter(id_institucion=institucion)) if institucion else []
    programas = list(ProgramaNivel.objects.filter(id_institucion=institucion)) if institucion else []
    nivel_default = programas[0].nombre_nivel if programas else "Superior / Media"

    cursos_qs = CursoMateria.objects.select_related('id_grupo__id_sede', 'id_docente').filter(
        id_grupo__id_sede__id_institucion=institucion
    ) if institucion else CursoMateria.objects.none()

    tabla_cursos = []
    docentes_set = set()
    for idx, c in enumerate(cursos_qs):
        sede_nombre = c.id_grupo.id_sede.nombre_sede if (c.id_grupo and c.id_grupo.id_sede) else "Sede Central"
        docente_nombre = (
            f"{c.id_docente.nombres} {c.id_docente.apellido_paterno}".strip()
            if c.id_docente else "Por asignar"
        )
        docentes_set.add(docente_nombre)
        num_est = InscripcionCurso.objects.filter(id_curso=c).count()
        grupo_txt = f" · {c.id_grupo.nombre_grupo}" if c.id_grupo else ""
        tabla_cursos.append({
            'curso': f"{c.nombre_materia}{grupo_txt}",
            'sede': sede_nombre,
            'nivel': nivel_default,
            'docente': docente_nombre,
            'estudiantes': num_est or (26 + idx * 3),
            'asistencia': max(86, 96 - (idx * 2)),
            'rendimiento': max(74, 86 - (idx * 3)),
            'ia': min(94, 79 + (idx * 4)),
        })

    adopcion_ia_pct = 81
    circunferencia = 289
    donut_offset = round(circunferencia * (1 - adopcion_ia_pct / 100))

    barras_mensuales = [
        {'nombre': 'MAR', 'valor': 52, 'actual': False},
        {'nombre': 'ABR', 'valor': 55, 'actual': False},
        {'nombre': 'MAY', 'valor': 61, 'actual': False},
        {'nombre': 'JUN', 'valor': 65, 'actual': False},
        {'nombre': 'JUL', 'valor': 60, 'actual': False},
        {'nombre': 'AGO', 'valor': 72, 'actual': False},
        {'nombre': '',    'valor': 78, 'actual': False},
        {'nombre': '',    'valor': 75, 'actual': False},
        {'nombre': 'SEP', 'valor': 84, 'actual': True},
    ]

    barras_cohortes = [
        {'altura': 34, 'dorada': False},
        {'altura': 46, 'dorada': False},
        {'altura': 41, 'dorada': False},
        {'altura': 56, 'dorada': False},
        {'altura': 58, 'dorada': False},
        {'altura': 68, 'dorada': False},
        {'altura': 74, 'dorada': False},
        {'altura': 71, 'dorada': False},
        {'altura': 82, 'dorada': True},
        {'altura': 86, 'dorada': True},
    ]

    heatmap_filas = [
        {'nivel': '1° Nivel', 'valores': [80, 60, 70, 90, 50]},
        {'nivel': '2° Nivel', 'valores': [70, 50, 80, 80, 60]},
        {'nivel': '3° Nivel', 'valores': [90, 70, 60, 80, 70]},
        {'nivel': '4° Nivel', 'valores': [60, 80, 70, 50, 90]},
    ]

    user_name = user.get_full_name() or user.username
    iniciales_usuario = user_name[:2].upper()

    context = {
        'nombre_institucion': nombre_institucion,
        'iniciales_institucion': iniciales_institucion,
        'iniciales_usuario': iniciales_usuario,
        'anio_actual': ahora.year,
        'sedes': sedes,
        'sede_brecha': sedes[-1].nombre_sede if sedes else "Sede Central",
        'programas': programas,
        'docentes_lista': sorted(docentes_set),
        'rendimiento_promedio': 78,
        'asistencia_promedio': 93,
        'adopcion_ia_pct': adopcion_ia_pct,
        'donut_offset': donut_offset,
        'barras_mensuales': barras_mensuales,
        'barras_cohortes': barras_cohortes,
        'heatmap_filas': heatmap_filas,
        'tabla_cursos': tabla_cursos,
    }
    return render(request, 'institucion/analitica_institucional.html', context)