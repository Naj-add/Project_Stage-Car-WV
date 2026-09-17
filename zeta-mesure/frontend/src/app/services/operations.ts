import { Injectable, inject } from '@angular/core';
import {
  HttpClient,
  HttpHeaders
} from '@angular/common/http';
import { Observable } from 'rxjs';
import { Auth } from './auth';

export interface OperationSection {
  section_id: number;
  section_code: string;
  section_name: string;
  product_id: number;
  product_code: string;
  product_name: string;
  expected_weight: number;
}

export interface OperationVehicle {
  vehicle_id: number;
  registration_number: string;
  vehicle_type: string | null;
  driver_name: string | null;
}

export interface OperationClient {
  client_id: number;
  name: string;
}

export interface AssignedOperation {
  operation_id: number;
  command_id: number;
  operation_type: string;
  status: string;

  vehicle: OperationVehicle;
  client: OperationClient;

  sections: OperationSection[];
}

export interface StartOperationResponse {
  message: string;
  operation_id: number;
  status: string;
  section_code: string;
  acquisition: any;
}

@Injectable({
  providedIn: 'root'
})
export class OperationService {

  private http = inject(HttpClient);
  private auth = inject(Auth);

  private apiUrl =
    'http://127.0.0.1:5000/api/operations';

  private getHeaders(): HttpHeaders {

    const token = this.auth.getToken();

    console.log(
      'OperationService - token exists:',
      !!token
    );

    if (!token) {
      console.error(
        'OperationService - NO JWT TOKEN FOUND'
      );
    }

    return new HttpHeaders({
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${token}`
    });
  }

  getAssignedOperations(): Observable<AssignedOperation[]> {

    return this.http.get<AssignedOperation[]>(
      `${this.apiUrl}/assigned`,
      {
        headers: this.getHeaders()
      }
    );
  }

  getOperation(
    operationId: number
  ): Observable<AssignedOperation> {

    return this.http.get<AssignedOperation>(
      `${this.apiUrl}/${operationId}`,
      {
        headers: this.getHeaders()
      }
    );
  }

  startOperation(
    operationId: number
  ): Observable<StartOperationResponse> {

    return this.http.put<StartOperationResponse>(
      `${this.apiUrl}/${operationId}/start`,
      {},
      {
        headers: this.getHeaders()
      }
    );
  }

  getWeighingStatus(
    operationId: number,
    sectionCode?: string
  ): Observable<any> {

    let url =
      `${this.apiUrl}/${operationId}/weighing-status`;

    if (sectionCode) {
      url +=
        `?section_code=${encodeURIComponent(sectionCode)}`;
    }

    return this.http.get<any>(
      url,
      {
        headers: this.getHeaders()
      }
    );
  }

  validateWeighing(
    operationId: number,
    sectionCode: string
  ): Observable<any> {

    return this.http.post<any>(
      `${this.apiUrl}/${operationId}/weighing/validate`,
      {
        section_code: sectionCode
      },
      {
        headers: this.getHeaders()
      }
    );
  }

  cancelWeighing(
    operationId: number,
    sectionCode: string
  ): Observable<any> {

    return this.http.post<any>(
      `${this.apiUrl}/${operationId}/weighing/cancel`,
      {
        section_code: sectionCode
      },
      {
        headers: this.getHeaders()
      }
    );
  }

  getWeighings(
    operationId: number
  ): Observable<any[]> {

    return this.http.get<any[]>(
      `${this.apiUrl}/${operationId}/weighings`,
      {
        headers: this.getHeaders()
      }
    );
  }

  getEvents(
    operationId: number
  ): Observable<any[]> {

    return this.http.get<any[]>(
      `${this.apiUrl}/${operationId}/events`,
      {
        headers: this.getHeaders()
      }
    );
  }
}