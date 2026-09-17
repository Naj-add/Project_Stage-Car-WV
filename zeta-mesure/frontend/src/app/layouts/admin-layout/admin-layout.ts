import { Component } from '@angular/core';

import {
  RouterLink,
  RouterLinkActive,
  RouterOutlet
} from '@angular/router';

import { Auth } from '../../services/auth';


@Component({
  selector: 'app-admin-layout',
  standalone: true,

  imports: [
    RouterLink,
    RouterLinkActive,
    RouterOutlet
  ],

  templateUrl: './admin-layout.html',
  styleUrl: './admin-layout.scss'
})
export class AdminLayout {

  constructor(
    private auth: Auth
  ) {}


  logout(): void {

    this.auth.logout();

    window.location.href =
      '/login';
  }
}