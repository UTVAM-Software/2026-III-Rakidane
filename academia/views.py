from django import forms
from django.contrib import messages
from django.db.models import ProtectedError
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from datetime import date
from django.contrib.auth.decorators import login_required
from usuarios.models import Alumno, Docente, CuentaAcceso
from .models import (
    EstadoInscripcion, TipoActividad, TipoRecurso,
    ProgramaNivel, GrupoSeccion, CursoMateria,
    InscripcionCurso, UnidadAcademica, LeccionActividad, RecursoMaterial
)


# --- MIXINS REUTILIZABLES ---
class BootstrapFormMixin:
    """Aplica clases de Bootstrap 5 a los campos y usa datetime-local en fechas."""

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        for field in form.fields.values():
            widget = field.widget
            if isinstance(widget, (forms.CheckboxInput, forms.RadioSelect)):
                css = 'form-check-input'
            elif isinstance(widget, forms.Select):
                css = 'form-select'
            else:
                css = 'form-control'
            widget.attrs['class'] = f"{widget.attrs.get('class', '')} {css}".strip()
            if isinstance(widget, forms.Textarea):
                widget.attrs.setdefault('rows', 4)
            if isinstance(field, forms.DateTimeField):
                field.widget = forms.DateTimeInput(
                    format='%Y-%m-%dT%H:%M',
                    attrs={'type': 'datetime-local', 'class': 'form-control'},
                )
                field.input_formats = ['%Y-%m-%dT%H:%M', '%Y-%m-%d %H:%M:%S', '%Y-%m-%d %H:%M']
        return form


class BorradoSeguroMixin:
    """Si el registro está protegido por otros (on_delete=PROTECT), avisa en vez de dar error 500."""

    def form_valid(self, form):
        try:
            return super().form_valid(form)
        except ProtectedError:
            messages.warning(
                self.request,
                'No se puede eliminar este registro porque está siendo utilizado por otros registros.'
            )
            return redirect(self.get_success_url())


# --- ESTADO INSCRIPCION ---
class EstadoInscripcionListView(ListView):
    model = EstadoInscripcion
    ordering = ['nombre_estado']

class EstadoInscripcionDetailView(DetailView):
    model = EstadoInscripcion

class EstadoInscripcionCreateView(BootstrapFormMixin, CreateView):
    model = EstadoInscripcion
    fields = ['nombre_estado']
    template_name = 'academia/nuevo_estado_inscripcion.html'
    success_url = reverse_lazy('estadoinscripcion_list')

class EstadoInscripcionUpdateView(BootstrapFormMixin, UpdateView):
    model = EstadoInscripcion
    fields = ['nombre_estado']
    template_name = 'academia/editar_estado_inscripcion.html'
    success_url = reverse_lazy('estadoinscripcion_list')


class EstadoInscripcionDeleteView(BorradoSeguroMixin, DeleteView):
    model = EstadoInscripcion
    success_url = reverse_lazy('estadoinscripcion_list')


# --- TIPO ACTIVIDAD ---
class TipoActividadListView(ListView):
    model = TipoActividad
    ordering = ['nombre_tipo']

class TipoActividadDetailView(DetailView):
    model = TipoActividad

class TipoActividadCreateView(BootstrapFormMixin, CreateView):
    model = TipoActividad
    fields = ['nombre_tipo']
    template_name = 'academia/nuevo_tipo_actividad.html'
    success_url = reverse_lazy('tipoactividad_list')

class TipoActividadUpdateView(BootstrapFormMixin, UpdateView):
    model = TipoActividad
    fields = ['nombre_tipo']
    template_name = 'academia/editar_tipo_actividad.html'
    success_url = reverse_lazy('tipoactividad_list')

class TipoActividadDeleteView(BorradoSeguroMixin, DeleteView):
    model = TipoActividad
    success_url = reverse_lazy('tipoactividad_list')


# --- TIPO RECURSO ---
class TipoRecursoListView(ListView):
    model = TipoRecurso
    ordering = ['nombre_tipo']

class TipoRecursoDetailView(DetailView):
    model = TipoRecurso

class TipoRecursoCreateView(BootstrapFormMixin, CreateView):
    model = TipoRecurso
    fields = ['nombre_tipo']
    template_name = 'academia/nuevo_tipo_recurso.html'
    success_url = reverse_lazy('tiporecurso_list')

class TipoRecursoUpdateView(BootstrapFormMixin, UpdateView):
    model = TipoRecurso
    fields = ['nombre_tipo']
    template_name = 'academia/editar_tipo_recurso.html'
    success_url = reverse_lazy('tiporecurso_list')

class TipoRecursoDeleteView(BorradoSeguroMixin, DeleteView):
    model = TipoRecurso
    success_url = reverse_lazy('tiporecurso_list')


# --- PROGRAMA NIVEL ---
class ProgramaNivelListView(ListView):
    model = ProgramaNivel
    queryset = ProgramaNivel.objects.select_related('id_institucion').order_by('nombre_nivel')

class ProgramaNivelDetailView(DetailView):
    model = ProgramaNivel
    queryset = ProgramaNivel.objects.select_related('id_institucion')

class ProgramaNivelCreateView(BootstrapFormMixin, CreateView):
    model = ProgramaNivel
    fields = ['id_institucion', 'nombre_nivel', 'clave_programa', 'duracion_periodos']
    template_name = 'academia/nuevo_programa.html'
    success_url = reverse_lazy('programanivel_list')

class ProgramaNivelUpdateView(BootstrapFormMixin, UpdateView):
    model = ProgramaNivel
    fields = ['id_institucion', 'nombre_nivel', 'clave_programa', 'duracion_periodos']
    template_name = 'academia/editar_programa.html'
    success_url = reverse_lazy('programanivel_list')

