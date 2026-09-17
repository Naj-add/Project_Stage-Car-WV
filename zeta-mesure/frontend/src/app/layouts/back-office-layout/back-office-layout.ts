import { Component } from '@angular/core';

import {
  RouterLink,
  RouterLinkActive,
  RouterOutlet
} from '@angular/router';

import { Auth } from '../../services/auth';


@Component({
  selector: 'app-back-office-layout',

  standalone: true,

  imports: [
    RouterLink,
    RouterLinkActive,
    RouterOutlet
  ],

  templateUrl:
    './back-office-layout.html',

  styleUrl:
    './back-office-layout.scss'
})
export class BackOfficeLayout {

  constructor(
    private auth: Auth
  ) {}


  logout(): void {

    this.auth.logout();

    window.location.href =
      '/login';

  }

}