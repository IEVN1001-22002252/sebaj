import { environment } from './../../environments/environment.prod';
import { HttpClient } from '@angular/common/http';
import { Injectable } from '@angular/core';

@Injectable({
  providedIn: 'root'
})
export class TestService {

  private apiUrl = environment.apiUrl;

  constructor(private http: HttpClient) {}

  testConexion() {
    return this.http.get(`${this.apiUrl}/test`);
  }
}