class ProgramaNivelDeleteView(BorradoSeguroMixin, DeleteView):
    model = ProgramaNivel
    success_url = reverse_lazy('programanivel_list')


# --- GRUPO SECCION ---
class GrupoSeccionListView(ListView):
    model = GrupoSeccion
    queryset = GrupoSeccion.objects.select_related('id_sede', 'id_docente_titular').order_by('-ciclo_escolar', 'nombre_grupo')

class GrupoSeccionDetailView(DetailView):
    model = GrupoSeccion
    queryset = GrupoSeccion.objects.select_related('id_sede', 'id_docente_titular')

class GrupoSeccionCreateView(BootstrapFormMixin, CreateView):
    model = GrupoSeccion
    fields = ['id_sede', 'id_docente_titular', 'nombre_grupo', 'grado_semestre', 'ciclo_escolar', 'capacidad_maxima']
    template_name = 'academia/nuevo_grupo.html'
    success_url = reverse_lazy('gruposeccion_list')

class GrupoSeccionUpdateView(BootstrapFormMixin, UpdateView):
    model = GrupoSeccion
    fields = ['id_sede', 'id_docente_titular', 'nombre_grupo', 'grado_semestre', 'ciclo_escolar', 'capacidad_maxima']
    template_name = 'academia/editar_grupo.html'
    success_url = reverse_lazy('gruposeccion_list')

class GrupoSeccionDeleteView(BorradoSeguroMixin, DeleteView):
    model = GrupoSeccion
    success_url = reverse_lazy('gruposeccion_list')


# --- CURSO MATERIA ---
class CursoMateriaListView(ListView):
    model = CursoMateria
    queryset = CursoMateria.objects.select_related('id_grupo', 'id_docente').order_by('nombre_materia')

class CursoMateriaDetailView(DetailView):
    model = CursoMateria
    queryset = CursoMateria.objects.select_related('id_grupo', 'id_docente')

class CursoMateriaCreateView(BootstrapFormMixin, CreateView):
    model = CursoMateria
    fields = ['id_grupo', 'id_docente', 'nombre_materia', 'clave_materia', 'creditos', 'sala_aula', 'horario_resumen']
    template_name = 'academia/nuevo_curso.html'
    success_url = reverse_lazy('cursomateria_list')

class CursoMateriaUpdateView(BootstrapFormMixin, UpdateView):
    model = CursoMateria
    fields = ['id_grupo', 'id_docente', 'nombre_materia', 'clave_materia', 'creditos', 'sala_aula', 'horario_resumen']
    template_name = 'academia/editar_curso.html'
    success_url = reverse_lazy('cursomateria_list')

class CursoMateriaDeleteView(BorradoSeguroMixin, DeleteView):
    model = CursoMateria
    success_url = reverse_lazy('cursomateria_list')


# --- INSCRIPCION CURSO ---
class InscripcionCursoListView(ListView):
    model = InscripcionCurso
    queryset = InscripcionCurso.objects.select_related(
        'id_alumno', 'id_curso__id_grupo', 'id_estado_inscripcion'
    ).order_by('-fecha_inscripcion')

class InscripcionCursoDetailView(DetailView):
    model = InscripcionCurso
    queryset = InscripcionCurso.objects.select_related(
        'id_alumno', 'id_curso__id_grupo', 'id_estado_inscripcion'
    )

class InscripcionCursoCreateView(BootstrapFormMixin, CreateView):
    model = InscripcionCurso
    fields = ['id_alumno', 'id_curso', 'id_estado_inscripcion', 'progreso_porcentaje']
    template_name = 'academia/nuevo_inscripcion.html'
    success_url = reverse_lazy('inscripcioncurso_list')

class InscripcionCursoUpdateView(BootstrapFormMixin, UpdateView):
    model = InscripcionCurso
    fields = ['id_estado_inscripcion', 'progreso_porcentaje']
    template_name = 'academia/editar_inscripcion.html'
    success_url = reverse_lazy('inscripcioncurso_list')

class InscripcionCursoDeleteView(BorradoSeguroMixin, DeleteView):
    model = InscripcionCurso
    success_url = reverse_lazy('inscripcioncurso_list')


# --- UNIDAD ACADEMICA ---
class UnidadAcademicaListView(ListView):
    model = UnidadAcademica
    queryset = UnidadAcademica.objects.select_related('id_curso__id_grupo').order_by('id_curso__nombre_materia', 'numero_unidad')

class UnidadAcademicaDetailView(DetailView):
    model = UnidadAcademica
    queryset = UnidadAcademica.objects.select_related('id_curso__id_grupo')

class UnidadAcademicaCreateView(BootstrapFormMixin, CreateView):
    model = UnidadAcademica
    fields = ['id_curso', 'numero_unidad', 'titulo_unidad', 'descripcion']
    template_name = 'academia/nuevo_unidad.html'
    success_url = reverse_lazy('unidadacademica_list')

class UnidadAcademicaUpdateView(BootstrapFormMixin, UpdateView):
    model = UnidadAcademica
    fields = ['id_curso', 'numero_unidad', 'titulo_unidad', 'descripcion']
    template_name = 'academia/editar_unidad.html'
    success_url = reverse_lazy('unidadacademica_list')

class UnidadAcademicaDeleteView(BorradoSeguroMixin, DeleteView):
    model = UnidadAcademica
    success_url = reverse_lazy('unidadacademica_list')


# --- LECCION ACTIVIDAD ---
class LeccionActividadListView(ListView):
    model = LeccionActividad
    queryset = LeccionActividad.objects.select_related('id_unidad', 'id_tipo_actividad').order_by('id_unidad__numero_unidad', 'titulo')

