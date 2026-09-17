import { Injectable, inject } from '@angular/core';
import {
  HttpClient,
  HttpHeaders
} from '@angular/common/http';
import { Observable } from 'rxjs';

import { Auth } from './auth';


export interface MerchandiseAIResult {
  success: boolean;
  status: string;
  operation_id: number;

  expected_product: string | null;
  detected_product: string | null;

  confidence: number;
  match: boolean;

  alert_required: boolean;
  reason: string | null;
}


export interface PlateComponentResult {
  number: string;
  letter: string;
  code: string;
}


export interface PlateAnalysisResult {
  success: boolean;
  status: string;

  plate: string | null;

  detection_confidence: number;
  ocr_confidence: number;

  bbox?: {
    x1: number;
    x2: number;
    y1: number;
    y2: number;
  };

  components?: PlateComponentResult;
}


export interface PlateVerificationResult {
  success: boolean;
  status: string;
  operation_id?: number;

  entrance: PlateAnalysisResult;
  exit: PlateAnalysisResult;

  match: boolean;
  alert_required: boolean;
}


@Injectable({
  providedIn: 'root'
})
export class AIService {

  private http = inject(HttpClient);
  private auth = inject(Auth);

  private apiUrl =
    'http://127.0.0.1:5000/api/ai';


  // ============================================================
  // JWT HEADERS
  // ============================================================

  private getHeaders(): HttpHeaders {

    const token = this.auth.getToken();

    console.log(
      'AIService - token exists:',
      !!token
    );

    if (!token) {
      console.error(
        'AIService - NO JWT TOKEN FOUND'
      );
    }

    return new HttpHeaders({
      Authorization: `Bearer ${token ?? ''}`
    });
  }


  // ============================================================
  // MERCHANDISE ANALYSIS
  // ============================================================

  analyzeMerchandise(
    operationId: number,
    image: File,
    sectionCode?: string
  ): Observable<MerchandiseAIResult> {

    const formData = new FormData();

    formData.append(
      'image',
      image,
      image.name
    );

    if (sectionCode) {

      formData.append(
        'section_code',
        sectionCode
      );
    }

    return this.http.post<MerchandiseAIResult>(
      `${this.apiUrl}/operations/${operationId}/merchandise`,
      formData,
      {
        headers: this.getHeaders()
      }
    );
  }


  // ============================================================
  // VEHICLE / PLATE VERIFICATION
  // ============================================================

  verifyVehicle(
    operationId: number,
    entranceImage: File,
    exitImage: File
  ): Observable<PlateVerificationResult> {

    const formData = new FormData();

    formData.append(
      'entrance_image',
      entranceImage,
      entranceImage.name
    );

    formData.append(
      'exit_image',
      exitImage,
      exitImage.name
    );

    return this.http.post<PlateVerificationResult>(
      `${this.apiUrl}/operations/${operationId}/plate/verify`,
      formData,
      {
        headers: this.getHeaders()
      }
    );
  }
}