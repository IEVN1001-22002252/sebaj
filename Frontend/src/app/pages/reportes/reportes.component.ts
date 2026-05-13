import { Component, OnInit } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { FormsModule } from '@angular/forms';
import { CommonModule } from '@angular/common';
import { Router } from '@angular/router';
import { ReportesService } from '../../services/reportes.service'; // Importas tu nuevo servicio

@Component({
  selector: 'app-reportes',
  standalone: true,
  imports: [CommonModule, FormsModule], // Asegúrate de incluir FormsModule
  templateUrl: 'reportes.component.html',
})
export class ReportesComponent implements OnInit {

  estadisticas = { dia: 0, semana: 0, mes: 0 };
  resultados: any[] = [];
  filtros = {
  tipo_reporte: 'general',
  fecha_inicio: '', // Formato 'YYYY-MM-DD'
  fecha_fin: ''     // Formato 'YYYY-MM-DD'
};

  constructor(
    private http: HttpClient,
    private router: Router,
    private service: ReportesService // Inyectas el servicio
  ) {}

  ngOnInit() {
    this.cargarEstadisticas();
  }

  cargarEstadisticas() {
  // Nota el uso de 'http://localhost:5000'
  this.http.get<any>('http://localhost:5000/api/reportes/estadisticas').subscribe(data => {
    this.estadisticas = data;
  }, error => {
    console.error("Error al conectar con Flask:", error);
  });
}
  generarReporte() {
    this.service.generarReporte(this.filtros).subscribe({
      next: (data) => this.resultados = data,
      error: (err) => console.error("Error:", err)
    });
  }
  descargarExcel() {
  // AGREGA 'http://localhost:5000' antes de '/api/...'
  this.http.post('http://localhost:5000/api/reportes/descargar', this.filtros, {
    responseType: 'blob'
  }).subscribe(
    blob => {
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = 'reporte_maison_trece.xlsx';
      a.click();
      window.URL.revokeObjectURL(url);
    },
    error => {
      console.error("Error al descargar el archivo:", error);
    }
  );
}
  irAlDashboard() {
    this.router.navigate(['/dashboard']);
  }
}
