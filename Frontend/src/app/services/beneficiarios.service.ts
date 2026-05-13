import { HttpClient } from '@angular/common/http';
import { Injectable } from '@angular/core';
import { Observable } from 'rxjs';

@Injectable({
  providedIn: 'root'
})
export class BeneficiariosService {

  private api = 'http://localhost:5000/api/beneficiarios';

  constructor(private http: HttpClient) {}

  // Nuevo método para traer un solo registro
  obtenerPorId(id: number): Observable<any> {
    return this.http.get<any>(`${this.api}/${id}`);
  }

  crear(data: any) {
    return this.http.post(this.api, data);
  }

  listar(): Observable<any[]> {
    return this.http.get<any[]>(this.api);
  }

  actualizar(id: number, data: any) {
    return this.http.put(`${this.api}/${id}`, data);
  }

  desactivar(id: number) {
    return this.http.patch(`${this.api}/${id}/desactivar`, {});
  }
}
