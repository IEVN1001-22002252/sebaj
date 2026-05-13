import { Component } from '@angular/core';
import { Router } from '@angular/router';
import { CommonModule } from '@angular/common';
import { AuthService } from '../../services/auth.service';

@Component({
  selector: 'app-dashboard',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './dashboard.component.html',
  styleUrls: ['./dashboard.component.css']
})
export class DashboardComponent {

  constructor(private authService: AuthService, private router: Router) {}

  get isAdmin(): boolean {
    return this.authService.rol === 'admin';
  }
  cerrarSesion() {
    this.authService.logout();
    this.router.navigate(['/login']);
  }
  navegar(ruta: string): void {
    if (ruta) {
      this.router.navigate([`/${ruta}`]);
    }
  }

}