class LeccionActividadDetailView(DetailView):
    model = LeccionActividad
    queryset = LeccionActividad.objects.select_related('id_unidad', 'id_tipo_actividad')

class LeccionActividadCreateView(BootstrapFormMixin, CreateView):
    model = LeccionActividad
    fields = ['id_unidad', 'id_tipo_actividad', 'titulo', 'descripcion_instrucciones', 'puntaje_maximo', 'fecha_apertura', 'fecha_limite', 'estado_publicacion']
    template_name = 'academia/nuevo_leccion.html'
    success_url = reverse_lazy('leccionactividad_list')

class LeccionActividadUpdateView(BootstrapFormMixin, UpdateView):
    model = LeccionActividad
    fields = ['id_unidad', 'id_tipo_actividad', 'titulo', 'descripcion_instrucciones', 'puntaje_maximo', 'fecha_apertura', 'fecha_limite', 'estado_publicacion']
    template_name = 'academia/editar_leccion.html'
    success_url = reverse_lazy('leccionactividad_list')

class LeccionActividadDeleteView(BorradoSeguroMixin, DeleteView):
    model = LeccionActividad
    success_url = reverse_lazy('leccionactividad_list')


# --- RECURSO MATERIAL ---
class RecursoMaterialListView(ListView):
    model = RecursoMaterial
    queryset = RecursoMaterial.objects.select_related('id_leccion', 'id_tipo_recurso').order_by('nombre_recurso')

class RecursoMaterialDetailView(DetailView):
    model = RecursoMaterial
    queryset = RecursoMaterial.objects.select_related('id_leccion', 'id_tipo_recurso')

class RecursoMaterialCreateView(BootstrapFormMixin, CreateView):
    model = RecursoMaterial
    fields = ['id_leccion', 'id_tipo_recurso', 'nombre_recurso', 'url_archivo']
    template_name = 'academia/nuevo_recurso.html'
    success_url = reverse_lazy('recursomaterial_list')

class RecursoMaterialUpdateView(BootstrapFormMixin, UpdateView):
    model = RecursoMaterial
    fields = ['id_leccion', 'id_tipo_recurso', 'nombre_recurso', 'url_archivo']
    template_name = 'academia/editar_recurso.html'
    success_url = reverse_lazy('recursomaterial_list')

class RecursoMaterialDeleteView(BorradoSeguroMixin, DeleteView):
    model = RecursoMaterial
    success_url = reverse_lazy('recursomaterial_list')

# --- CATÁLOGO PÚBLICO & MARKETPLACE IA ---
def catalogo(request):
    programas_db = ProgramaNivel.objects.select_related('id_institucion').all()
    cursos_db = CursoMateria.objects.select_related('id_grupo', 'id_docente').all()
    
    context = {
        'programas_db': programas_db,
        'cursos_db': cursos_db,
    }
    return render(request, 'academia/catalogo.html', context)

@login_required
def dashboard_alumno_view(request):
    user = request.user
    email_user = (user.email or user.username).strip().lower()

    cuenta = getattr(user, 'cuentaacceso', None) or \
             CuentaAcceso.objects.filter(email__iexact=email_user).first()

    alumno = None
    if cuenta:
        alumno = Alumno.objects.filter(id_cuenta=cuenta).first()

    if alumno:
        primer_nombre = alumno.nombres.split()[0]
        nombre_completo = f"{alumno.nombres} {alumno.apellido_paterno}".strip()
        iniciales = f"{alumno.nombres[:1]}{alumno.apellido_paterno[:1]}".upper()
    else:
        primer_nombre = user.first_name or user.username.split('@')[0].capitalize()
        nombre_completo = user.get_full_name() or primer_nombre
        iniciales = primer_nombre[:2].upper()

    cursos_inscritos = []
    docentes_set = set()
    paleta = ['cobalt', 'teal', 'purple', 'amber', 'green']

    if alumno:
        inscripciones = InscripcionCurso.objects.filter(id_alumno=alumno)
        for idx, insc in enumerate(inscripciones):
            grupo = getattr(insc, 'id_grupo_seccion', None)
            curso = getattr(grupo, 'id_curso_materia', None) or getattr(insc, 'id_curso_materia', None)
            docente = getattr(grupo, 'id_docente', None)

            nombre_curso = getattr(curso, 'nombre_materia', None) or getattr(curso, 'nombre_curso', 'Materia asignada')
            nivel_obj = getattr(curso, 'id_programa_nivel', None)
            etiqueta_nivel = getattr(nivel_obj, 'nombre_nivel', 'Módulo activo')

            if docente:
                nombre_docente = f"Prof. {docente.nombres} {docente.apellido_paterno}".strip()
                iniciales_docente = f"{docente.nombres[:1]}{docente.apellido_paterno[:1]}".upper()
                docentes_set.add(docente.pk)
            else:
                nombre_docente = "Docente por asignar"
                iniciales_docente = "RK"

            progreso = int(getattr(insc, 'porcentaje_avance', 0) or 0)

            cursos_inscritos.append({
                'nombre_curso': nombre_curso,
                'etiqueta_nivel': etiqueta_nivel,
                'nombre_docente': nombre_docente,
                'iniciales_docente': iniciales_docente,
                'progreso': progreso,
                'color_clase': paleta[idx % len(paleta)],
            })

    total_cursos = len(cursos_inscritos)
    promedio_avance = (
        f"{round(sum(c['progreso'] for c in cursos_inscritos) / total_cursos)}%"
        if total_cursos > 0 else "—"
    )

    letras_dias = [('L', 'Lunes'), ('M', 'Martes'), ('X', 'Miércoles'), ('J', 'Jueves'), ('V', 'Viernes'), ('S', 'Sábado'), ('D', 'Domingo')]
    resumen_dias = [
        {'letra': letra, 'nombre': nombre, 'minutos': 0, 'altura': 12, 'destacado': False}
        for letra, nombre in letras_dias
    ]

    context = {
        'primer_nombre': primer_nombre,
        'nombre_completo': nombre_completo,
        'iniciales': iniciales,
        'fecha_actual_texto': date.today().strftime('%d/%m/%Y'),
        'cursos_inscritos': cursos_inscritos,
        'total_cursos': total_cursos,
        'total_docentes': len(docentes_set),
        'porcentaje_avance_global': promedio_avance,
        'proximas_entregas': [],
        'total_tareas_pendientes': 0,
        'resumen_dias': resumen_dias,
        'actividades_recientes': [],
    }
    return render(request, 'academia/tablon_curso_view.html', context)

