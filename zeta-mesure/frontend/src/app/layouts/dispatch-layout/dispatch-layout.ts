import { Component } from '@angular/core';

import {
  RouterLink,
  RouterLinkActive,
  RouterOutlet
} from '@angular/router';

import { Auth } from '../../services/auth';


@Component({
  selector: 'app-dispatch-layout',

  standalone: true,

  imports: [
    RouterLink,
    RouterLinkActive,
    RouterOutlet
  ],

  templateUrl: './dispatch-layout.html',

  styleUrl: './dispatch-layout.scss'
})
export class DispatchLayout {

  constructor(
    private auth: Auth
  ) {}

  logout(): void {
    this.auth.logout();
    window.location.href =
      '/login';
  }
}