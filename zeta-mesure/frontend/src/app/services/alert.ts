import { Injectable } from '@angular/core';

import {
  HttpClient,
  HttpHeaders
} from '@angular/common/http';

import { Observable } from 'rxjs';


export interface Alert {

  alert_id: number;

  operation_id: number;

  alert_type: string;

  status: 'OPEN' | 'HANDLED' | string;

  created_at: string | null;

  handled_by: number | null;

}


export interface Reconciliation {

  reconciliation_id: number;

  operation_id: number;

  expected_weight: number;

  weighed_weight: number;

  difference: number;

  applied_threshold: number;

  status: string;

}


export interface Weighing {

  weighing_id: number;

  operation_id: number;

  section_id: number;

  weight: number;

  weighed_at: string | null;

  source_s7: string | null;

  is_valid: number;

}


export interface OperationEvent {

  event_id: number;

  operation_id: number;

  event_type: string;

  user_id: number | null;

  created_at: string | null;

}


@Injectable({
  providedIn: 'root'
})
export class AlertService {

  private apiUrl =
    'http://127.0.0.1:5000/api/alerts';

  private reconciliationUrl =
    'http://127.0.0.1:5000/api/reconciliations';

  private operationsUrl =
    'http://127.0.0.1:5000/api/operations';


  constructor(
    private http: HttpClient
  ) {}


  private getHeaders(): HttpHeaders {

    const token =
      localStorage.getItem('token') ||
      localStorage.getItem('access_token');

    return new HttpHeaders({

      'Content-Type':
        'application/json',

      Authorization:
        `Bearer ${token}`

    });

  }


  // ============================================================
  // ALERTS
  // ============================================================

  getAlerts(): Observable<Alert[]> {

    return this.http.get<Alert[]>(
      this.apiUrl,
      {
        headers:
          this.getHeaders()
      }
    );

  }


  getAlert(
    alertId: number
  ): Observable<Alert> {

    return this.http.get<Alert>(
      `${this.apiUrl}/${alertId}`,
      {
        headers:
          this.getHeaders()
      }
    );

  }


  handleAlert(
    alertId: number
  ): Observable<any> {

    return this.http.put(
      `${this.apiUrl}/${alertId}/handle`,
      {},
      {
        headers:
          this.getHeaders()
      }
    );

  }


  // ============================================================
  // RECONCILIATION
  // ============================================================

  getOperationReconciliation(
    operationId: number
  ): Observable<Reconciliation> {

    return this.http.get<Reconciliation>(
      `${this.reconciliationUrl}/operation/${operationId}`,
      {
        headers:
          this.getHeaders()
      }
    );

  }


  // ============================================================
  // WEIGHINGS
  // ============================================================

  getOperationWeighings(
    operationId: number
  ): Observable<Weighing[]> {

    return this.http.get<Weighing[]>(
      `${this.operationsUrl}/${operationId}/weighings`,
      {
        headers:
          this.getHeaders()
      }
    );

  }


  // ============================================================
  // EVENTS
  // ============================================================

  getOperationEvents(
    operationId: number
  ): Observable<OperationEvent[]> {

    return this.http.get<OperationEvent[]>(
      `${this.operationsUrl}/${operationId}/events`,
      {
        headers:
          this.getHeaders()
      }
    );

  }

}