import {
  Component
} from '@angular/core';

import {
  RouterLink,
  RouterLinkActive,
  RouterOutlet
} from '@angular/router';

import {
  Auth
} from '../../services/auth';


@Component({
  selector: 'app-client-layout',

  standalone: true,

  imports: [
    RouterLink,
    RouterLinkActive,
    RouterOutlet
  ],

  templateUrl: './client-layout.html',

  styleUrl: './client-layout.scss'
})
export class ClientLayout {


  constructor(
    private auth: Auth
  ) {}


  logout(): void {

    this.auth.logout();
    window.location.href =
      '/login';
  }
}