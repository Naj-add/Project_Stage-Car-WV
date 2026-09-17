import { Routes } from '@angular/router';

import { Login } from './pages/login/login';
import { Dashboard } from './pages/agent/dashboard/dashboard';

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

      {
        path: 'dashboard',
        loadComponent: () =>
          import('./pages/admin/dashboard/dashboard') 
            .then(m => m.AdminDashboard)    
      },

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
      },
      {
        path: 'products',
        loadComponent: () =>
          import('./pages/admin/products/products')
            .then(m => m.Products)
      },
      {
        path: 'thresholds',
        loadComponent: () =>
          import('./pages/admin/thresholds/thresholds')
            .then(m => m.Thresholds)
      },
      {
        path: 'stock',
        loadComponent: () =>
          import('./pages/admin/stock/stock')
            .then(m => m.StockComponent)
      }

    ]
  },
  {
   path: 'agent',

   loadComponent: () =>
    import('./layouts/agent-layout/agent-layout')
      .then(m => m.AgentLayout),

   children: [

     {
       path: '',
       redirectTo: 'dashboard',
       pathMatch: 'full'
     },

     {
       path: 'dashboard',

       loadComponent: () =>
        import('./pages/agent/dashboard/dashboard')
          .then(m => m.Dashboard)
     },

     {
       path: 'operations',

       loadComponent: () =>
        import('./pages/agent/operations/operations')
          .then(m => m.Operations)
     },

     {
       path: 'weighing',

       loadComponent: () =>
        import('./pages/agent/weighing/weighing')
          .then(m => m.Weighing)
     },
     {
       path: 'reconciliation',

       loadComponent: () =>
        import('./pages/agent/reconciliation/reconciliation')
          .then(m => m.Reconciliation)
     }

    ]
  },
  {
    path: 'client',

    loadComponent: () =>
      import('./layouts/client-layout/client-layout')
        .then(m => m.ClientLayout),

    children: [

     {
      path: '',
      redirectTo: 'commands',
      pathMatch: 'full'
     },
     {
        path: 'dashboard',
        loadComponent: () =>
          import('./pages/client/dashboard/dashboard')
            .then(m => m.ClientDashboard)
     },

     {
        path: 'commands',
 
       loadComponent: () =>
         import('./pages/client/commands/commands')
           .then(m => m.Commands)
     },
     {
      path: 'commands/:commandId',
      
      loadComponent: () =>
        import('./pages/client/command-details/command-details')
          .then(m => m.CommandDetails)
     }

    ]
  },
  {
    path: 'dispatch',

    loadComponent: () =>
      import('./layouts/dispatch-layout/dispatch-layout')
       .then(m => m.DispatchLayout),

    children: [

     {
       path: '',
       redirectTo: 'assignments',
       pathMatch: 'full'
     },

     {
       path: 'assignments',
 
       loadComponent: () =>
         import('./pages/dispatch/assignments/assignments')
           .then(m => m.Assignments)
      }

    ]
  },
  {
   path: 'back-office',

   loadComponent: () =>
    import('./layouts/back-office-layout/back-office-layout')
      .then(m => m.BackOfficeLayout),

   children: [

     {
       path: '',
       redirectTo: 'alerts',
       pathMatch: 'full'
     },

     {
       path: 'alerts',

       loadComponent: () =>
        import('./pages/back-office/alerts/alerts')
          .then(m => m.Alerts)
      },
      {
       path: 'transport-incidents',
       loadComponent: () =>
        import('./pages/back-office/transport-incidents/transport-incidents')
          .then(m => m.TransportIncidents)
      }

    ]
  }

];