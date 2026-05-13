import { Component, OnInit } from '@angular/core';
import { PagosService } from '../../services/pagos.service';
import { InscripcionesService } from '../../services/inscripciones.service';
import { FormsModule } from '@angular/forms';
import { CommonModule } from '@angular/common';
import { Router } from '@angular/router';
import { ChangeDetectorRef } from '@angular/core';
import { BehaviorSubject } from 'rxjs';

@Component({
  selector: 'app-gestion-pagos',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './gestion-pagos.component.html',
  styleUrls: ['./gestion-pagos.component.css']
})
export class GestionPagosComponent implements OnInit {
  // Modelo principal del pago
  pago: any = {
    beneficiario_id: '',
    id_inscripcion: '',
    usuario_registro: 'Admin',
    monto_pagado: 0,
    metodo_pago: 'Efectivo'
  };
  listaDeudoresIds$ = new BehaviorSubject<number[]>([]);

  tipoSeleccionado: number = 0; // 1: Talleres, 2: Consultas
  beneficiarioSeleccionado: any = null;
  inscripcionSeleccionada: any = null;
  terminoBusqueda: string = '';
  beneficiariosFiltrados: any[] = [];
  mostrarDropdown: boolean = false;

  listaBeneficiarios: any[] = [];
  listaPendientes: any[] = [];
  listaDeudoresIds: number[] = [];

  constructor(
    private router: Router,
    private pagosService: PagosService,
    private inscripcionesService: InscripcionesService,
    private cd: ChangeDetectorRef
  ) {}

  ngOnInit() {
    this.cargarBeneficiarios();
    this.cargarIdsDeudores();
  }

  /**
   * Calcula el total real restando el porcentaje de descuento al monto base
   */
  get totalConDescuento(): number {
    if (!this.inscripcionSeleccionada) return 0;
    const base = this.inscripcionSeleccionada.monto_base || 0;
    const desc = this.inscripcionSeleccionada.descuento || 0;
    return base * (1 - desc / 100);
  }

  cargarBeneficiarios() {
  // 1. Cargamos beneficiarios
  this.inscripcionesService.getBeneficiarios().subscribe((data: any) => {
    this.listaBeneficiarios = data;
    this.beneficiariosFiltrados = data;
  });

  // 2. Cargamos inscripciones para identificar deudores
  // (Asumiendo que tienes un método getAllInscripciones o similar)
  this.inscripcionesService.getInscripciones().subscribe((inscripciones: any[]) => {
    this.listaDeudoresIds = [...new Set(
      inscripciones
        .filter(i => i.saldo_pendiente > 0)
        .map(i => i.beneficiario_id)
    )];
  });
  }
  cargarIdsDeudores() {
  this.pagosService.getBeneficiariosConDeuda().subscribe({
    next: (ids: number[]) => {
      // Emitimos el nuevo valor al BehaviorSubject
      this.listaDeudoresIds$.next(ids);
    }
  });
  }
  tieneDeuda(id: any): boolean {
  return this.listaDeudoresIds$.getValue().includes(Number(id));
  }
  onBeneficiarioChange() {
    this.beneficiarioSeleccionado = this.listaBeneficiarios.find(
      b => b.id_beneficiario == this.pago.beneficiario_id
    );

    this.listaPendientes = [];
    this.pago.id_inscripcion = '';
    this.inscripcionSeleccionada = null;
    this.tipoSeleccionado = 0;
    this.pago.monto_pagado = 0;
  }

  seleccionarTipo(idArea: number) {
    this.tipoSeleccionado = idArea;
    this.pago.id_inscripcion = '';
    this.inscripcionSeleccionada = null;
    this.pago.monto_pagado = 0;

    if (this.pago.beneficiario_id) {
      this.pagosService.getPendientesPorArea(this.pago.beneficiario_id, idArea)
        .subscribe((data: any) => {
          this.listaPendientes = data || [];
        });
    }
  }

  onInscripcionChange() {
    this.inscripcionSeleccionada = this.listaPendientes.find(
      i => i.id_inscripcion == this.pago.id_inscripcion
    );

    if (this.inscripcionSeleccionada) {
      // Sugerimos pagar el saldo pendiente que calculamos en el backend
      this.pago.monto_pagado = this.inscripcionSeleccionada.saldo_pendiente;
    }
  }
  get totalARecaudar(): number {
    return this.inscripcionSeleccionada?.saldo_pendiente || 0;
  }

  cobrarInscripcion() {
    if (!this.inscripcionSeleccionada) {
      alert("Por favor, seleccione una inscripción.");
      return;
    }

    // Validación: No permitir montos negativos o cero
    if (this.pago.monto_pagado <= 0) {
      alert("Por favor, ingrese un monto válido mayor a 0.");
      return;
    }

    // Validación: Evitar que paguen más del total de la deuda (opcional, según tu regla de negocio)
    if (this.pago.monto_pagado > this.totalConDescuento) {
      const confirmar = confirm(`El monto ingresado ($${this.pago.monto_pagado}) es mayor al total debido ($${this.totalConDescuento}). ¿Desea continuar?`);
      if (!confirmar) return;
    }

    // Construimos el objeto exacto que espera el Backend
    const datosPago = {
      id_inscripcion: this.pago.id_inscripcion,
      monto_pagado: this.pago.monto_pagado,
      metodo_pago: this.pago.metodo_pago,
      usuario_cobro: this.pago.usuario_registro
    };

    this.pagosService.registrarCobro(datosPago).subscribe({
      next: (res: any) => {
        alert(`¡Pago registrado con éxito! Estado actual: ${res.nuevo_estado}`);
        this.limpiarFormulario();
      },
      error: (err) => {
        console.error(err);
        alert('Error al registrar el pago. Verifique la consola del servidor.');
      }
    });
  }

  limpiarFormulario() {
    this.pago = {
      beneficiario_id: '',
      id_inscripcion: '',
      usuario_registro: 'Admin',
      monto_pagado: 0,
      metodo_pago: 'Efectivo'
    };
    this.terminoBusqueda = '';
    this.beneficiarioSeleccionado = null;
    this.inscripcionSeleccionada = null;
    this.listaPendientes = [];
    this.tipoSeleccionado = 0;
  }
  filtrarBeneficiarios() {
  this.mostrarDropdown = true;
  const termino = this.terminoBusqueda.toLowerCase();
  this.beneficiariosFiltrados = this.listaBeneficiarios.filter(b =>
    `${b.nombre} ${b.apellido_paterno}`.toLowerCase().includes(termino)
  );
  }
  seleccionarBeneficiario(b: any) {
  this.pago.beneficiario_id = b.id_beneficiario;
  this.terminoBusqueda = `${b.nombre} ${b.apellido_paterno}`;
  this.beneficiarioSeleccionado = b;
  this.mostrarDropdown = false;

  // Llamamos a tu función original para cargar los datos
  this.onBeneficiarioChange();
}
  irAlDashboard() {
  this.router.navigate(['/dashboard']);
}
}
