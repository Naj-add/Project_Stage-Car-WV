import { Injectable } from '@angular/core';
import {
  HttpClient,
  HttpHeaders
} from '@angular/common/http';

import {
  Observable
} from 'rxjs';


export type TransportIncidentStatus =
  | 'OPEN'
  | 'VISA_BO'
  | 'REPLACEMENT_DECLARED'
  | 'VALIDATED'
  | 'CANCELLED';


export type TransportPerimeter =
  | 'COMPLET'
  | 'TETE'
  | 'REMORQUE';


export interface TransportIncident {

  incident_id: number;

  operation_id: number;

  original_vehicle_id: number | null;

  original_vehicle_registration: string | null;

  replacement_vehicle_id: number | null;

  replacement_vehicle_registration: string | null;

  perimeter: TransportPerimeter | null;

  bo_visa_id: number | null;

  bo_validation_id: number | null;

  status: TransportIncidentStatus | string;

  created_at: string | null;

  visa_at: string | null;

  validated_at: string | null;
}


export interface CreateTransportIncidentRequest {
  operation_id: number;
}


export interface ReplacementRequest {
  replacement_vehicle_id: number;
  perimeter: TransportPerimeter;
}


@Injectable({
  providedIn: 'root'
})
export class TransportIncidentService {

  private apiUrl =
    'http://127.0.0.1:5000/api/transport-incidents';


  constructor(
    private http: HttpClient
  ) {}


  private getHeaders(): HttpHeaders {

    const token =
      localStorage.getItem('token') ||
      localStorage.getItem('access_token');

    return new HttpHeaders({
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${token}`
    });
  }


  getIncidents(): Observable<TransportIncident[]> {

    return this.http.get<TransportIncident[]>(
      this.apiUrl,
      {
        headers: this.getHeaders()
      }
    );
  }


  getIncident(
    incidentId: number
  ): Observable<TransportIncident> {

    return this.http.get<TransportIncident>(
      `${this.apiUrl}/${incidentId}`,
      {
        headers: this.getHeaders()
      }
    );
  }


  createIncident(
    data: CreateTransportIncidentRequest
  ): Observable<any> {

    return this.http.post(
      this.apiUrl,
      data,
      {
        headers: this.getHeaders()
      }
    );
  }


  giveVisa(
    incidentId: number
  ): Observable<any> {

    return this.http.post(
      `${this.apiUrl}/${incidentId}/visa`,
      {},
      {
        headers: this.getHeaders()
      }
    );
  }


  declareReplacement(
    incidentId: number,
    data: ReplacementRequest
  ): Observable<any> {

    return this.http.post(
      `${this.apiUrl}/${incidentId}/replacement`,
      data,
      {
        headers: this.getHeaders()
      }
    );
  }


  validateIncident(
    incidentId: number
  ): Observable<any> {

    return this.http.post(
      `${this.apiUrl}/${incidentId}/validate`,
      {},
      {
        headers: this.getHeaders()
      }
    );
  }
}