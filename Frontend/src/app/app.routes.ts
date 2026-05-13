import { Routes } from '@angular/router';
import { BeneficiarioFormComponent } from './pages/beneficiarios/beneficiario-form/beneficiario-form.component';
import { InscripcionFormComponent } from './pages/inscripciones/inscripcion-form/inscripcion-form.component';
import { GestionPagosComponent } from './pages/gestion-pagos/gestion-pagos.component';
import { DashboardComponent } from "./pages/dashboard/dashboard.component";
import { ReportesComponent } from './pages/reportes/reportes.component';
import { LoginComponent } from './pages/login/login.component';
// Asegúrate de importar tu guard
import { adminGuard } from './core/guards/auth.guard';


export const routes: Routes = [
  // 1. Redirección automática al entrar
  { path: '', redirectTo: 'login', pathMatch: 'full' },

  // 2. Ruta de Login
  { path: 'login', component: LoginComponent },

  // 3. Dashboard (protegido si quieres que nadie entre sin loguearse)
  { path: 'dashboard', component: DashboardComponent },

  // 4. Rutas de gestión (puedes añadir el guard también al dashboard si lo deseas)
  { path: 'beneficiarios/crear', component: BeneficiarioFormComponent },
  { path: 'beneficiarios/editar/:id', component: BeneficiarioFormComponent },
  { path: 'inscripciones/nueva', component: InscripcionFormComponent },
  { path: 'pagos', component: GestionPagosComponent },

  // 5. Ruta protegida para administradores
  {
    path: 'reportes',
    component: ReportesComponent,
    canActivate: [adminGuard]
  }
];
