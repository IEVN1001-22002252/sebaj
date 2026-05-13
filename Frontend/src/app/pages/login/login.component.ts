import { Component } from '@angular/core';
import { AuthService } from '../../services/auth.service';
import { Router } from '@angular/router';
import { FormsModule } from '@angular/forms';

@Component({
  selector: 'app-login',
  imports: [FormsModule],
  templateUrl: './login.component.html',
  styleUrl: './login.component.css'
})
export class LoginComponent {
  credenciales = { correo: '', contrasena: '' };

  constructor(private authService: AuthService, private router: Router) {}

  login() {
    this.authService.login(this.credenciales).subscribe({
      next: (res: any) => {
        // Redirigir al dashboard después de iniciar sesión
        this.router.navigate(['/dashboard']);
      },
      error: (err) => {
        alert('Credenciales incorrectas. Por favor, intenta de nuevo.');
      }
    });
  }
}
