import {
  Component,
  OnInit,
  ChangeDetectorRef
} from '@angular/core';

import { CommonModule } from '@angular/common';
import { ActivatedRoute, RouterLink } from '@angular/router';
import { CommandService } from '../../../services/commands';

@Component({
  selector: 'app-command-details',
  standalone: true,
  imports: [
    CommonModule,
    RouterLink
  ],
  templateUrl: './command-details.html',
  styleUrl: './command-details.scss'
})
export class CommandDetails implements OnInit {

  commandId: number | null = null;

  tracking: any = null;

  loading = true;

  errorMessage = '';

  constructor(
    private route: ActivatedRoute,
    private commandService: CommandService,
    private cdr: ChangeDetectorRef
  ) {}

  ngOnInit(): void {

    const id = Number(
      this.route.snapshot.paramMap.get('commandId')
    );

    if (!id) {

      this.errorMessage = 'Invalid command ID.';

      this.loading = false;

      return;
    }

    this.commandId = id;

    this.loadTracking();
  }

  loadTracking(): void {

    if (this.commandId === null) {
      return;
    }

    console.log(
      '🔵 Starting tracking request for command:',
      this.commandId
    );

    this.loading = true;

    this.errorMessage = '';

    this.commandService
      .getCommandTracking(this.commandId)
      .subscribe({

        next: (data) => {

          console.log(
            '🟢 TRACKING RESPONSE RECEIVED:',
            data
          );

          this.tracking = data;

          this.loading = false;

          console.log(
            '🟢 loading is now:',
            this.loading
          );

          console.log(
            '🟢 tracking is now:',
            this.tracking
          );

          // Force Angular to update the page
          this.cdr.detectChanges();

          console.log(
            '🟢 Change detection triggered'
          );
        },

        error: (error) => {

          console.error(
            '🔴 TRACKING REQUEST ERROR:',
            error
          );

          this.errorMessage =
            error?.error?.message ||
            'Unable to load command details.';

          this.loading = false;

          this.cdr.detectChanges();
        },

        complete: () => {

          console.log(
            '🟣 TRACKING REQUEST COMPLETED'
          );

        }

      });
  }

  getStatusClass(status: string | null): string {

    if (!status) {
      return '';
    }

    return status
      .toLowerCase()
      .replaceAll('_', '-');
  }

  getDifferenceLabel(): string {

    const difference =
      Number(
        this.tracking?.reconciliation?.difference ?? 0
      );

    if (difference > 0) {
      return `+${difference}`;
    }

    return `${difference}`;
  }

  isDiscrepancy(): boolean {

    return (
      this.tracking?.reconciliation?.status ===
      'DISCREPANCY'
    );

  }

}