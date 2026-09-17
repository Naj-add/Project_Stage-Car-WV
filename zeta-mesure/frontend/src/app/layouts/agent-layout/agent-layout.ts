import { Component } from '@angular/core';

import {
  RouterLink,
  RouterLinkActive,
  RouterOutlet
} from '@angular/router';

import { Auth } from '../../services/auth';


@Component({
  selector: 'app-agent-layout',
  standalone: true,

  imports: [
    RouterLink,
    RouterLinkActive,
    RouterOutlet
  ],

  templateUrl: './agent-layout.html',
  styleUrl: './agent-layout.scss'
})
export class AgentLayout {

  constructor(
    private auth: Auth
  ) {}


  logout(): void {

    this.auth.logout();

    window.location.href =
      '/login';
  }
}