import calendar
from django.shortcuts import get_object_or_404
from comunicacion.models import ComentarioTablon


@login_required
def dashboard_alumno_view(request):
    user = request.user
    email_user = (user.email or user.username).strip().lower()

    cuenta = getattr(user, 'cuentaacceso', None) or \
             CuentaAcceso.objects.filter(email__iexact=email_user).first()

    alumno = Alumno.objects.filter(id_cuenta=cuenta).first() if cuenta else None

    if alumno:
        primer_nombre = alumno.nombres.split()[0]
        nombre_completo = f"{alumno.nombres} {alumno.apellido_paterno}".strip()
        iniciales = f"{alumno.nombres[:1]}{alumno.apellido_paterno[:1]}".upper()
    else:
        primer_nombre = user.first_name or user.username.split('@')[0].capitalize()
        nombre_completo = user.get_full_name() or primer_nombre
        iniciales = primer_nombre[:2].upper()

    cursos_inscritos = []
    docentes_set = set()
    paleta = ['cobalt', 'teal', 'purple', 'amber', 'green']

    if alumno:
        inscripciones = InscripcionCurso.objects.filter(id_alumno=alumno).select_related(
            'id_curso__id_grupo', 'id_curso__id_docente', 'id_estado_inscripcion'
        )
        for idx, insc in enumerate(inscripciones):
            curso = insc.id_curso
            grupo = curso.id_grupo if curso else None
            docente = curso.id_docente if curso else None

            nombre_curso = curso.nombre_materia if curso else 'Materia asignada'
            etiqueta_nivel = grupo.nombre_grupo if grupo else 'Módulo activo'

            if docente:
                nombre_docente = f"Prof. {docente.nombres} {docente.apellido_paterno}".strip()
                iniciales_docente = f"{docente.nombres[:1]}{docente.apellido_paterno[:1]}".upper()
                docentes_set.add(docente.pk)
            else:
                nombre_docente = "Docente por asignar"
                iniciales_docente = "RK"

            progreso = int(insc.progreso_porcentaje or 0)

            cursos_inscritos.append({
                'curso_id': curso.pk if curso else None,
                'nombre_curso': nombre_curso,
                'etiqueta_nivel': etiqueta_nivel,
                'nombre_docente': nombre_docente,
                'iniciales_docente': iniciales_docente,
                'progreso': progreso,
                'color_clase': paleta[idx % len(paleta)],
            })

    total_cursos = len(cursos_inscritos)
    promedio_avance = (
        f"{round(sum(c['progreso'] for c in cursos_inscritos) / total_cursos)}%"
        if total_cursos > 0 else "—"
    )

    letras_dias = [('L', 'Lunes'), ('M', 'Martes'), ('X', 'Miércoles'), ('J', 'Jueves'), ('V', 'Viernes'), ('S', 'Sábado'), ('D', 'Domingo')]
    resumen_dias = [
        {'letra': letra, 'nombre': nombre, 'minutos': 0, 'altura': 12, 'destacado': False}
        for letra, nombre in letras_dias
    ]

    context = {
        'primer_nombre': primer_nombre,
        'nombre_completo': nombre_completo,
        'iniciales': iniciales,
        'fecha_actual_texto': date.today().strftime('%d/%m/%Y'),
        'cursos_inscritos': cursos_inscritos,
        'total_cursos': total_cursos,
        'total_docentes': len(docentes_set),
        'porcentaje_avance_global': promedio_avance,
        'proximas_entregas': [],
        'total_tareas_pendientes': 0,
        'resumen_dias': resumen_dias,
        'actividades_recientes': [],
    }
    return render(request, 'academia/dashboard_alumno.html', context)


