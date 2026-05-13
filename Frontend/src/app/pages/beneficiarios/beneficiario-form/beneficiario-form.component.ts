import { Component, OnInit } from '@angular/core';
import { ActivatedRoute, Router } from '@angular/router';
import { BeneficiariosService } from '../../../services/beneficiarios.service';
import { FormsModule } from '@angular/forms';
import { CommonModule } from '@angular/common';

@Component({
  selector: 'app-beneficiario-form',
  templateUrl: './beneficiario-form.component.html',
  standalone: true,
  imports: [CommonModule, FormsModule],
})
export class BeneficiarioFormComponent implements OnInit {

  // Objeto para el formulario
  beneficiario: any = {};

  // Variables de control
  id: number | null = null;
  editando: boolean = false;
  listaBeneficiarios: any[] = [];

  constructor(
    private router: Router,
    private route: ActivatedRoute,
    private service: BeneficiariosService
  ) {
    // Inicializamos el objeto vacío con la estructura correcta
    this.limpiarFormulario();
  }

  ngOnInit() {
    this.listarBeneficiarios();

    // Detectar edición por URL (opcional si usas la misma página)
    const idParam = this.route.snapshot.paramMap.get('id');
    if (idParam) {
      this.id = Number(idParam);
      this.editando = true;
      this.cargarDatosParaEditar(this.id);
    }
  }

  // --- MÉTODOS DE DATOS ---

  listarBeneficiarios() {
    this.service.listar().subscribe({
      next: (data) => this.listaBeneficiarios = data,
      error: (err) => console.error('Error al obtener lista', err)
    });
  }

  cargarDatosParaEditar(id: number) {
    this.service.obtenerPorId(id).subscribe({
      next: (data) => {
        this.beneficiario = { ...data };
        // Formatear fecha para el input type="date"
        if (this.beneficiario.fecha_nacimiento) {
          this.beneficiario.fecha_nacimiento = this.beneficiario.fecha_nacimiento.split('T')[0];
        }
      },
      error: () => alert('Error al cargar datos del beneficiario')
    });
  }

  // --- ACCIONES DEL FORMULARIO ---

  guardar() {
    this.service.crear(this.beneficiario).subscribe({
      next: () => {
        alert('Registrado con éxito');
        this.limpiarFormulario();
        this.listarBeneficiarios();
      },
      error: (err) => {
        console.error(err);

        // Verificamos si el error viene del backend con el código 409 (Conflict)
        if (err.status === 409) {
          alert('¡Atención! Ya existe un beneficiario registrado con esta CURP.');
        } else {
          alert('Error al registrar: ' + (err.error?.error || 'Verifique los datos'));
        }
      }
    });
  }

  actualizar() {
    if (this.id) {
      this.service.actualizar(this.id, this.beneficiario).subscribe({
        next: () => {
          alert('Actualizado correctamente');
          this.limpiarFormulario();
          this.listarBeneficiarios();
        },
        error: () => alert('Error al actualizar')
      });
    }
  }

  desactivar(id: number) {
    if (confirm('¿Está seguro de desactivar este registro?')) {
      this.service.desactivar(id).subscribe({
        next: () => {
          alert('Beneficiario desactivado');
          this.listarBeneficiarios();
        },
        error: () => alert('Error al desactivar')
      });
    }
  }

  // --- UTILIDADES ---

  seleccionarBeneficiario(item: any) {
    this.editando = true;
    // IMPORTANTE: Tu API usa id_beneficiario
    this.id = item.id_beneficiario;

    // Clonamos el objeto para no editar la tabla directamente
    this.beneficiario = { ...item };

    // Limpiamos la fecha para el input date
    if (this.beneficiario.fecha_nacimiento) {
      this.beneficiario.fecha_nacimiento = this.beneficiario.fecha_nacimiento.split('T')[0];
    }

    window.scrollTo({ top: 0, behavior: 'smooth' });
  }

  limpiarFormulario() {
    this.beneficiario = {
      nombre: '',
      apellido_paterno: '',
      apellido_materno: '',
      curp: '',
      fecha_nacimiento: '',
      sexo: '',
      telefono: '',
      direccion: '',
      estado: 'Activo',
      correo: '',
      // NUEVOS CAMPOS INICIALIZADOS
      escolaridad: '',
      grado_estudio: '',
      tiene_discapacidad: 'No',
      cual_discapacidad: '',
      nombre_tutor: '',
      telefono_tutor: '',
      parentesco_tutor: ''
    };
    this.editando = false;
    this.id = null;
  }
  irAlDashboard() {
  this.router.navigate(['/dashboard']);
}
}
