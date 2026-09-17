import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';

export interface ThresholdProduct {
  product_id: number;
  name: string;
}

export interface Threshold {
  threshold_id: number;
  product_id: number;
  threshold_kg: number;
  product?: ThresholdProduct | null;
}

export interface SaveThresholdRequest {
  product_id: number;
  threshold_kg: number;
}

@Injectable({
  providedIn: 'root'
})
export class ThresholdService {

  private apiUrl = 'http://127.0.0.1:5000/api/thresholds';

  constructor(
    private http: HttpClient
  ) {}

  getThresholds(): Observable<Threshold[]> {
    return this.http.get<Threshold[]>(
      this.apiUrl
    );
  }

  getThreshold(
    thresholdId: number
  ): Observable<Threshold> {

    return this.http.get<Threshold>(
      `${this.apiUrl}/${thresholdId}`
    );
  }

  saveThreshold(
    data: SaveThresholdRequest
  ): Observable<any> {

    return this.http.post(
      this.apiUrl,
      data
    );
  }

  deleteThreshold(
    thresholdId: number
  ): Observable<any> {

    return this.http.delete(
      `${this.apiUrl}/${thresholdId}`
    );
  }
}