import { Injectable } from '@angular/core';
import {
  HttpClient,
  HttpHeaders
} from '@angular/common/http';

import { Observable } from 'rxjs';


export interface ReconciliationResult {

  reconciliation_id: number;

  operation_id: number;

  expected_weight: number;

  weighed_weight: number;

  difference: number;

  applied_threshold: number;

  status: 'OK' | 'DISCREPANCY' | string;
}


@Injectable({
  providedIn: 'root'
})
export class ReconciliationService {

  private apiUrl =
    'http://127.0.0.1:5000/api/reconciliations';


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


  // ==========================================================
  // GET ALL
  // ==========================================================

  getReconciliations():
    Observable<ReconciliationResult[]> {

    console.log(
      '🔵 GET /api/reconciliations'
    );

    return this.http.get<
      ReconciliationResult[]
    >(
      this.apiUrl,
      {
        headers:
          this.getHeaders()
      }
    );
  }


  // ==========================================================
  // GET ONE
  // ==========================================================

  getOperationReconciliation(
    operationId: number
  ):
    Observable<ReconciliationResult> {

    return this.http.get<
      ReconciliationResult
    >(
      `${this.apiUrl}/operation/${operationId}`,
      {
        headers:
          this.getHeaders()
      }
    );
  }
}