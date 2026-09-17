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
  CommandService,
  Command
} from '../../../services/commands';

import {
  DispatchService,
  Dispatch
} from '../../../services/dispatch';
import {
  VehicleService,
  Vehicle
} from '../../../services/vehicle';

@Component({
  selector: 'app-dispatch-assignments',

  standalone: true,

  imports: [
    CommonModule,
    FormsModule
  ],

  templateUrl: './assignments.html',

  styleUrl: './assignments.scss'
})
export class Assignments
  implements OnInit {


  commands: Command[] = [];

  dispatches: Dispatch[] = [];

  vehicles: Vehicle[] = [];
  selectedCommandId:
    number | null = null;

  selectedUserId:
    number | null = null;
  
   
  selectedVehicleId: 
    number | null = null;
  
  loading = false;


  constructor(
    private commandService:
      CommandService,

    private dispatchService:
      DispatchService,

    
    private vehicleService:
      VehicleService,
    private cdr: ChangeDetectorRef
  ) {}


  ngOnInit(): void {

    this.loadData();

  }


  loadData(): void {

    this.loading = true;


    this.commandService
      .getCommands()
      .subscribe({

        next: (data) => {

          this.commands = data;

          this.loading = false;
          this.cdr.detectChanges();
        },

        error: (error) => {

          console.error(error);

          this.loading = false;
          this.cdr.detectChanges();
        }

      });


    this.dispatchService
      .getDispatches()
      .subscribe({

        next: (data) => {

          this.dispatches = data;
          this.cdr.detectChanges();
        },

        error: (error) => {

          console.error(error);
          this.cdr.detectChanges();
        }

      });
    this.vehicleService.getVehicles()
      .subscribe({
        next: data => {
          this.vehicles = data;
          this.cdr.detectChanges();
        },
        error: error => {
          console.error(
            'Unable to load vehicles',error
          );
          this.cdr.detectChanges();
        }
      });  
  }


  assign(): void {

    if (
      this.selectedCommandId === null ||
      this.selectedUserId === null ||
      this.selectedVehicleId === null 
    ) {

      alert(
        'Command ,agent and vehicle are required.'
      );

      return;
    }


    this.dispatchService
      .createDispatch({

        command_id:
          this.selectedCommandId,

        user_id:
          this.selectedUserId,

        vehicle_id:
          this.selectedVehicleId
      })
      .subscribe({

        next: () => {

          alert(
            'Command assigned successfully.'
          );

          this.selectedCommandId = null;

          this.selectedUserId = null;

          this.selectedVehicleId = null;
          this.loadData();
          this.cdr.detectChanges();

        },

        error: (error) => {

          alert(
            error.error?.message ||
            'Unable to assign command.'
          );
          this.cdr.detectChanges();

        }

      });
  }
}