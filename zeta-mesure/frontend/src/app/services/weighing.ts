import { Injectable } from '@angular/core';
import { HttpClient, HttpHeaders } from '@angular/common/http';
import { Observable } from 'rxjs';


export interface Weighing {

  weighing_id: number;

  operation_id: number;

  section_id: number;

  weight: number;

  weighed_at: string | null;

  source_s7: string | null;

  is_valid: number;
}


@Injectable({
  providedIn: 'root'
})
export class WeighingService {

  private apiUrl =
    'http://127.0.0.1:5000/api/weighings';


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


  getOperationWeighings(
    operationId: number
  ): Observable<Weighing[]> {

    return this.http.get<Weighing[]>(
      `${this.apiUrl}/operation/${operationId}`,
      {
        headers: this.getHeaders()
      }
    );
  }


  createWeighing(data: {

    operation_id: number;

    section_id: number;

    weight: number;

    source_s7?: string;

  }): Observable<any> {

    return this.http.post(
      this.apiUrl,
      data,
      {
        headers: this.getHeaders()
      }
    );
  }
}