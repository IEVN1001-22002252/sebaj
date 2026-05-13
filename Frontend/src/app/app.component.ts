import { Component, OnInit } from '@angular/core';
import { TestService } from './services/test.service';
import { RouterOutlet } from '@angular/router';

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [RouterOutlet],
  template: `<router-outlet></router-outlet>`
})
export class AppComponent implements OnInit {

  constructor(private testService: TestService) {}

  ngOnInit(): void {
    this.testService.testConexion().subscribe({
      next: (res) => {
        console.log('Respuesta del backend:', res);
      },
      error: (err) => {
        console.error('Error de conexión:', err);
      }
    });
  }
}
