import { Injectable } from '@angular/core';
import { HttpClient, HttpHeaders } from '@angular/common/http';
import { Observable } from 'rxjs';

export interface Client {
  client_id: number;
  name: string;
  email: string | null;
  phone: string | null;
  address: string | null;
}

export interface CreateClientRequest {
  name: string;
  email?: string;
  phone?: string;
  address?: string;
}

export interface UpdateClientRequest {
  name?: string;
  email?: string;
  phone?: string;
  address?: string;
}

@Injectable({
  providedIn: 'root'
})
export class ClientService {

  private apiUrl = 'http://127.0.0.1:5000/api/clients';

  constructor(private http: HttpClient) {}

  private getHeaders(): HttpHeaders {

    const token = localStorage.getItem('access_token');

    return new HttpHeaders({
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${token}`
    });
  }

  // GET /api/clients
  getClients(): Observable<Client[]> {

    return this.http.get<Client[]>(
      this.apiUrl,
      {
        headers: this.getHeaders()
      }
    );
  }

  // GET /api/clients/:id
  getClient(clientId: number): Observable<Client> {

    return this.http.get<Client>(
      `${this.apiUrl}/${clientId}`,
      {
        headers: this.getHeaders()
      }
    );
  }

  // POST /api/clients
  createClient(
    client: CreateClientRequest
  ): Observable<Client> {

    return this.http.post<Client>(
      this.apiUrl,
      client,
      {
        headers: this.getHeaders()
      }
    );
  }

  // PUT /api/clients/:id
  updateClient(
    clientId: number,
    client: UpdateClientRequest
  ): Observable<Client> {

    return this.http.put<Client>(
      `${this.apiUrl}/${clientId}`,
      client,
      {
        headers: this.getHeaders()
      }
    );
  }

  // DELETE /api/clients/:id
  deleteClient(
    clientId: number
  ): Observable<any> {

    return this.http.delete(
      `${this.apiUrl}/${clientId}`,
      {
        headers: this.getHeaders()
      }
    );
  }
}