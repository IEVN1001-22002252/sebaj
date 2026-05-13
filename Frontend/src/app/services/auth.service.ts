import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { tap } from 'rxjs/operators';

@Injectable({ providedIn: 'root' })
export class AuthService {
  private url = 'http://localhost:5000/api/login';

  constructor(private http: HttpClient) {}

  login(credentials: any) {
    return this.http.post(this.url, credentials).pipe(
      tap((res: any) => {
        localStorage.setItem('token', res.access_token);
        localStorage.setItem('rol', res.rol); // Guardamos el rol para el *ngIf
      })
    );
  }

  logout() {
    localStorage.clear();
  }

  get rol() { return localStorage.getItem('rol'); }
  get token() { return localStorage.getItem('token'); }
}
