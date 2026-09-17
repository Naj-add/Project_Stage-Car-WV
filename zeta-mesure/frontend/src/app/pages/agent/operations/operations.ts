import {
  Component,
  ChangeDetectorRef,
  OnDestroy,
  OnInit
} from '@angular/core';

import { CommonModule } from '@angular/common';

import { Router } from '@angular/router';

import {
  OperationService,
  AssignedOperation
} from '../../../services/operations';

import { Subscription } from 'rxjs';


@Component({
  selector: 'app-agent-operations',

  standalone: true,

  imports: [
    CommonModule
  ],

  templateUrl: './operations.html',

  styleUrl: './operations.scss'
})
export class Operations
  implements OnInit, OnDestroy {


  // =====================================================
  // DATA
  // =====================================================

  operations: AssignedOperation[] = [];


  loading = false;

  errorMessage = '';


  startingOperationId:
    number | null = null;


  private subscription:
    Subscription | null = null;


  constructor(
    private operationService:
      OperationService,

    private router:
      Router,

    private changeDetector:
      ChangeDetectorRef
  ) {}


  // =====================================================
  // INIT
  // =====================================================

  ngOnInit(): void {

    console.log(
      '🔥 Operations component initialized'
    );

    this.loadOperations();
  }


  // =====================================================
  // DESTROY
  // =====================================================

  ngOnDestroy(): void {

    this.subscription?.unsubscribe();

    this.subscription = null;

    console.log(
      '🔥 Operations component destroyed'
    );
  }


  // =====================================================
  // LOAD ASSIGNED OPERATIONS
  // =====================================================

  loadOperations(): void {

    console.log(
      '🔥 Loading assigned operations...'
    );


    // Cancel previous request
    this.subscription?.unsubscribe();


    this.loading = true;

    this.errorMessage = '';


    console.log(
      '🔥 Before HTTP request - loading:',
      this.loading
    );


    this.subscription =
      this.operationService
        .getAssignedOperations()
        .subscribe({

          // =============================================
          // SUCCESS
          // =============================================

          next: (
            response
          ) => {

            console.log(
              '🔥🔥 ANGULAR RECEIVED RESPONSE:',
              response
            );


            try {

              // -----------------------------------------
              // Make sure response is an array
              // -----------------------------------------

              if (
                Array.isArray(response)
              ) {

                this.operations =
                  response;

              } else {

                console.error(
                  '❌ Expected an array but received:',
                  response
                );

                this.operations = [];

                this.errorMessage =
                  'Invalid operations response from server.';

              }


              console.log(
                '🔥 Operations assigned:',
                this.operations
              );


              console.log(
                '🔥 Number of operations:',
                this.operations.length
              );


              // -----------------------------------------
              // Stop loading
              // -----------------------------------------

              this.loading = false;


              console.log(
                '🔥 Loading changed to:',
                this.loading
              );


              // -----------------------------------------
              // Force Angular to update the view
              // -----------------------------------------

              this.changeDetector.detectChanges();


              console.log(
                '🔥 Change detection triggered'
              );


            } catch (error) {

              console.error(
                '❌ Error processing operations:',
                error
              );


              this.operations = [];

              this.loading = false;

              this.errorMessage =
                'Unable to display assigned operations.';


              this.changeDetector.detectChanges();
            }

          },


          // =============================================
          // ERROR
          // =============================================

          error: (
            error
          ) => {

            console.error(
              '❌ Unable to load assigned operations:',
              error
            );


            console.error(
              '❌ Status:',
              error?.status
            );


            console.error(
              '❌ Error body:',
              error?.error
            );


            this.operations = [];


            this.errorMessage =
              error?.error?.message ||
              error?.error?.msg ||
              'Unable to load assigned operations.';


            this.loading = false;


            this.changeDetector.detectChanges();


            console.log(
              '🔥 Loading after error:',
              this.loading
            );
          },


          // =============================================
          // COMPLETE
          // =============================================

          complete: () => {

            console.log(
              '🔥 Assigned operations request completed'
            );

          }

        });
  }


  // =====================================================
  // START / CONTINUE OPERATION
  // =====================================================

  startOperation(operation: AssignedOperation): void {

    const sectionCode = operation.sections?.[0]?.section_code;

    if (!sectionCode) {
      alert('No section found for this operation.');
      return;
    }

  // Allow both PENDING and IN_PROGRESS operations
    if (
      operation.status !== 'PENDING' &&
      operation.status !== 'IN_PROGRESS'
    ) {
      return;
    }

    this.startingOperationId = operation.operation_id;

    console.log(
      '🔥 Starting / resuming operation:',
      operation.operation_id,
      'status:',
      operation.status
    );

    this.operationService
      .startOperation(operation.operation_id)
      .subscribe({

      next: response => {

        console.log(
          '🔥 Start/resume response:',
          response
        );

        this.startingOperationId = null;

        this.router.navigate(
          ['/agent/weighing'],
          {
            queryParams: {
              operationId: operation.operation_id,
              sectionCode:
                response.section_code || sectionCode
            }
          }
        );
      },

      error: error => {

        console.error(
          '❌ Unable to start/resume operation:',
          error
        );

        this.startingOperationId = null;

        alert(
          error?.error?.message ||
          'Unable to start operation.'
        );

        this.loadOperations();
      }
    });
  }

  // =====================================================
  // TOTAL EXPECTED WEIGHT
  // =====================================================

  getTotalExpectedWeight(
    operation: AssignedOperation
  ): number {

    if (
      !operation.sections ||
      operation.sections.length === 0
    ) {

      return 0;
    }


    return operation.sections.reduce(
      (
        total,
        section
      ) => {

        return (
          total +
          Number(
            section.expected_weight
          )
        );

      },
      0
    );
  }


  // =====================================================
  // STARTING STATE
  // =====================================================

  isStarting(
    operationId: number
  ): boolean {

    return (
      this.startingOperationId ===
      operationId
    );
  }

}