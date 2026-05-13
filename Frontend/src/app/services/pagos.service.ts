import { HttpClient } from '@angular/common/http';
import { Injectable } from '@angular/core';
import { Observable } from 'rxjs/internal/Observable';

@Injectable({ providedIn: 'root' })
export class PagosService {
  private url = 'http://localhost:5000/api'; // Ajusta según tu puerto

  constructor(private http: HttpClient) {}

  // Busca las deudas de un beneficiario
  getPendientes(id: number): Observable<any[]> {
  return this.http.get<any[]>(`${this.url}/pendientes/${id}`);
  }

  // Registra el pago en caja
  registrarCobro(datos: any): Observable<any> {
    return this.http.post(`${this.url}/registrar-cobro`, datos);
  }
  getPendientesPorArea(idBeneficiario: number, idArea: number) {
    return this.http.get(`${this.url}/pendientes/${idBeneficiario}/${idArea}`);
  }
  getBeneficiariosConDeuda(): Observable<number[]> {
  return this.http.get<number[]>(`${this.url}/beneficiarios-con-deuda`);
  }
}