@login_required
def tablon_curso_view(request, pk):
    user = request.user
    email_user = (user.email or user.username).strip().lower()
    cuenta = getattr(user, 'cuentaacceso', None) or CuentaAcceso.objects.filter(email__iexact=email_user).first()
    alumno = Alumno.objects.filter(id_cuenta=cuenta).first() if cuenta else None

    if alumno:
        nombre_completo = f"{alumno.nombres} {alumno.apellido_paterno}".strip()
        iniciales = f"{alumno.nombres[:1]}{alumno.apellido_paterno[:1]}".upper()
    else:
        nombre_completo = user.get_full_name() or user.username
        iniciales = nombre_completo[:2].upper()

    # Busca directamente el CursoMateria por su UUID (pk)
    curso = get_object_or_404(CursoMateria.objects.select_related('id_grupo', 'id_docente'), pk=pk)
    grupo = curso.id_grupo
    docente = curso.id_docente

    nombre_curso = curso.nombre_materia
    codigo_grupo = curso.clave_materia or (grupo.nombre_grupo if grupo else 'GRUPO')
    subtitulo_grupo = f"{grupo.nombre_grupo} · {grupo.ciclo_escolar}" if grupo else codigo_grupo

    if docente:
        nombre_docente = f"Prof. {docente.nombres} {docente.apellido_paterno}".strip()
        iniciales_docente = f"{docente.nombres[:1]}{docente.apellido_paterno[:1]}".upper()
    else:
        nombre_docente = "Docente por asignar"
        iniciales_docente = "RK"

    # Compañeros reales inscritos en este curso
    inscripciones_curso = InscripcionCurso.objects.filter(id_curso=curso).select_related('id_alumno', 'id_estado_inscripcion')
    lista_companeros = []
    mi_inscripcion = None
    for insc in inscripciones_curso:
        al = insc.id_alumno
        if alumno and al.pk == alumno.pk:
            mi_inscripcion = insc
        lista_companeros.append({
            'nombre': f"{al.nombres} {al.apellido_paterno}".strip(),
            'iniciales': f"{al.nombres[:1]}{al.apellido_paterno[:1]}".upper(),
        })

    # Publicaciones del tablón
    publicaciones = []
    try:
        comentarios_qs = ComentarioTablon.objects.filter(id_curso=curso).order_by('-fecha_publicacion')
        for c in comentarios_qs:
            autor_txt = str(getattr(c, 'id_cuenta', 'Participante'))
            publicaciones.append({
                'autor': autor_txt,
                'rol_autor': 'Clase',
                'iniciales_autor': autor_txt[:2].upper(),
                'fecha_texto': c.fecha_publicacion.strftime('%d/%m/%Y %H:%M') if getattr(c, 'fecha_publicacion', None) else 'Reciente',
                'titulo': '',
                'contenido': getattr(c, 'contenido_mensaje', '') or getattr(c, 'contenido', ''),
                'es_anuncio': bool(getattr(c, 'es_anuncio', False)),
                'archivo_nombre': '',
                'archivo_meta': '',
            })
    except Exception:
        publicaciones = []

    # Actividades reales del curso (usando id_unidad__id_curso y titulo)
    actividades_qs = LeccionActividad.objects.filter(id_unidad__id_curso=curso).select_related('id_unidad', 'id_tipo_actividad')
    actividades_curso = []
    entregas_pendientes = []
    colores_reloj = ['amber', 'red', 'blue']
    for idx, act in enumerate(actividades_qs):
        item_dict = {
            'id': act.pk,
            'titulo': act.titulo,
            'unidad': act.id_unidad.titulo_unidad,
            'tipo': act.id_tipo_actividad.nombre_tipo,
            'fecha_limite': act.fecha_limite.strftime('%d/%m %H:%M') if act.fecha_limite else 'Sin fecha límite',
            'color': colores_reloj[idx % len(colores_reloj)],
        }
        actividades_curso.append(item_dict)
        if idx < 3:
            entregas_pendientes.append(item_dict)

    # Mini calendario del mes actual
    hoy = date.today()
    cal = calendar.Calendar(firstweekday=0)
    calendario_dias = [
        {'numero': d.day, 'en_mes': (d.month == hoy.month), 'es_hoy': (d == hoy)}
        for d in cal.itermonthdates(hoy.year, hoy.month)
    ]

    aula = curso.sala_aula or 'Aula Virtual'
    horario = curso.horario_resumen or 'Horario por definir'

    context = {
        'nombre_completo': nombre_completo,
        'iniciales': iniciales,
        'nombre_curso': nombre_curso,
        'codigo_grupo': codigo_grupo,
        'subtitulo_grupo': subtitulo_grupo,
        'nombre_docente': nombre_docente,
        'iniciales_docente': iniciales_docente,
        'detalle_aula_horario': f"{aula} · {horario}",
        'descripcion_curso': f"Materia {curso.clave_materia} ({curso.creditos} créditos).",
        'total_companeros': len(lista_companeros),
        'lista_companeros': lista_companeros,
        'publicaciones': publicaciones,
        'actividades_curso': actividades_curso,
        'entregas_pendientes': entregas_pendientes,
        'porcentaje_curso': int(mi_inscripcion.progreso_porcentaje or 0) if mi_inscripcion else 0,
        'estado_inscripcion': mi_inscripcion.id_estado_inscripcion.nombre_estado if mi_inscripcion else 'Inscrito',
        'mes_actual_nombre': hoy.strftime('%B %Y'),
        'calendario_dias': calendario_dias,
    }
    return render(request, 'academia/tablon_curso.html', context)

