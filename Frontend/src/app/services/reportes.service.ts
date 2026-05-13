import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';

@Injectable({ providedIn: 'root' })
export class ReportesService {
  private baseUrl = 'http://localhost:5000/api';

  constructor(private http: HttpClient) {}

  obtenerEstadisticas(): Observable<any> {
    return this.http.get(`${this.baseUrl}/estadisticas-generales`);
  }

  generarReporte(filtros: any): Observable<any[]> {
    return this.http.post<any[]>(`${this.baseUrl}/reportes/generar`, filtros);
  }
}
