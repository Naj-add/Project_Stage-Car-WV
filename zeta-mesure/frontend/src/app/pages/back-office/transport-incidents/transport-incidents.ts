import {
  Component,
  OnInit,
  ChangeDetectorRef
} from '@angular/core';

import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';

import {
  TransportIncidentService,
  TransportIncident,
  TransportPerimeter
} from '../../../services/transport-incidents';

import {
  VehicleService,
  Vehicle
} from '../../../services/vehicle';

@Component({
  selector: 'app-transport-incidents',
  standalone: true,
  imports: [
    CommonModule,
    FormsModule
  ],
  templateUrl: './transport-incidents.html',
  styleUrl: './transport-incidents.scss'
})
export class TransportIncidents implements OnInit {

  incidents: TransportIncident[] = [];

  vehicles: Vehicle[] = [];

  loading = false;

  loadingVehicles = false;

  errorMessage = '';

  successMessage = '';

  processingIncidentId: number | null = null;

  selectedIncident: TransportIncident | null = null;

  replacementVehicleId: number | null = null;

  selectedPerimeter: TransportPerimeter = 'COMPLET';

  availableVehicles: Vehicle[] = [];

  constructor(
    private incidentService: TransportIncidentService,
    private vehicleService: VehicleService,
    private cdr: ChangeDetectorRef
  ) {}

  ngOnInit(): void {
    this.loadIncidents();
    this.loadVehicles();
  }

  loadIncidents(): void {

    this.loading = true;
    this.errorMessage = '';

    this.incidentService
      .getIncidents()
      .subscribe({

        next: (data) => {

          this.incidents = Array.isArray(data)
            ? data
            : [];

          this.incidents.forEach(incident => {
            console.log(
              `Incident #${incident.incident_id}`,
              '| raw status:', JSON.stringify(incident.status),
              '| normalized:', JSON.stringify(this.normalizeStatus(incident.status))
            );
          });

          this.loading = false;

          this.cdr.detectChanges();
        },

        error: (error) => {

          console.error(
            'Failed to load transport incidents:',
            error
          );

          this.loading = false;

          this.errorMessage =
            error?.error?.message ||
            'Unable to load transport incidents.';

          this.cdr.detectChanges();
        }

      });
  }

  loadVehicles(): void {

    this.loadingVehicles = true;

    this.vehicleService
      .getVehicles()
      .subscribe({

        next: (data) => {

          this.vehicles = Array.isArray(data)
            ? data
            : [];

          this.loadingVehicles = false;

          this.cdr.detectChanges();
        },

        error: (error) => {

          console.error(
            'Failed to load vehicles:',
            error
          );

          this.loadingVehicles = false;

          this.errorMessage =
            error?.error?.message ||
            'Unable to load vehicles. Replacement cannot be declared.';

          this.cdr.detectChanges();
        }

      });
  }

  refresh(): void {

    this.successMessage = '';
    this.errorMessage = '';

    this.loadIncidents();
    this.loadVehicles();
  }

  giveVisa(
    incident: TransportIncident
  ): void {

    if (this.normalizeStatus(incident.status) !== 'OPEN') {
      return;
    }

    this.processingIncidentId =
      incident.incident_id;

    this.errorMessage = '';
    this.successMessage = '';

    this.incidentService
      .giveVisa(incident.incident_id)
      .subscribe({

        next: (response) => {

          this.successMessage =
            response?.message ||
            'Breakdown approved successfully.';

          this.processingIncidentId = null;

          this.loadIncidents();

          this.cdr.detectChanges();
        },

        error: (error) => {

          console.error(
            'Failed to give BO visa:',
            error
          );

          this.errorMessage =
            error?.error?.message ||
            'Unable to approve breakdown.';

          this.processingIncidentId = null;

          this.cdr.detectChanges();
        }

      });
  }

