import {
  Component,
  OnDestroy,
  OnInit,
  ChangeDetectorRef
} from '@angular/core';

import {
  CommonModule
} from '@angular/common';

import {
  ActivatedRoute,
  Router
} from '@angular/router';

import {
  OperationService
} from '../../../services/operations';

import {
  AIService,
  MerchandiseAIResult,
  PlateVerificationResult
} from '../../../services/ai';
import { StockService } from '../../../services/stock';
import {
  interval,
  Subscription,
  switchMap,
  startWith
} from 'rxjs';


@Component({
  selector: 'app-agent-weighing',

  standalone: true,

  imports: [
    CommonModule
  ],

  templateUrl: './weighing.html',

  styleUrl: './weighing.scss'
})
export class Weighing
  implements OnInit, OnDestroy {


  // =====================================================
  // OPERATION
  // =====================================================

  operationId:
    number | null = null;

  sectionCode:
    string | null = null;

  expectedWeight = 0;

  currentWeight = 0;

  state = 'IDLE';

  stableReadings = 0;

  isStable = false;

  loading = true;

  validating = false;

  cancelling = false;

  errorMessage = '';

  successMessage = '';

  reconciliation: any = null;

  alert: any = null;


  private pollingSubscription:
    Subscription | null = null;


  // =====================================================
  // MERCHANDISE AI
  // =====================================================

  merchandiseImage:
    File | null = null;

  merchandisePreview:
    string | null = null;

  merchandiseResult:
    MerchandiseAIResult | null = null;

  merchandiseLoading = false;

  merchandiseError = '';


  // =====================================================
  // VEHICLE / PLATE AI
  // =====================================================

  entranceImage:
    File | null = null;

  exitImage:
    File | null = null;

  entrancePreview:
    string | null = null;

  exitPreview:
    string | null = null;

  plateResult:
    PlateVerificationResult | null = null;

  plateLoading = false;

  plateError = '';


  // =====================================================
  // CONSTRUCTOR
  // =====================================================

  constructor(
    private route: ActivatedRoute,

    private router: Router,

    private operationService:
      OperationService,

    private aiService:
      AIService,
    
    private stockService: StockService,
    private cdr : ChangeDetectorRef
  ) {}


  // =====================================================
  // INIT
  // =====================================================

  ngOnInit(): void {

    this.route.queryParams
      .subscribe(params => {

        const operationId =
          Number(params['operationId']);

        const sectionCode =
          params['sectionCode'];


        if (
          !operationId ||
          !sectionCode
        ) {

          this.errorMessage =
            'Operation or section information is missing.';

          this.loading = false;

          return;
        }


        this.operationId =
          operationId;

        this.sectionCode =
          sectionCode;


        this.loadOperationInformation();

        this.startPolling();

      });
  }


  ngOnDestroy(): void {

    this.stopPolling();

    this.revokePreview(
      this.merchandisePreview
    );

    this.revokePreview(
      this.entrancePreview
    );

    this.revokePreview(
      this.exitPreview
    );
  }


  // =====================================================
  // OPERATION INFORMATION
  // =====================================================

  loadOperationInformation(): void {

    if (
      this.operationId === null
    ) {
      return;
    }


    this.operationService
      .getAssignedOperations()
      .subscribe({

        next: operations => {

          const operation =
            operations.find(
              item =>
                item.operation_id ===
                this.operationId
            );


          if (!operation) {
            return;
          }


          const section =
            operation.sections.find(
              item =>
                item.section_code ===
                this.sectionCode
            );


          if (section) {

            this.expectedWeight =
              Number(
                section.expected_weight
              );
          }
        },

        error: error => {

          console.error(
            'Unable to load operation information:',
            error
          );
        }
      });
  }


  // =====================================================
  // WEIGHING POLLING
  // =====================================================

  startPolling(): void {

    if (
      this.operationId === null ||
      this.sectionCode === null
    ) {
      return;
    }


    // Avoid creating multiple polling subscriptions
    this.stopPolling();

    this.loading = true;


    this.pollingSubscription =
      interval(1000)
        .pipe(
          startWith(0),

          switchMap(() =>
            this.operationService
              .getWeighingStatus(
                this.operationId!,
                this.sectionCode!
              )
          )
        )
        .subscribe({

          next: status => {

            console.log(
              '⚖️ Weighing status:',
              status
            );


            // =================================================
            // IMPORTANT:
            // /weighing-status?section_code=S01
            // returns the weighing directly.
            //
            // Example:
            // {
            //   operation_id: 27,
            //   section_code: "S01",
            //   current_weight: 11971.377,
            //   state: "READY",
            //   stable_readings: 3,
            //   is_stable: true
            // }
            // =================================================


            let section: any = null;


            // Case 1:
            // Response contains sections[]
            if (
              Array.isArray(status?.sections)
            ) {

              section =
                status.sections.find(
                  (item: any) =>
                    item.section_code ===
                    this.sectionCode
                );

            }


            // Case 2:
            // Response IS the weighing object
            if (
              !section &&
              status?.section_code ===
              this.sectionCode
            ) {

              section =
                status;

            }


            if (section) {

              // -----------------------------------------------
              // WEIGHT
              // -----------------------------------------------

              if (
                section.current_weight !==
                undefined &&
                section.current_weight !== null
              ) {

                this.currentWeight =
                  Number(
                    section.current_weight
                  );

              }


              // -----------------------------------------------
              // STATE
              // -----------------------------------------------

              if (
                section.state
              ) {

                this.state =
                  String(
                    section.state
                  );

              }


              // -----------------------------------------------
              // STABILITY
              // -----------------------------------------------

              this.stableReadings =
                Number(
                  section.stable_readings ??
                  0
                );


              this.isStable =
                Boolean(
                  section.is_stable
                );


              console.log(
                '⚖️ UI updated:',
                {
                  state: this.state,
                  currentWeight: this.currentWeight,
                  stableReadings: this.stableReadings,
                  isStable: this.isStable
                }
              );

            }


            this.loading = false;
            this.cdr.detectChanges();
          },

          error: error => {

            console.error(
              '❌ Weighing status error:',
              error
            );

            this.loading = false;

          }
        });
  }


  stopPolling(): void {

    this.pollingSubscription
      ?.unsubscribe();

    this.pollingSubscription =
      null;
  }


  // =====================================================
  // MERCHANDISE IMAGE
  // =====================================================

  onMerchandiseImageSelected(
    event: Event
  ): void {

    const input =
      event.target as HTMLInputElement;

    if (
      !input.files ||
      input.files.length === 0
    ) {
      return;
    }


    const file =
      input.files[0];


    this.revokePreview(
      this.merchandisePreview
    );


    this.merchandiseImage =
      file;

    this.merchandisePreview =
      URL.createObjectURL(file);


    this.merchandiseResult =
      null;

    this.merchandiseError = '';
  }


  analyzeMerchandise(): void {

    if (
      this.operationId === null ||
      this.sectionCode === null ||
      this.merchandiseImage === null
    ) {

      this.merchandiseError =
        'Please select a merchandise image first.';

      return;
    }


    this.merchandiseLoading =
      true;

    this.merchandiseError =
      '';

    this.merchandiseResult =
      null;


    this.aiService
      .analyzeMerchandise(
        this.operationId,
        this.merchandiseImage,
        this.sectionCode
      )
      .subscribe({

        next: result => {

          console.log(
            '🤖 Merchandise AI result:',
            result
          );

          this.merchandiseResult =
            result;

          this.merchandiseLoading =
            false;
        },

        error: error => {

          console.error(
            '❌ Merchandise AI error:',
            error
          );

          this.merchandiseLoading =
            false;

          this.merchandiseError =
            error.error?.message ||
            'Unable to analyze merchandise.';
        }
      });
  }


  // =====================================================
  // VEHICLE IMAGE SELECTION
  // =====================================================

  onEntranceImageSelected(
    event: Event
  ): void {

    const input =
      event.target as HTMLInputElement;

    if (
      !input.files ||
      input.files.length === 0
    ) {
      return;
    }


    const file =
      input.files[0];


    this.revokePreview(
      this.entrancePreview
    );


    this.entranceImage =
      file;

    this.entrancePreview =
      URL.createObjectURL(file);


    this.plateResult =
      null;

    this.plateError = '';
  }


  onExitImageSelected(
    event: Event
  ): void {

    const input =
      event.target as HTMLInputElement;

    if (
      !input.files ||
      input.files.length === 0
    ) {
      return;
    }


    const file =
      input.files[0];


    this.revokePreview(
      this.exitPreview
    );


    this.exitImage =
      file;

    this.exitPreview =
      URL.createObjectURL(file);


    this.plateResult =
      null;

    this.plateError = '';
  }


  verifyVehicle(): void {

    if (
      this.operationId === null
    ) {

      this.plateError =
        'Operation information is missing.';

      return;
    }


    if (
      this.entranceImage === null ||
      this.exitImage === null
    ) {

      this.plateError =
        'Please select both entrance and exit images.';

      return;
    }


    this.plateLoading =
      true;

    this.plateError =
      '';

    this.plateResult =
      null;


    this.aiService
      .verifyVehicle(
        this.operationId,
        this.entranceImage,
        this.exitImage
      )
      .subscribe({

        next: result => {

          console.log(
            '🚗 Plate/OCR result:',
            result
          );

          this.plateResult =
            result;

          this.plateLoading =
            false;
        },

        error: error => {

          console.error(
            '❌ Plate AI error:',
            error
          );

          this.plateLoading =
            false;

          this.plateError =
            error.error?.message ||
            'Unable to verify vehicle.';
        }
      });
  }


  // =====================================================
  // VALIDATION
  // =====================================================

  validate(): void {

    if (
      this.operationId === null ||
      this.sectionCode === null
    ) {
      return;
    }


    if (
      this.state !== 'READY'
    ) {

      alert(
        'The weighing is not ready yet.'
      );

      return;
    }


    this.validating = true;

    this.errorMessage = '';

    this.successMessage = '';


    this.operationService
      .validateWeighing(
        this.operationId,
        this.sectionCode
      )
      .subscribe({

        next: result => {

          console.log(
            '✅ Weighing validation result:',
            result
          );

          this.validating = false;

          this.stopPolling();


          this.currentWeight =
            Number(
              result.weighing.weight
            );

          this.reconciliation =
            result.reconciliation;

          this.alert =
            result.alert;


          /*
           * The backend has already validated and
           * completed the weighing.
           *
           * Keep the UI state as COMPLETED.
           */
          this.state =
            'COMPLETED';
          
          if (this.reconciliation?.status === 'OK'){
            this.stockService.applyOperationStock(this.operationId!).subscribe({
              next: stockResult => {
                console.log( '📦 Stock updated automatically:',stockResult);
                this.successMessage = 'Weighing validated and stock updated successfully.';
              },
              error: stockError => {
                console.error('❌ Stock update error:', stockError);
                this.successMessage = 'Weighing validated successfully and stock update failed.';
              }              
            });
          }else {
            this.successMessage ='Weighing validated successfully. No stock update because reconciliation is not OK.';
          }  

        },

        error: error => {

          console.error(
            '❌ Validation error:',
            error
          );

          this.validating = false;

          this.errorMessage =
            error.error?.message ||
            'Unable to validate weighing.';
        }
      });
  }


  // =====================================================
  // CANCEL
  // =====================================================

  cancel(): void {

    if (
      this.operationId === null ||
      this.sectionCode === null
    ) {
      return;
    }


    const confirmed =
      window.confirm(
        'Are you sure you want to cancel this weighing?'
      );


    if (!confirmed) {
      return;
    }


    this.cancelling = true;

    this.errorMessage = '';

    this.successMessage = '';


    this.operationService
      .cancelWeighing(
        this.operationId,
        this.sectionCode
      )
      .subscribe({

        next: result => {

          console.log(
            '❌ Weighing cancelled:',
            result
          );

          this.cancelling = false;

          this.stopPolling();

          this.state =
            'CANCELLED';

          this.successMessage =
            'Weighing cancelled successfully.';

        },

        error: error => {

          console.error(
            '❌ Cancellation error:',
            error
          );

          this.cancelling = false;

          this.errorMessage =
            error.error?.message ||
            'Unable to cancel weighing.';
        }
      });
  }


  // =====================================================
  // NAVIGATION
  // =====================================================

  goBack(): void {

    this.stopPolling();

    this.router.navigate([
      '/agent/operations'
    ]);
  }


  // =====================================================
  // HELPERS
  // =====================================================

  getDifferenceClass(): string {

    if (!this.reconciliation) {
      return '';
    }

    return this.reconciliation.status ===
      'DISCREPANCY'
      ? 'danger'
      : 'success';
  }


  getWeightDifference(): number {

    return (
      this.currentWeight -
      this.expectedWeight
    );
  }


  getDifferencePercentage(): number {

    if (!this.expectedWeight) {
      return 0;
    }

    return (
      Math.abs(
        this.getWeightDifference()
      ) /
      this.expectedWeight
    ) * 100;
  }


  revokePreview(
    preview: string | null
  ): void {

    if (preview) {
      URL.revokeObjectURL(preview);
    }
  }
}