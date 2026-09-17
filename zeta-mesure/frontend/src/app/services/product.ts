import { Injectable } from '@angular/core';

import {
  HttpClient,
  HttpHeaders
} from '@angular/common/http';

import { Observable } from 'rxjs';


export interface Product {

  product_id: number;

  code: string;

  name: string;

  description: string | null;

  unit: string;

}


@Injectable({
  providedIn: 'root'
})
export class ProductService {

  private apiUrl =
    'http://127.0.0.1:5000/api/products';


  constructor(
    private http: HttpClient
  ) {}


  private getHeaders(): HttpHeaders {

    const token =
      localStorage.getItem('access_token');

    return new HttpHeaders({

      'Content-Type':
        'application/json',

      'Authorization':
        `Bearer ${token}`

    });

  }


  // =====================================================
  // GET ALL PRODUCTS
  // =====================================================

  getProducts(): Observable<Product[]> {

    return this.http.get<Product[]>(

      this.apiUrl,

      {
        headers:
          this.getHeaders()
      }

    );

  }


  // =====================================================
  // GET ONE PRODUCT
  // =====================================================

  getProduct(
    productId: number
  ): Observable<Product> {

    return this.http.get<Product>(

      `${this.apiUrl}/${productId}`,

      {
        headers:
          this.getHeaders()
      }

    );

  }


  // =====================================================
  // CREATE
  // =====================================================

  createProduct(data: {

    code: string;

    name: string;

    description: string | null;

    unit: string;

  }): Observable<any> {

    return this.http.post(

      this.apiUrl,

      data,

      {
        headers:
          this.getHeaders()
      }

    );

  }


  // =====================================================
  // UPDATE
  // =====================================================

  updateProduct(

    productId: number,

    data: {

      code: string;

      name: string;

      description: string | null;

      unit: string;

    }

  ): Observable<any> {

    return this.http.put(

      `${this.apiUrl}/${productId}`,

      data,

      {
        headers:
          this.getHeaders()
      }

    );

  }


  // =====================================================
  // DELETE
  // =====================================================

  deleteProduct(
    productId: number
  ): Observable<any> {

    return this.http.delete(

      `${this.apiUrl}/${productId}`,

      {
        headers:
          this.getHeaders()
      }

    );

  }

}