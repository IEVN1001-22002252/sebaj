import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';

@Injectable({
  providedIn: 'root'
})
export class InscripcionesService {
  private apiUrl = 'http://localhost:5000/api'; // Ajusta a tu URL de Flask

  constructor(private http: HttpClient) {}

  // Para llenar el primer Select
  getBeneficiarios(): Observable<any[]> {
    return this.http.get<any[]>(`${this.apiUrl}/beneficiarios`);
  }

  // Para llenar el segundo Select (asumiendo que tienes esta ruta)
  getProgramas(): Observable<any[]> {
    return this.http.get<any[]>(`${this.apiUrl}/programas`);
  }
  getServicios(): Observable<any[]> {
    return this.http.get<any[]>(`${this.apiUrl}/servicios`);
  }

  // Para guardar la nueva inscripción
  crearInscripcion(datos: any): Observable<any> {
    return this.http.post(`${this.apiUrl}/inscripciones`, datos);
  }
  getInscripciones(): Observable<any[]> {
  return this.http.get<any[]>(`${this.apiUrl}/inscripciones`);
  }
}
