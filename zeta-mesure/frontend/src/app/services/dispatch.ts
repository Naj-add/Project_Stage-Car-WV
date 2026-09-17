import {
  Injectable
} from '@angular/core';

import {
  HttpClient,
  HttpHeaders
} from '@angular/common/http';

import {
  Observable
} from 'rxjs';


export interface Dispatch {

  dispatch_id: number;

  command_id: number;

  user_id: number;

  assigned_at: string | null;
}


@Injectable({
  providedIn: 'root'
})
export class DispatchService {


  private apiUrl =
    'http://127.0.0.1:5000/api/dispatches';


  constructor(
    private http: HttpClient
  ) {}


  private getHeaders(): HttpHeaders {

    const token =
      localStorage.getItem('access_token');

    return new HttpHeaders({

      'Content-Type': 'application/json',

      'Authorization':
        `Bearer ${token}`

    });
  }


  getDispatches(): Observable<Dispatch[]> {

    return this.http.get<Dispatch[]>(
      this.apiUrl,
      {
        headers: this.getHeaders()
      }
    );
  }


  createDispatch(data: {
    command_id: number;
    user_id: number;
    vehicle_id: number;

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