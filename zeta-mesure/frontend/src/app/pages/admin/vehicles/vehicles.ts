import {
  Component,
  OnInit,
  ChangeDetectorRef
} from '@angular/core';

import {
  CommonModule
} from '@angular/common';

import {
  FormsModule
} from '@angular/forms';

import {
  VehicleService,
  Vehicle
} from '../../../services/vehicle';


@Component({
  selector: 'app-vehicles',

  standalone: true,

  imports: [
    CommonModule,
    FormsModule
  ],

  templateUrl: './vehicles.html',

  styleUrl: './vehicles.scss'
})


export class Vehicles implements OnInit {

  vehicles: Vehicle[] = [];

  loading = false;

  errorMessage = '';

  successMessage = '';


  showCreateForm = false;

  showEditForm = false;


  selectedVehicle: Vehicle | null = null;


  newVehicle = {

    registration_number: '',

    vehicle_type: '',

    driver_name: ''

  };


  editVehicle = {

    registration_number: '',

    vehicle_type: '',

    driver_name: ''

  };


  constructor(

    private vehicleService: VehicleService,

    private cdr: ChangeDetectorRef

  ) {}


  ngOnInit(): void {

    this.loadVehicles();

  }


  // =====================================================
  // LOAD VEHICLES
  // =====================================================

  loadVehicles(): void {

    this.loading = true;

    this.errorMessage = '';


    this.vehicleService
      .getVehicles()
      .subscribe({

        next: (vehicles) => {

          this.vehicles = vehicles;

          this.loading = false;

          this.cdr.detectChanges();

        },


        error: (error) => {

          console.error(error);

          this.errorMessage =
            error.error?.message ||
            'Unable to load vehicles.';

          this.loading = false;

          this.cdr.detectChanges();

        }

      });

  }


  // =====================================================
  // CREATE
  // =====================================================

  openCreateForm(): void {

    this.showCreateForm = true;

    this.showEditForm = false;

    this.successMessage = '';

    this.errorMessage = '';

  }


  closeCreateForm(): void {

    this.showCreateForm = false;

    this.newVehicle = {

      registration_number: '',

      vehicle_type: '',

      driver_name: ''

    };

  }


  createVehicle(): void {

    this.errorMessage = '';

    this.successMessage = '';


    if (!this.newVehicle.registration_number) {

      this.errorMessage =
        'Registration number is required.';

      return;

    }


    this.vehicleService
      .createVehicle(this.newVehicle)
      .subscribe({

        next: () => {

          this.successMessage =
            'Vehicle created successfully.';

          this.closeCreateForm();

          this.loadVehicles();

        },


        error: (error) => {

          console.error(error);

          this.errorMessage =
            error.error?.message ||
            'Unable to create vehicle.';

        }

      });

  }


  // =====================================================
  // EDIT
  // =====================================================

  openEditForm(vehicle: Vehicle): void {

    this.selectedVehicle = vehicle;

    this.showEditForm = true;

    this.showCreateForm = false;

    this.successMessage = '';

    this.errorMessage = '';


    this.editVehicle = {

      registration_number:
        vehicle.registration_number,

      vehicle_type:
        vehicle.vehicle_type || '',

      driver_name:
        vehicle.driver_name || ''

    };

  }


  closeEditForm(): void {

    this.showEditForm = false;

    this.selectedVehicle = null;

    this.editVehicle = {

      registration_number: '',

      vehicle_type: '',

      driver_name: ''

    };

  }


  updateVehicle(): void {

    if (!this.selectedVehicle) {

      return;

    }


    this.errorMessage = '';

    this.successMessage = '';


    if (!this.editVehicle.registration_number) {

      this.errorMessage =
        'Registration number is required.';

      return;

    }


    this.vehicleService
      .updateVehicle(
        this.selectedVehicle.vehicle_id,
        this.editVehicle
      )
      .subscribe({

        next: () => {

          this.successMessage =
            'Vehicle updated successfully.';

          this.closeEditForm();

          this.loadVehicles();

        },


        error: (error) => {

          console.error(error);

          this.errorMessage =
            error.error?.message ||
            'Unable to update vehicle.';

        }

      });

  }


  // =====================================================
  // DELETE
  // =====================================================

  deleteVehicle(vehicle: Vehicle): void {

    const confirmed = confirm(

      `Are you sure you want to delete "${vehicle.registration_number}"?`

    );


    if (!confirmed) {

      return;

    }


    this.vehicleService
      .deleteVehicle(vehicle.vehicle_id)
      .subscribe({

        next: () => {

          this.successMessage =
            'Vehicle deleted successfully.';

          this.loadVehicles();

        },


        error: (error) => {

          console.error(error);

          this.errorMessage =
            error.error?.message ||
            'Unable to delete vehicle.';

        }

      });

  }

}