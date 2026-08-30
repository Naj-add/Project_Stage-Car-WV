import { Injectable } from '@angular/core';
import { HttpClient, HttpHeaders } from '@angular/common/http';
import { Observable } from 'rxjs';

export interface User {
  user_id: number;
  username: string;
  full_name: string | null;
  email: string | null;
  is_active: number;
  role_id: number;
}

export interface CreateUserRequest {
  username: string;
  password: string;
  full_name?: string;
  email?: string;
  role_id: number;
}

export interface UpdateUserRequest {
  full_name?: string;
  email?: string;
  role_id?: number;
  is_active?: number;
}

@Injectable({
  providedIn: 'root'
})
export class UserService {

  private apiUrl = 'http://127.0.0.1:5000/api/users';

  constructor(private http: HttpClient) {}

  private getHeaders(): HttpHeaders {
    const token = localStorage.getItem('access_token');

    return new HttpHeaders({
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${token}`
    });
  }

  getUsers(): Observable<User[]> {
    return this.http.get<User[]>(
      this.apiUrl,
      { headers: this.getHeaders() }
    );
  }

  createUser(user: CreateUserRequest): Observable<any> {
    return this.http.post(
      this.apiUrl,
      user,
      { headers: this.getHeaders() }
    );
  }

  updateUser(userId: number, user: UpdateUserRequest): Observable<any> {
    return this.http.put(
      `${this.apiUrl}/${userId}`,
      user,
      { headers: this.getHeaders() }
    );
  }

  deleteUser(userId: number): Observable<any> {
    return this.http.delete(
      `${this.apiUrl}/${userId}`,
      { headers: this.getHeaders() }
    );
  }
}