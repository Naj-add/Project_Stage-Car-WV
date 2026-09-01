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

      // =========================================
      // USER MANAGEMENT
      // =========================================

      {
        path: 'users',

        loadComponent: () =>
          import('./pages/admin/users/users')
            .then(m => m.Users)
      },


      // =========================================
      // CLIENT MANAGEMENT
      // =========================================

      {
        path: 'clients',

        loadComponent: () =>
          import('./pages/admin/clients/clients')
            .then(m => m.Clients)
      },
      {
        path: 'vehicles',
        loadComponent: () =>
          import('./pages/admin/vehicles/vehicles')
            .then(m => m.Vehicles)
      },
      {
        path: 'sections',

        loadComponent: () =>
          import('./pages/admin/sections/sections')
            .then(m => m.Sections)
      }  

    ]
  }

];