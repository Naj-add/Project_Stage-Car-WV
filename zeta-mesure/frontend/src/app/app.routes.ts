import { Routes } from '@angular/router';

import { Login } from './pages/login/login';

export const routes: Routes = [

  // =========================================
  // LOGIN
  // =========================================

  {
    path: '',
    redirectTo: 'login',
    pathMatch: 'full'
  },

  {
    path: 'login',
    component: Login
  },


  // =========================================
  // ADMIN
  // =========================================

  {
    path: 'admin',

    loadComponent: () =>
      import('./layouts/admin-layout/admin-layout')
        .then(m => m.AdminLayout),

    children: [

      // USER MANAGEMENT

      {
        path: 'users',

        loadComponent: () =>
          import('./pages/admin/users/users')
            .then(m => m.Users)
      }

    ]
  }

];