import { Injectable } from '@angular/core';
import { HttpClient, HttpHeaders } from '@angular/common/http';
import { Observable } from 'rxjs';

export interface Vehicle {

  vehicle_id: number;

  registration_number: string;

  vehicle_type: string | null;

  driver_name: string | null;
}


export interface CreateVehicleRequest {

  registration_number: string;

  vehicle_type?: string;

  driver_name?: string;
}


export interface UpdateVehicleRequest {

  registration_number?: string;

  vehicle_type?: string;

  driver_name?: string;
}


@Injectable({
  providedIn: 'root'
})
export class VehicleService {

  private apiUrl =
    'http://127.0.0.1:5000/api/vehicles';


  constructor(
    private http: HttpClient
  ) {}


  private getHeaders(): HttpHeaders {

    const token =
      localStorage.getItem('access_token');

    return new HttpHeaders({
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${token}`
    });
  }


  getVehicles(): Observable<Vehicle[]> {

    return this.http.get<Vehicle[]>(
      this.apiUrl,
      {
        headers: this.getHeaders()
      }
    );
  }


  createVehicle(
    vehicle: CreateVehicleRequest
  ): Observable<any> {

    return this.http.post(
      this.apiUrl,
      vehicle,
      {
        headers: this.getHeaders()
      }
    );
  }


  updateVehicle(
    vehicleId: number,
    vehicle: UpdateVehicleRequest
  ): Observable<any> {

    return this.http.put(
      `${this.apiUrl}/${vehicleId}`,
      vehicle,
      {
        headers: this.getHeaders()
      }
    );
  }


  deleteVehicle(
    vehicleId: number
  ): Observable<any> {

    return this.http.delete(
      `${this.apiUrl}/${vehicleId}`,
      {
        headers: this.getHeaders()
      }
    );
  }
}