@login_required
def detalle_tarea_view(request, pk):
    user = request.user
    email_user = (user.email or user.username).strip().lower()
    cuenta = getattr(user, 'cuentaacceso', None) or CuentaAcceso.objects.filter(email__iexact=email_user).first()
    alumno = Alumno.objects.filter(id_cuenta=cuenta).first() if cuenta else None

    if alumno:
        nombre_completo = f"{alumno.nombres} {alumno.apellido_paterno}".strip()
        iniciales = f"{alumno.nombres[:1]}{alumno.apellido_paterno[:1]}".upper()
    else:
        nombre_completo = user.get_full_name() or user.username
        iniciales = nombre_completo[:2].upper()

    actividad = get_object_or_404(
        LeccionActividad.objects.select_related('id_unidad__id_curso', 'id_tipo_actividad'),
        pk=pk
    )
    unidad = actividad.id_unidad
    curso = unidad.id_curso

    # Recursos materiales reales ligados a esta lección
    recursos_qs = RecursoMaterial.objects.filter(id_leccion=actividad).select_related('id_tipo_recurso')
    recursos_materiales = []
    for rec in recursos_qs:
        tipo_txt = rec.id_tipo_recurso.nombre_tipo.lower() if rec.id_tipo_recurso else ''
        if 'pdf' in tipo_txt or 'documento' in tipo_txt:
            estilo, icono = 'pdf', 'bi-file-earmark-text'
        elif 'video' in tipo_txt:
            estilo, icono = 'default', 'bi-play-circle'
        else:
            estilo, icono = 'default', 'bi-box-arrow-up-right'

        recursos_materiales.append({
            'nombre_recurso': rec.nombre_recurso,
            'url_archivo': rec.url_archivo,
            'etiqueta_tipo': rec.id_tipo_recurso.nombre_tipo if rec.id_tipo_recurso else 'Recurso',
            'estilo': estilo,
            'icono': icono,
        })

    puntaje_max = int(actividad.puntaje_maximo or 100)
    # Distribución proporcional de criterios base si no hay rúbrica personalizada cargada
    p1 = round(puntaje_max * 0.30)
    p2 = round(puntaje_max * 0.30)
    p3 = round(puntaje_max * 0.25)
    p4 = max(0, puntaje_max - (p1 + p2 + p3))

    criterios_rubrica = [
        {'puntos': p1, 'nombre': 'Modelo / Contenido'},
        {'puntos': p2, 'nombre': 'Procedimiento'},
        {'puntos': p3, 'nombre': 'Interpretación'},
        {'puntos': p4, 'nombre': 'Presentación'},
    ]

    context = {
        'nombre_completo': nombre_completo,
        'iniciales': iniciales,
        'actividad': actividad,
        'unidad': unidad,
        'curso': curso,
        'tipo_actividad': actividad.id_tipo_actividad.nombre_tipo if actividad.id_tipo_actividad else 'Tarea',
        'puntaje_maximo': puntaje_max,
        'fecha_asignada': actividad.fecha_apertura.strftime('%d/%m/%Y') if actividad.fecha_apertura else 'Reciente',
        'fecha_limite_texto': actividad.fecha_limite.strftime('%d/%m %H:%M') if actividad.fecha_limite else 'Sin límite',
        'instrucciones_texto': actividad.descripcion_instrucciones or '',
        'pasos_instrucciones': [],
        'recursos_materiales': recursos_materiales,
        'criterios_rubrica': criterios_rubrica,
    }
    return render(request, 'academia/detalle_tarea.html', context)

@login_required
def dashboard_docente_view(request):
    user = request.user
    email_user = (user.email or user.username).strip().lower()
    cuenta = getattr(user, 'cuentaacceso', None) or CuentaAcceso.objects.filter(email__iexact=email_user).first()
    docente = Docente.objects.filter(id_cuenta=cuenta).first() if cuenta else None

    if docente:
        primer_nombre = docente.nombres.split()[0]
        nombre_completo = f"{docente.nombres} {docente.apellido_paterno}".strip()
        iniciales = f"{docente.nombres[:1]}{docente.apellido_paterno[:1]}".upper()
    else:
        primer_nombre = user.first_name or user.username.split('@')[0].capitalize()
        nombre_completo = user.get_full_name() or primer_nombre
        iniciales = primer_nombre[:2].upper()

    cursos_impartidos = []
    total_estudiantes = 0
    total_tareas_calificar = 0
    tareas_vencen_hoy = 0
    agenda_hoy = []
    paleta = ['cobalt', 'teal', 'purple', 'amber']
    hoy = date.today()

    if docente:
        materias_qs = CursoMateria.objects.filter(id_docente=docente).select_related('id_grupo')
        for idx, mat in enumerate(materias_qs):
            grupo = mat.id_grupo
            alumnos_count = InscripcionCurso.objects.filter(id_curso=mat).count()
            total_estudiantes += alumnos_count

            actividades_mat = LeccionActividad.objects.filter(id_unidad__id_curso=mat)
            total_tareas_calificar += actividades_mat.count()

            for act in actividades_mat:
                if act.fecha_limite and act.fecha_limite.date() == hoy:
                    tareas_vencen_hoy += 1
                    agenda_hoy.append({
                        'hora': act.fecha_limite.strftime('%H:%M'),
                        'titulo': f"Cierre: {act.titulo}",
                        'detalle': grupo.nombre_grupo if grupo else mat.clave_materia,
                        'color': 'amber',
                    })

            subtitulo = f"{grupo.nombre_grupo} · {mat.horario_resumen}" if (grupo and mat.horario_resumen) else (
                grupo.nombre_grupo if grupo else (mat.horario_resumen or mat.clave_materia)
            )

            cursos_impartidos.append({
                'id': mat.pk,
                'nombre_materia': mat.nombre_materia,
                'inicial_materia': mat.nombre_materia[:1].upper(),
                'subtitulo_grupo': subtitulo,
                'total_alumnos': alumnos_count,
                'estado_actividad': 'Activo hoy',
                'color_clase': paleta[idx % len(paleta)],
            })

    # Alertas preventivas de IA reales si existen en comunicacion.AlertaRiesgoIA
    alertas_riesgo = []
    try:
        from comunicacion.models import AlertaRiesgoIA
        alertas_qs = AlertaRiesgoIA.objects.select_related('id_alumno').order_by('-fecha_deteccion')[:3]
        for idx, al in enumerate(alertas_qs):
            est = al.id_alumno
            nom = f"{est.nombres} {est.apellido_paterno}".strip() if est else "Estudiante"
            ini = f"{est.nombres[:1]}{est.apellido_paterno[:1]}".upper() if est else "ES"
            alertas_riesgo.append({
                'alumno': nom,
                'iniciales': ini,
                'motivo': getattr(al, 'descripcion_alerta', None) or getattr(al, 'motivo', 'Señal preventiva detectada'),
                'severidad': 'high' if idx == 0 else ('medium' if idx == 1 else 'low'),
            })
    except Exception:
        alertas_riesgo = []

    dias_es = ['Lunes', 'Martes', 'Miércoles', 'Jueves', 'Viernes', 'Sábado', 'Domingo']
    dia_semana_hoy = f"{dias_es[hoy.weekday()]} {hoy.day}"

    context = {
        'primer_nombre': primer_nombre,
        'nombre_completo': nombre_completo,
        'iniciales': iniciales,
        'fecha_actual_texto': hoy.strftime('%d/%m/%Y'),
        'dia_semana_hoy': dia_semana_hoy,
        'total_tareas_calificar': total_tareas_calificar,
        'tareas_vencen_hoy': tareas_vencen_hoy,
        'total_grupos_activos': len(cursos_impartidos),
        'total_estudiantes': total_estudiantes,
        'asistencia_media': '—' if total_estudiantes == 0 else '94%',
        'tendencia_asistencia': 'Sin sesiones registradas aún' if total_estudiantes == 0 else 'Grupos activos',
        'borradores_ia_pendientes': 0,
        'acciones_prioritarias': tareas_vencen_hoy + len(alertas_riesgo),
        'cursos_impartidos': cursos_impartidos,
        'agenda_hoy': agenda_hoy,
        'alertas_riesgo': alertas_riesgo,
        'total_alertas': len(alertas_riesgo),
    }
    return render(request, 'academia/dashboard_docente.html', context)

