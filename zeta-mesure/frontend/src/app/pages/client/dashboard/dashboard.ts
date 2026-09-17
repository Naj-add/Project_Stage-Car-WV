import { Component, OnInit, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterLink } from '@angular/router';

import {
  CommandService,
  Command
} from '../../../services/commands';

@Component({
  selector: 'app-client-dashboard',
  standalone: true,

  imports: [
    CommonModule,
    RouterLink
  ],

  templateUrl: './dashboard.html',
  styleUrl: './dashboard.scss'
})
export class ClientDashboard implements OnInit {

  commands: Command[] = [];

  loading = true;

  clientId = 1;

  constructor(
    private commandService: CommandService,
    private cdr: ChangeDetectorRef
  ) {}

  ngOnInit(): void {
    this.loadDashboard();
  }

  loadDashboard(): void {

    this.loading = true;

    this.commandService
      .getCommands()
      .subscribe({

        next: (data) => {

          this.commands = data;

          this.loading = false;

          // Force Angular to update the dashboard
          this.cdr.detectChanges();

        },

        error: (error) => {

          console.error(
            'Error loading dashboard',
            error
          );

          this.loading = false;

          // Force Angular to update even when request fails
          this.cdr.detectChanges();

        }

      });
  }


  get totalCommands(): number {
    return this.commands.length;
  }


  get pendingCommands(): number {
    return this.commands.filter(
      command =>
        command.status === 'PENDING'
    ).length;
  }


  get inProgressCommands(): number {
    return this.commands.filter(
      command =>
        command.status === 'IN_PROGRESS'
    ).length;
  }


  get completedCommands(): number {
    return this.commands.filter(
      command =>
        command.status === 'COMPLETED'
    ).length;
  }


  get cancelledCommands(): number {
    return this.commands.filter(
      command =>
        command.status === 'CANCELLED'
    ).length;
  }


  get recentCommands(): Command[] {

    return [...this.commands]
      .sort(
        (a, b) =>
          new Date(b.created_at || 0).getTime()
          -
          new Date(a.created_at || 0).getTime()
      )
      .slice(0, 5);

  }


  getStatusClass(status: string): string {

    return status
      .toLowerCase()
      .replaceAll('_', '-');

  }


  getOperationLabel(type: string): string {

    switch (type) {

      case 'ACHAT':
        return 'Purchase';

      case 'ALIMENTATION_STOCK':
        return 'Stock supply';

      case 'CHANGEMENT_TRANSPORT':
        return 'Transport change';

      default:
        return type;

    }

  }

}

