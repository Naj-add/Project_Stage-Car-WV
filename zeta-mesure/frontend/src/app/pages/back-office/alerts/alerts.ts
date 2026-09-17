import {
  Component,
  OnInit,
  ChangeDetectorRef
} from '@angular/core';

import { CommonModule } from '@angular/common';

import {
  AlertService,
  Alert,
  Reconciliation,
  Weighing,
  OperationEvent
} from '../../../services/alert';


@Component({
  selector: 'app-alerts',

  standalone: true,

  imports: [
    CommonModule
  ],

  templateUrl:
    './alerts.html',

  styleUrl:
    './alerts.scss'
})
export class Alerts implements OnInit {

  alerts: Alert[] = [];

  loading = false;

  errorMessage = '';

  handlingAlertId: number | null = null;


  // ============================================================
  // VIEW DETAILS
  // ============================================================

  selectedAlert: Alert | null = null;

  reconciliation: Reconciliation | null = null;

  weighings: Weighing[] = [];

  events: OperationEvent[] = [];

  loadingDetails = false;

  detailsError = '';


  constructor(
    private alertService: AlertService,

    private changeDetector:
      ChangeDetectorRef
  ) {}


  ngOnInit(): void {

    this.loadAlerts();

  }


  // ============================================================
  // LOAD ALERTS
  // ============================================================

  loadAlerts(): void {

    this.loading = true;

    this.errorMessage = '';

    this.alertService
      .getAlerts()
      .subscribe({

        next: (response) => {

          this.alerts =
            Array.isArray(response)
              ? response
              : [];

          this.loading = false;

          this.changeDetector
            .detectChanges();

        },

        error: (error) => {

          console.error(
            'Failed to load alerts:',
            error
          );

          this.alerts = [];

          this.loading = false;

          this.errorMessage =
            error?.error?.message ||
            error?.error?.msg ||
            'Unable to load alerts.';

          this.changeDetector
            .detectChanges();

        }

      });

  }


  refresh(): void {

    this.loadAlerts();

  }


  // ============================================================
  // VIEW ALERT DETAILS
  // ============================================================

  viewAlert(alert: Alert): void {

    this.selectedAlert = alert;

    this.reconciliation = null;

    this.weighings = [];

    this.events = [];

    this.detailsError = '';

    this.loadingDetails = true;


    this.alertService
      .getOperationReconciliation(
        alert.operation_id
      )
      .subscribe({

        next: (reconciliation) => {

          this.reconciliation =
            reconciliation;

          this.loadWeighings(
            alert.operation_id
          );

          this.loadEvents(
            alert.operation_id
          );

        },

        error: (error) => {

          console.error(
            'Failed to load reconciliation:',
            error
          );

          this.detailsError =
            error?.error?.message ||
            'Unable to load reconciliation information.';

          this.loadingDetails = false;

          this.changeDetector
            .detectChanges();

        }

      });

  }


  private loadWeighings(
    operationId: number
  ): void {

    this.alertService
      .getOperationWeighings(
        operationId
      )
      .subscribe({

        next: (weighings) => {

          this.weighings =
            weighings || [];

          this.checkDetailsLoaded();

        },

        error: (error) => {

          console.error(
            'Failed to load weighings:',
            error
          );

          this.weighings = [];

          this.checkDetailsLoaded();

        }

      });

  }


  private loadEvents(
    operationId: number
  ): void {

    this.alertService
      .getOperationEvents(
        operationId
      )
      .subscribe({

        next: (events) => {

          this.events =
            events || [];

          this.checkDetailsLoaded();

        },

        error: (error) => {

          console.error(
            'Failed to load events:',
            error
          );

          this.events = [];

          this.checkDetailsLoaded();

        }

      });

  }


  private detailsRequestsCompleted = 0;


  private checkDetailsLoaded(): void {

    this.detailsRequestsCompleted++;

    if (this.detailsRequestsCompleted >= 2) {

      this.loadingDetails = false;

      this.detailsRequestsCompleted = 0;

      this.changeDetector
        .detectChanges();

    }

  }


  closeDetails(): void {

    this.selectedAlert = null;

    this.reconciliation = null;

    this.weighings = [];

    this.events = [];

    this.detailsError = '';

    this.loadingDetails = false;

    this.detailsRequestsCompleted = 0;

  }


  // ============================================================
  // HANDLE ALERT
  // ============================================================

  handleAlert(alert: Alert): void {

    if (alert.status === 'HANDLED') {

      return;

    }


    this.handlingAlertId =
      alert.alert_id;


    this.alertService
      .handleAlert(alert.alert_id)
      .subscribe({

        next: () => {

          alert.status = 'HANDLED';

          this.handlingAlertId = null;

          this.changeDetector
            .detectChanges();

        },

        error: (error) => {

          console.error(
            'Failed to handle alert:',
            error
          );

          this.handlingAlertId = null;

          this.errorMessage =
            error?.error?.message ||
            'Unable to handle alert.';

          this.changeDetector
            .detectChanges();

        }

      });

  }


  isOpen(alert: Alert): boolean {

    return alert.status === 'OPEN';

  }


  getOpenCount(): number {

    return this.alerts.filter(
      alert => alert.status === 'OPEN'
    ).length;

  }

}