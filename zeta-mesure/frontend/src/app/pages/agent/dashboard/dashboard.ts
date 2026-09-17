import {
    Component,
    OnInit,
    ChangeDetectorRef
} from '@angular/core';

import { CommonModule } from '@angular/common';

import { RouterLink } from '@angular/router';

import {
    OperationService,
    AssignedOperation
} from '../../../services/operations';

import {
    WeighingService,
    Weighing
} from '../../../services/weighing';

import {
    ReconciliationService,
    ReconciliationResult
} from '../../../services/reconciliation';

import {
    AlertService,
    Alert
} from '../../../services/alert';


@Component({
    selector: 'app-agent-dashboard',
    standalone: true,
    imports: [
        CommonModule,
        RouterLink
    ],
    templateUrl: './dashboard.html',
    styleUrl: './dashboard.scss'
})
export class Dashboard implements OnInit {

    // =====================================================
    // DATA
    // =====================================================

    operations: AssignedOperation[] = [];
    reconciliations: ReconciliationResult[] = [];
    alerts: Alert[] = [];

    // Weighings are loaded per operation, then flattened
    weighings: Weighing[] = [];

    // =====================================================
    // LOADING
    // =====================================================

    loading = true;

    operationsLoading = true;
    reconciliationsLoading = true;
    alertsLoading = true;
    weighingsLoading = true;

    // =====================================================
    // ERROR
    // =====================================================

    errorMessage = '';

    constructor(
        private operationService: OperationService,
        private weighingService: WeighingService,
        private reconciliationService: ReconciliationService,
        private alertService: AlertService,
        private cdr: ChangeDetectorRef
    ) {}

    // =====================================================
    // INIT
    // =====================================================

    ngOnInit(): void {
        this.loadDashboard();
    }

    // =====================================================
    // LOAD DASHBOARD
    // =====================================================

    loadDashboard(): void {

        this.loading = true;
        this.errorMessage = '';

        this.loadOperations();
        this.loadReconciliations();
        this.loadAlerts();
    }

    // =====================================================
    // OPERATIONS
    // =====================================================

    loadOperations(): void {

        this.operationsLoading = true;

        this.operationService.getAssignedOperations().subscribe({

            next: (data) => {

                this.operations = data || [];
                this.operationsLoading = false;

                // Load weighings for each operation
                this.loadWeighingsForOperations();

                this.updateGlobalLoading();
                this.cdr.detectChanges();
            },

            error: (error) => {

                console.error('Error loading operations:', error);

                this.operations = [];
                this.operationsLoading = false;

                this.updateGlobalLoading();
                this.cdr.detectChanges();
            }
        });
    }

    // =====================================================
    // WEIGHINGS (per operation, flattened)
    // =====================================================

    loadWeighingsForOperations(): void {

        if (this.operations.length === 0) {
            this.weighings = [];
            this.weighingsLoading = false;
            this.updateGlobalLoading();
            return;
        }

        this.weighingsLoading = true;

        let completed = 0;
        const collected: Weighing[] = [];

        this.operations.forEach(op => {

            this.weighingService
                .getOperationWeighings(op.operation_id)
                .subscribe({

                    next: (data) => {

                        collected.push(...(data || []));

                        completed++;
                        this.checkWeighingsDone(
                            completed,
                            collected
                        );
                    },

                    error: (error) => {

                        console.error(
                            `Error loading weighings for op ${op.operation_id}:`,
                            error
                        );

                        completed++;
                        this.checkWeighingsDone(
                            completed,
                            collected
                        );
                    }
                });
        });
    }

    private checkWeighingsDone(
        completed: number,
        collected: Weighing[]
    ): void {

        if (completed === this.operations.length) {

            this.weighings = collected;
            this.weighingsLoading = false;

            this.updateGlobalLoading();
            this.cdr.detectChanges();
        }
    }

    // =====================================================
    // RECONCILIATIONS
    // =====================================================

    loadReconciliations(): void {

        this.reconciliationsLoading = true;

        this.reconciliationService.getReconciliations().subscribe({

            next: (data) => {

                this.reconciliations = Array.isArray(data)
                    ? data
                    : [];

                this.reconciliationsLoading = false;

                this.updateGlobalLoading();
                this.cdr.detectChanges();
            },

            error: (error) => {

                console.error('Error loading reconciliations:', error);

                this.reconciliations = [];
                this.reconciliationsLoading = false;

                this.updateGlobalLoading();
                this.cdr.detectChanges();
            }
        });
    }

    // =====================================================
    // ALERTS
    // =====================================================

    loadAlerts(): void {

        this.alertsLoading = true;

        this.alertService.getAlerts().subscribe({

            next: (data) => {

                this.alerts = Array.isArray(data)
                    ? data
                    : [];

                this.alertsLoading = false;

                this.updateGlobalLoading();
                this.cdr.detectChanges();
            },

            error: (error) => {

                console.error('Error loading alerts:', error);

                this.alerts = [];
                this.alertsLoading = false;

                this.updateGlobalLoading();
                this.cdr.detectChanges();
            }
        });
    }

