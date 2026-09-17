import { Injectable } from '@angular/core';
import {
  HttpClient,
  HttpHeaders
} from '@angular/common/http';
import { Observable } from 'rxjs';


export interface Stock {

  stock_id: number;

  section_id: number;
  section_code: string | null;
  section_name: string | null;

  product_id: number;
  product_code: string | null;
  product_name: string | null;

  unit: string;

  quantity: number;

  updated_at: string | null;
}


export interface StockMovement {

  movement_id: number;

  stock_id: number;

  movement_type:
    | 'ALIMENTATION'
    | 'LIQUIDATION'
    | string;

  quantity: number;

  reason: string | null;

  created_at: string | null;

  created_by: number | null;

  user_name: string | null;

  section_id: number | null;
  section_code: string | null;
  section_name: string | null;

  product_id: number | null;
  product_code: string | null;
  product_name: string | null;
}


export interface StockMovementRequest {

  section_id: number;

  product_id: number;

  movement_type:
    | 'ALIMENTATION'
    | 'LIQUIDATION';

  quantity: number;

  reason?: string;
}


@Injectable({
  providedIn: 'root'
})
export class StockService {

  private apiUrl =
    'http://127.0.0.1:5000/api/stocks';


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


  getStocks(): Observable<Stock[]> {

    return this.http.get<Stock[]>(
      this.apiUrl,
      {
        headers:
          this.getHeaders()
      }
    );
  }


  getMovements(): Observable<StockMovement[]> {

    return this.http.get<StockMovement[]>(
      `${this.apiUrl}/movements`,
      {
        headers:
          this.getHeaders()
      }
    );
  }


  createMovement(
    data: StockMovementRequest
  ): Observable<any> {

    return this.http.post(
      `${this.apiUrl}/movement`,
      data,
      {
        headers:
          this.getHeaders()
      }
    );
  }


  initializeStock(
    sectionId: number,
    productId: number,
    quantity: number
  ): Observable<any> {

    return this.http.post(
      `${this.apiUrl}/initialize`,
      {
        section_id: sectionId,
        product_id: productId,
        quantity: quantity
      },
      {
        headers:
          this.getHeaders()
      }
    );
  }
  applyOperationStock(
    operationId: number
  ): Observable<any> {

    return this.http.post(
      `${this.apiUrl}/apply-operation/${operationId}`,
      {},
      {
        headers: this.getHeaders()
      }
    );
  }
}