  openReplacement(
    incident: TransportIncident
  ): void {

    if (
      this.normalizeStatus(incident.status) !==
      'VISA_BO'
    ) {
      console.warn(
        'openReplacement blocked. Status is:',
        this.normalizeStatus(incident.status)
      );
      return;
    }

    this.selectedIncident = incident;

    this.replacementVehicleId = null;

    this.selectedPerimeter = 'COMPLET';

    this.availableVehicles =
      this.getAvailableVehicles(incident);

    this.errorMessage = '';
    this.successMessage = '';

    console.log(
      'Modal opened for incident',
      incident.incident_id,
      '| available vehicles:',
      this.availableVehicles.length,
      '| total vehicles:',
      this.vehicles.length
    );
  }

  closeReplacement(): void {

    this.selectedIncident = null;

    this.replacementVehicleId = null;

    this.selectedPerimeter = 'COMPLET';

    this.availableVehicles = [];
  }

  declareReplacement(): void {

    if (!this.selectedIncident) {
      return;
    }

    if (!this.replacementVehicleId) {

      this.errorMessage =
        'Please select a replacement vehicle.';

      return;
    }

    this.processingIncidentId =
      this.selectedIncident.incident_id;

    this.errorMessage = '';
    this.successMessage = '';

    this.incidentService
      .declareReplacement(
        this.selectedIncident.incident_id,
        {
          replacement_vehicle_id:
            Number(this.replacementVehicleId),

          perimeter:
            this.selectedPerimeter
        }
      )
      .subscribe({

        next: (response) => {

          this.successMessage =
            response?.message ||
            'Replacement declared successfully.';

          this.processingIncidentId = null;

          this.closeReplacement();

          this.loadIncidents();

          this.cdr.detectChanges();
        },

        error: (error) => {

          console.error(
            'Failed to declare replacement:',
            error
          );

          this.errorMessage =
            error?.error?.message ||
            'Unable to declare replacement.';

          this.processingIncidentId = null;

          this.cdr.detectChanges();
        }

      });
  }

  validateIncident(
    incident: TransportIncident
  ): void {

    if (
      this.normalizeStatus(incident.status) !==
      'REPLACEMENT_DECLARED'
    ) {
      return;
    }

    this.processingIncidentId =
      incident.incident_id;

    this.errorMessage = '';
    this.successMessage = '';

    this.incidentService
      .validateIncident(
        incident.incident_id
      )
      .subscribe({

        next: (response) => {

          this.successMessage =
            response?.message ||
            'Transport change validated successfully.';

          this.processingIncidentId = null;

          this.loadIncidents();

          this.cdr.detectChanges();
        },

        error: (error) => {

          console.error(
            'Failed to validate transport change:',
            error
          );

          this.errorMessage =
            error?.error?.message ||
            'Unable to validate transport change.';

          this.processingIncidentId = null;

          this.cdr.detectChanges();
        }

      });
  }

  /*
   * Normalize the status coming from the backend.
   *
   * This protects the buttons if the API returns:
   * "open"
   * " OPEN "
   * "Open"
   */
  normalizeStatus(
    status: string | null | undefined
  ): string {

    return String(status || '')
      .trim()
      .toUpperCase()
      .replaceAll('-', '_')
      .replaceAll(' ', '_');
  }

  getStatusLabel(
    status: string
  ): string {

    switch (this.normalizeStatus(status)) {

      case 'OPEN':
        return 'Breakdown reported';

      case 'VISA_BO':
        return 'BO approved';

      case 'REPLACEMENT_DECLARED':
        return 'Replacement declared';

      case 'VALIDATED':
        return 'Validated';

      case 'CANCELLED':
        return 'Cancelled';

      default:
        return status;
    }
  }

  getStatusClass(
    status: string
  ): string {

    return this.normalizeStatus(status)
      .toLowerCase()
      .replaceAll('_', '-');
  }

  getAvailableVehicles(
    incident: TransportIncident
  ): Vehicle[] {

    return this.vehicles.filter(
      vehicle =>
        vehicle.vehicle_id !==
        incident.original_vehicle_id
    );
  }

  isProcessing(
    incident: TransportIncident
  ): boolean {

    return (
      this.processingIncidentId ===
      incident.incident_id
    );
  }

  trackByIncidentId(
    index: number,
    incident: TransportIncident
  ): number {
    return incident.incident_id;
  }

  trackByVehicleId(
    index: number,
    vehicle: Vehicle
  ): number {
    return vehicle.vehicle_id;
  }

}