import { Component, OnInit, AfterViewInit, ViewChild, ElementRef, Inject, PLATFORM_ID, } from '@angular/core';
import { InscripcionesService } from '../../../services/inscripciones.service';
import { FormsModule } from '@angular/forms';
import { isPlatformBrowser,CommonModule } from '@angular/common';
import { Router } from '@angular/router';

// Importación correcta de Flatpickr
import flatpickr from 'flatpickr';
import { Spanish } from 'flatpickr/dist/l10n/es.js';

@Component({
  selector: 'app-inscripcion-form',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './inscripcion-form.component.html',
  styleUrls: ['./inscripcion-form.component.css']
})
export class InscripcionFormComponent implements OnInit, AfterViewInit {
  // Referencia al input del HTML para Flatpickr
  @ViewChild('calendarInput') calendarInput!: ElementRef;

  beneficiarioSeleccionado: any = null;
  itemSeleccionado: any = null;
  fechasSeleccionadas: string[] = [];
  instance: any; // Instancia del calendario
  terminoBusqueda: string = '';
  beneficiariosFiltrados: any[] = [];
  mostrarDropdown: boolean = false;

  inscripcion: any = {
    beneficiario_id: '',
    id_item: '',
    num_sesiones: 1,
    descuento_porcentaje: 0,
    fecha_inscripcion: new Date().toISOString().split('T')[0],
    estado: 'Inscrito (Sin Pagar)',
  };

  tipoSeleccionado: number = 0;
  listaBeneficiarios: any[] = [];
  listaProgramas: any[] = [];
  listaServicios: any[] = [];
  listaFiltrada: any[] = [];

  subtotal: number = 0;
  montoDescuento: number = 0;
  total: number = 0;

  constructor(private router: Router,private service: InscripcionesService, @Inject(PLATFORM_ID) private platformId: Object) {}

  ngOnInit() {
    this.cargarListas();
  }

  // Inicializamos el calendario después de que la vista cargue
  ngAfterViewInit() {
  // Solo ejecuta esto si NO es el servidor
  if (isPlatformBrowser(this.platformId)) {
    this.initCalendar();
  }
}
  initCalendar() {
    this.instance = flatpickr(this.calendarInput.nativeElement, {
      mode: "multiple",
      dateFormat: "Y-m-d",
      locale: Spanish,
      minDate: "today",
      onChange: (selectedDates, dateStr, instance) => {
        const max = this.inscripcion.num_sesiones || 1;

        // Bloqueo de límite
        if (selectedDates.length > max) {
          alert(`Límite alcanzado: Solo puedes seleccionar ${max} sesiones.`);
          selectedDates.pop(); // Quitamos la sobrante
          instance.setDate(selectedDates); // Actualizamos el calendario
        }

        // Sincronizamos con nuestra variable de TypeScript
        this.fechasSeleccionadas = selectedDates.map(d =>
          instance.formatDate(d, "Y-m-d")
        );
      }
    });
  }

  // Método para cuando el usuario cambia el número de sesiones manualmente
  actualizarLimite() {
    this.fechasSeleccionadas = [];
    if (this.instance) {
      this.instance.clear(); // Limpiamos el calendario visualmente
    }
    this.calcularCostos();
  }

  cargarListas() {
    this.service.getBeneficiarios().subscribe({
    next: (data) => {
      this.listaBeneficiarios = data;
      this.beneficiariosFiltrados = data; // Inicializa con todos
    },
    error: (err) => console.error("Error beneficiarios:", err)
    });
    this.service.getBeneficiarios().subscribe({
      next: (data) => this.listaBeneficiarios = data,
      error: (err) => console.error("Error beneficiarios:", err)
    });

    this.service.getProgramas().subscribe({
      next: (data) => this.listaProgramas = data,
      error: (err) => console.error("Error programas:", err)
    });

    this.service.getServicios().subscribe({
      next: (data) => this.listaServicios = data,
      error: (err) => console.error("Error servicios:", err)
    });
  }

  alCambiarBeneficiario() {
    if (!this.inscripcion.beneficiario_id) {
      this.beneficiarioSeleccionado = null;
      return;
    }
    const idBusqueda = Number(this.inscripcion.beneficiario_id);
    this.beneficiarioSeleccionado = this.listaBeneficiarios.find(
      b => Number(b.id_beneficiario) === idBusqueda
    );
  }

  seleccionarTipo(idArea: number) {
    this.tipoSeleccionado = idArea;
    this.listaFiltrada = (idArea === 1) ? this.listaProgramas : this.listaServicios;
    this.inscripcion.id_item = '';
    this.itemSeleccionado = null;
    this.calcularCostos();
  }

  alCambiarItem() {
    this.itemSeleccionado = this.listaFiltrada.find(p =>
      (this.tipoSeleccionado === 1 ? p.id_programa : p.id_servicio) == this.inscripcion.id_item
    );
    this.calcularCostos();
  }

  calcularCostos() {
    const costoBase = this.itemSeleccionado?.costo_sesion || 0;
    this.subtotal = this.inscripcion.num_sesiones * costoBase;
    this.montoDescuento = (this.subtotal * this.inscripcion.descuento_porcentaje) / 100;
    this.total = this.subtotal - this.montoDescuento;
  }

  guardarInscripcion() {
    const datosFinales = {
      ...this.inscripcion,
      id_area: this.tipoSeleccionado,
      total: this.total,
      fechas_sesiones: this.fechasSeleccionadas
    };

    this.service.crearInscripcion(datosFinales).subscribe({
      next: (res) => {
        alert('¡Inscripción registrada exitosamente!');
        this.limpiarFormulario();
      },
      error: (err) => alert('Error al procesar el registro.')
    });
  }

  limpiarFormulario() {
    this.inscripcion = {
      beneficiario_id: '',
      id_item: '',
      num_sesiones: 1,
      descuento_porcentaje: 0,
      fecha_inscripcion: new Date().toISOString().split('T')[0],
      estado: 'Inscrito (Sin Pagar)'
    };
    this.fechasSeleccionadas = [];
    if (this.instance) this.instance.clear();
    this.beneficiarioSeleccionado = null;
    this.itemSeleccionado = null;
    this.tipoSeleccionado = 0;
    this.subtotal = 0;
    this.montoDescuento = 0;
    this.total = 0;
  }
  eliminarFecha(index: number) {
  // 1. Eliminamos la fecha de nuestro arreglo de TypeScript
  this.fechasSeleccionadas.splice(index, 1);

  // 2. IMPORTANTE: Actualizamos la instancia de Flatpickr
  // Esto hace que el círculo azul del calendario se desmarque
  if (this.instance) {
    this.instance.setDate(this.fechasSeleccionadas);
  }
}
  filtrarBeneficiarios() {
  this.mostrarDropdown = true;
  const termino = this.terminoBusqueda.toLowerCase();
  this.beneficiariosFiltrados = this.listaBeneficiarios.filter(b =>
    `${b.nombre} ${b.apellido_paterno}`.toLowerCase().includes(termino)
  );
  }
  seleccionarBeneficiario(b: any) {
  this.inscripcion.beneficiario_id = b.id_beneficiario;
  this.terminoBusqueda = `${b.nombre} ${b.apellido_paterno}`;
  this.beneficiarioSeleccionado = b;
  this.mostrarDropdown = false;
  this.alCambiarBeneficiario();
  }
  irAlDashboard() {
    this.router.navigate(['/dashboard']);
  }
}