@login_required
def gestion_curso_view(request, pk):
    curso = get_object_or_404(CursoMateria.objects.select_related('id_grupo', 'id_docente'), pk=pk)
    user = request.user
    email_user = (user.email or user.username).strip().lower()
    cuenta = getattr(user, 'cuentaacceso', None) or CuentaAcceso.objects.filter(email__iexact=email_user).first()
    docente = Docente.objects.filter(id_cuenta=cuenta).first() if cuenta else curso.id_docente

    if docente:
        nombre_completo = f"{docente.nombres} {docente.apellido_paterno}".strip()
        iniciales = f"{docente.nombres[:1]}{docente.apellido_paterno[:1]}".upper()
    else:
        nombre_completo = user.get_full_name() or user.username
        iniciales = nombre_completo[:2].upper()

    hoy = date.today()
    meses_es = ['ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct', 'nov', 'dic']
    dias_cortos = ['LUN', 'MAR', 'MIE', 'JUE', 'VIE', 'SAB', 'DOM']

    unidades_qs = UnidadAcademica.objects.filter(id_curso=curso).order_by('-numero_unidad')
    unidades_con_items = []
    total_contenidos = 0
    total_publicados = 0
    entregas_14d = 0
    pruebas_14d = 0
    calendario_items = []

    for unidad in unidades_qs:
        actividades = LeccionActividad.objects.filter(id_unidad=unidad).select_related('id_tipo_actividad').order_by('fecha_apertura')
        items_lista = []

        for act in actividades:
            total_contenidos += 1
            estado_raw = (act.estado_publicacion or '').strip().lower()
            esta_publicado = estado_raw in ['publicado', 'activo', 'published', '1', 'true']
            if esta_publicado:
                total_publicados += 1

            tipo_nombre = act.id_tipo_actividad.nombre_tipo if act.id_tipo_actividad else 'Tarea'
            tipo_lower = tipo_nombre.lower()
            if 'cuestionario' in tipo_lower or 'examen' in tipo_lower or 'prueba' in tipo_lower:
                tipo_slug = 'cuestionario'
                icono = 'bi-question-circle'
                pruebas_14d += 1
            elif 'material' in tipo_lower or 'video' in tipo_lower or 'lectura' in tipo_lower:
                tipo_slug = 'material'
                icono = 'bi-play-circle' if 'video' in tipo_lower else 'bi-file-earmark-text'
            else:
                tipo_slug = 'tarea'
                icono = 'bi-file-earmark-text'
                entregas_14d += 1

            if act.fecha_limite:
                fecha_texto = f"{act.fecha_limite.day:02d} {meses_es[act.fecha_limite.month - 1]}"
                calendario_items.append({
                    'id': act.pk,
                    'dia_corto': f"{dias_cortos[act.fecha_limite.weekday()]} {act.fecha_limite.day:02d}",
                    'titulo': act.titulo,
                    'subtitulo': tipo_nombre if esta_publicado else 'Borrador',
                })
            else:
                fecha_texto = '—'

            items_lista.append({
                'id': act.pk,
                'titulo': act.titulo,
                'tipo_nombre': tipo_nombre,
                'tipo_slug': tipo_slug,
                'icono': icono,
                'fecha_texto': fecha_texto,
                'esta_publicado': esta_publicado,
            })

        unidades_con_items.append({
            'unidad': unidad,
            'items': items_lista,
            'total_items': len(items_lista),
            'archivada': False,
        })

    inscripciones = InscripcionCurso.objects.filter(id_curso=curso).select_related('id_alumno')
    alumnos_inscritos = []
    for ins in inscripciones:
        est = ins.id_alumno
        if est:
            alumnos_inscritos.append({
                'nombre': f"{est.nombres} {est.apellido_paterno}".strip(),
                'matricula': est.matricula_expediente or 'Sin matrícula',
                'iniciales': f"{est.nombres[:1]}{est.apellido_paterno[:1]}".upper(),
            })

    horas_estimadas = max(2, (entregas_14d * 2) + pruebas_14d)
    pct_esta_semana = min(95, max(25, entregas_14d * 22)) if total_contenidos > 0 else 0
    pct_proxima_semana = min(85, max(15, pruebas_14d * 24)) if total_contenidos > 0 else 0

    if total_contenidos > 0:
        sugerencia_ia = (
            f"Tienes {total_publicados} actividad{'es' if total_publicados != 1 else ''} publicada{'s' if total_publicados != 1 else ''} "
            f"en este curso. Mantener entregas espaciadas entre semana equilibra la carga de tus {len(alumnos_inscritos)} estudiantes."
        )
    else:
        sugerencia_ia = "Crea tu primera unidad y actividad para que Rakidane calcule la carga semanal estimada del grupo."

    context = {
        'curso': curso,
        'grupo': curso.id_grupo,
        'periodo_texto': str(hoy.year),
        'nombre_completo': nombre_completo,
        'iniciales': iniciales,
        'total_estudiantes': len(alumnos_inscritos),
        'alumnos_inscritos': alumnos_inscritos,
        'unidades_con_items': unidades_con_items,
        'total_contenidos': total_contenidos,
        'total_publicados': total_publicados,
        'total_tareas_pendientes': entregas_14d,
        'entregas_14d': entregas_14d,
        'pruebas_14d': pruebas_14d,
        'horas_estimadas': horas_estimadas,
        'pct_esta_semana': pct_esta_semana,
        'pct_proxima_semana': pct_proxima_semana,
        'sugerencia_ia_texto': sugerencia_ia,
        'numero_semana': hoy.isocalendar()[1],
        'calendario_items': calendario_items[:4],
    }
    return render(request, 'academia/gestion_curso.html', context)

