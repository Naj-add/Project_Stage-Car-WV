import {
  Component,
  OnInit,
  ChangeDetectorRef
} from '@angular/core';

import { CommonModule } from '@angular/common';

import {
  ReconciliationService,
  ReconciliationResult
} from '../../../services/reconciliation';


@Component({
  selector: 'app-reconciliation',

  standalone: true,

  imports: [
    CommonModule
  ],

  templateUrl:
    './reconciliation.html',

  styleUrl:
    './reconciliation.scss'
})
export class Reconciliation
  implements OnInit {


  reconciliations:
    ReconciliationResult[] = [];


  loading = false;

  errorMessage = '';


  constructor(
    private reconciliationService:
      ReconciliationService,

    private changeDetector:
      ChangeDetectorRef
  ) {}


  ngOnInit(): void {

    console.log(
      '🔥 Reconciliation page initialized'
    );

    this.loadReconciliations();
  }


  // ==========================================================
  // LOAD
  // ==========================================================

  loadReconciliations(): void {

    console.log(
      '🔥 Loading reconciliations...'
    );

    this.loading = true;

    this.errorMessage = '';


    this.reconciliationService
      .getReconciliations()
      .subscribe({

        next: (response) => {

          console.log(
            '✅ Reconciliation response:',
            response
          );


          this.reconciliations =
            Array.isArray(response)
              ? response
              : [];


          this.loading = false;


          this.changeDetector.detectChanges();
        },


        error: (error) => {

          console.error(
            '❌ Failed to load reconciliations:',
            error
          );


          this.reconciliations = [];

          this.loading = false;


          this.errorMessage =
            error?.error?.message ||
            error?.error?.msg ||
            'Unable to load reconciliations.';


          this.changeDetector.detectChanges();
        }

      });
  }


  // ==========================================================
  // REFRESH
  // ==========================================================

  refresh(): void {

    console.log(
      '🔄 Refresh clicked'
    );

    this.loadReconciliations();
  }


  // ==========================================================
  // STATUS
  // ==========================================================

  isOk(
    reconciliation: ReconciliationResult
  ): boolean {

    return reconciliation.status === 'OK';
  }


  isDiscrepancy(
    reconciliation: ReconciliationResult
  ): boolean {

    return reconciliation.status === 'DISCREPANCY';
  }
}