    // =====================================================
    // GLOBAL LOADING
    // =====================================================

    updateGlobalLoading(): void {

        this.loading =
            this.operationsLoading ||
            this.reconciliationsLoading ||
            this.alertsLoading ||
            this.weighingsLoading;
    }

    // =====================================================
    // OPERATION STATISTICS
    // =====================================================

    get totalOperations(): number {
        return this.operations.length;
    }

    get pendingOperations(): number {
        return this.operations.filter(
            op => (op.status || '').toUpperCase() === 'PENDING'
        ).length;
    }

    get inProgressOperations(): number {
        return this.operations.filter(
            op => (op.status || '').toUpperCase() === 'IN_PROGRESS'
        ).length;
    }

    get completedOperations(): number {
        return this.operations.filter(
            op => (op.status || '').toUpperCase() === 'COMPLETED'
        ).length;
    }

    // =====================================================
    // WEIGHING STATISTICS
    // =====================================================

    get totalWeighings(): number {
        return this.weighings.length;
    }

    get validWeighings(): number {
        return this.weighings.filter(
            w => Number(w.is_valid) === 1
        ).length;
    }

    get invalidWeighings(): number {
        return this.weighings.filter(
            w => Number(w.is_valid) !== 1
        ).length;
    }

    get totalWeighedQuantity(): number {
        return this.weighings.reduce(
            (total, w) => total + Number(w.weight || 0),
            0
        );
    }

    // =====================================================
    // RECONCILIATION STATISTICS
    // =====================================================

    get totalReconciliations(): number {
        return this.reconciliations.length;
    }

    get okReconciliations(): number {
        return this.reconciliations.filter(
            r => (r.status || '').toUpperCase() === 'OK'
        ).length;
    }

    get discrepancyReconciliations(): number {
        return this.reconciliations.filter(
            r => (r.status || '').toUpperCase() === 'DISCREPANCY'
        ).length;
    }

    // =====================================================
    // ALERT STATISTICS
    // =====================================================

    get totalAlerts(): number {
        return this.alerts.length;
    }

    get openAlerts(): number {
        return this.alerts.filter(
            a => (a.status || '').toUpperCase() === 'OPEN'
        ).length;
    }

    get handledAlerts(): number {
        return this.alerts.filter(
            a => (a.status || '').toUpperCase() === 'HANDLED'
        ).length;
    }

    // =====================================================
    // RECENT OPERATIONS
    // =====================================================

    get recentOperations(): AssignedOperation[] {

        return [...this.operations]
            .sort((a, b) => {

                const idA = Number(a.operation_id || 0);
                const idB = Number(b.operation_id || 0);

                return idB - idA;

            })
            .slice(0, 5);
    }

    // =====================================================
    // RECENT RECONCILIATIONS
    // =====================================================

    get recentReconciliations(): ReconciliationResult[] {

        return [...this.reconciliations]
            .sort((a, b) => {

                const idA = Number(a.reconciliation_id || 0);
                const idB = Number(b.reconciliation_id || 0);

                return idB - idA;

            })
            .slice(0, 5);
    }

    // =====================================================
    // OPEN ALERTS LIST
    // =====================================================

    get openAlertsList(): Alert[] {

        return this.alerts
            .filter(
                a => (a.status || '').toUpperCase() === 'OPEN'
            )
            .sort((a, b) => {

                const dateA = new Date(a.created_at || 0).getTime();
                const dateB = new Date(b.created_at || 0).getTime();

                return dateB - dateA;

            })
            .slice(0, 5);
    }

    // =====================================================
    // OPERATION STATUS LABEL / CLASS
    // =====================================================

    getOperationStatusLabel(status: string): string {

        switch ((status || '').toUpperCase()) {

            case 'PENDING':
                return 'Pending';

            case 'IN_PROGRESS':
                return 'In Progress';

            case 'COMPLETED':
                return 'Completed';

            default:
                return status || 'Unknown';
        }
    }

    getOperationStatusClass(status: string): string {

        switch ((status || '').toUpperCase()) {

            case 'PENDING':
                return 'status-pending';

            case 'IN_PROGRESS':
                return 'status-progress';

            case 'COMPLETED':
                return 'status-completed';

            default:
                return 'status-unknown';
        }
    }

    // =====================================================
    // ALERT STATUS LABEL / CLASS
    // =====================================================

    getAlertStatusLabel(status: string): string {

        switch ((status || '').toUpperCase()) {

            case 'OPEN':
                return 'Open';

            case 'HANDLED':
                return 'Handled';

            default:
                return status || 'Unknown';
        }
    }

    getAlertStatusClass(status: string): string {

        switch ((status || '').toUpperCase()) {

            case 'OPEN':
                return 'alert-open';

            case 'HANDLED':
                return 'alert-handled';

            default:
                return '';
        }
    }

    // =====================================================
    // REFRESH
    // =====================================================

    refreshDashboard(): void {
        this.loadDashboard();
    }
}