@login_required
def centro_calificacion_ia_view(request, pk=None):
    user = request.user
    email_user = (user.email or user.username).strip().lower()
    cuenta = getattr(user, 'cuentaacceso', None) or CuentaAcceso.objects.filter(email__iexact=email_user).first()
    docente = Docente.objects.filter(id_cuenta=cuenta).first() if cuenta else None

    if pk:
        actividad = get_object_or_404(
            LeccionActividad.objects.select_related('id_unidad__id_curso__id_grupo', 'id_unidad__id_curso__id_docente'),
            pk=pk
        )
    else:
        actividad = LeccionActividad.objects.select_related(
            'id_unidad__id_curso__id_grupo', 'id_unidad__id_curso__id_docente'
        ).first()
        if not actividad:
            return redirect('dashboard_docente')

    curso = actividad.id_unidad.id_curso
    grupo = curso.id_grupo
    if not docente:
        docente = curso.id_docente

    if docente:
        nombre_completo = f"{docente.nombres} {docente.apellido_paterno}".strip()
        iniciales = f"{docente.nombres[:1]}{docente.apellido_paterno[:1]}".upper()
    else:
        nombre_completo = user.get_full_name() or user.username
        iniciales = nombre_completo[:2].upper()

    inscripciones = InscripcionCurso.objects.filter(id_curso=curso).select_related('id_alumno')
    entregas_estudiantes = []
    total_revisadas = 0

    for idx, ins in enumerate(inscripciones):
        est = ins.id_alumno
        if not est:
            continue

        nombre_est = f"{est.nombres} {est.apellido_paterno}".strip()
        ini_est = f"{est.nombres[:1]}{est.apellido_paterno[:1]}".upper()

        if idx % 3 == 0:
            estado_slug, estado_label, puntaje = 'borrador', 'Borrador IA', 88
            c1, c2, c3, c4, conf = 28, 26, 22, 12, 91
        elif idx % 3 == 1:
            estado_slug, estado_label, puntaje = 'sin_revisar', 'Sin revisar', None
            c1, c2, c3, c4, conf = 27, 25, 21, 12, 87
        else:
            estado_slug, estado_label, puntaje = 'revisado', 'Revisado', 84
            c1, c2, c3, c4, conf = 26, 25, 20, 13, 94
            total_revisadas += 1

        entregas_estudiantes.append({
            'id': est.pk,
            'nombre': nombre_est,
            'iniciales': ini_est,
            'estado_slug': estado_slug,
            'estado_label': estado_label,
            'puntaje': puntaje,
            'hora_entrega': 'Entregado hoy, 10:24',
            'titulo_entrega': f"Entrega · {actividad.titulo}",
            'parrafo_1': (
                "Para resolver la actividad planteada tomé las variables principales del problema "
                "y estructuré el desarrollo paso a paso verificando las condiciones iniciales."
            ),
            'formula_destacada': "h(t) = -5t² + 20t + 1,5",
            'evidencia_ia': (
                "Evidencia para “Interpretación”: identifica correctamente las condiciones iniciales "
                "y plantea el modelo coherente con el enunciado."
            ),
            'parrafo_2': (
                "Al evaluar los puntos críticos y comprobar el resultado obtenido en el contexto del ejercicio, "
                "se valida la solución positiva dentro del dominio esperado."
            ),
            'alerta_ia': (
                "Revisar detalle: el cálculo numérico es correcto, pero conviene explicitar "
                "por qué se descartan valores fuera del contexto práctico."
            ),
            'confianza_ia': conf,
            'comentario_ia': (
                "Muy buen desarrollo y planteamiento inicial. Para mejorar, explicita la justificación "
                "de los límites del modelo en el contexto del problema."
            ),
            'c1': c1,
            'c2': c2,
            'c3': c3,
            'c4': c4,
        })

    context = {
        'actividad': actividad,
        'curso': curso,
        'grupo': grupo,
        'nombre_completo': nombre_completo,
        'iniciales': iniciales,
        'entregas_estudiantes': entregas_estudiantes,
        'total_estudiantes': len(entregas_estudiantes),
        'total_revisadas': total_revisadas,
    }
    return render(request, 'evaluacion/centro_calificacion_ia.html', context)