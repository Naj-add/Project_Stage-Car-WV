import { Injectable } from '@angular/core';
import { HttpClient, HttpHeaders } from '@angular/common/http';
import { Observable } from 'rxjs';

import { Product } from './product';

export interface Section {
  section_id: number;
  code: string;
  name: string;
  description: string | null;
  is_active: number;
}

export interface SectionConfiguration {
  configuration_id: number;
  section_id: number;
  configuration_type: string;
  configuration_name: string;
  quantity: number;
  is_required: number;
  details: string | null;
}

export interface CreateSectionRequest {
  code: string;
  name: string;
  description?: string;
}

export interface UpdateSectionRequest {
  code?: string;
  name?: string;
  description?: string;
  is_active?: number;
}

export interface CreateConfigurationRequest {
  configuration_type: string;
  configuration_name: string;
  quantity?: number;
  is_required?: number;
  details?: string;
}

@Injectable({
  providedIn: 'root'
})
export class SectionService {

  private apiUrl = 'http://127.0.0.1:5000/api/sections';

  constructor(private http: HttpClient) {}

  private getHeaders(): HttpHeaders {

    const token = localStorage.getItem('access_token');

    return new HttpHeaders({
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${token}`
    });
  }

  // =====================================================
  // SECTIONS
  // =====================================================

  getSections(): Observable<Section[]> {

    return this.http.get<Section[]>(
      this.apiUrl,
      { headers: this.getHeaders() }
    );
  }

  getSection(sectionId: number): Observable<Section> {

    return this.http.get<Section>(
      `${this.apiUrl}/${sectionId}`,
      { headers: this.getHeaders() }
    );
  }

  createSection(
    section: CreateSectionRequest
  ): Observable<any> {

    return this.http.post(
      this.apiUrl,
      section,
      { headers: this.getHeaders() }
    );
  }

  updateSection(
    sectionId: number,
    section: UpdateSectionRequest
  ): Observable<any> {

    return this.http.put(
      `${this.apiUrl}/${sectionId}`,
      section,
      { headers: this.getHeaders() }
    );
  }

  deleteSection(
    sectionId: number
  ): Observable<any> {

    return this.http.delete(
      `${this.apiUrl}/${sectionId}`,
      { headers: this.getHeaders() }
    );
  }

  // =====================================================
  // SECTION - PRODUCTS
  // =====================================================

  getSectionProducts(
    sectionId: number
  ): Observable<Product[]> {

    return this.http.get<Product[]>(
      `${this.apiUrl}/${sectionId}/products`,
      { headers: this.getHeaders() }
    );
  }

  assignProduct(
    sectionId: number,
    productId: number
  ): Observable<any> {

    return this.http.post(
      `${this.apiUrl}/${sectionId}/products/${productId}`,
      {},
      { headers: this.getHeaders() }
    );
  }

  removeProduct(
    sectionId: number,
    productId: number
  ): Observable<any> {

    return this.http.delete(
      `${this.apiUrl}/${sectionId}/products/${productId}`,
      { headers: this.getHeaders() }
    );
  }

  // =====================================================
  // CONFIGURATIONS
  // =====================================================

  getConfigurations(
    sectionId: number
  ): Observable<SectionConfiguration[]> {

    return this.http.get<SectionConfiguration[]>(
      `${this.apiUrl}/${sectionId}/configurations`,
      { headers: this.getHeaders() }
    );
  }

  createConfiguration(
    sectionId: number,
    configuration: CreateConfigurationRequest
  ): Observable<any> {

    return this.http.post(
      `${this.apiUrl}/${sectionId}/configurations`,
      configuration,
      { headers: this.getHeaders() }
    );
  }

  updateConfiguration(
    configurationId: number,
    configuration: Partial<CreateConfigurationRequest>
  ): Observable<any> {

    return this.http.put(
      `${this.apiUrl}/configurations/${configurationId}`,
      configuration,
      { headers: this.getHeaders() }
    );
  }

  deleteConfiguration(
    configurationId: number
  ): Observable<any> {

    return this.http.delete(
      `${this.apiUrl}/configurations/${configurationId}`,
      { headers: this.getHeaders() }
    );
  }
}