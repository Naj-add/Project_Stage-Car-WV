import { Injectable } from '@angular/core';
import {
  HttpClient,
  HttpHeaders
} from '@angular/common/http';

import { Observable } from 'rxjs';


export interface CommandLine {

  command_line_id?: number;

  product_id: number;

  expected_weight: number;
}


export interface Command {

  command_id: number;

  client_id: number;

  operation_type: string;

  status: string;

  created_at: string | null;

  lines?: CommandLine[];
}


@Injectable({
  providedIn: 'root'
})
export class CommandService {

  private apiUrl =
    'http://127.0.0.1:5000/api/commands';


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


  getCommands(): Observable<Command[]> {

    return this.http.get<Command[]>(
      this.apiUrl,
      {
        headers: this.getHeaders()
      }
    );
  }


  getCommand(
    commandId: number
  ): Observable<Command> {

    return this.http.get<Command>(
      `${this.apiUrl}/${commandId}`,
      {
        headers: this.getHeaders()
      }
    );
  }

  getCommandTracking(commandId: number): Observable<any> {
    return this.http.get<any>(
      `${this.apiUrl}/${commandId}/tracking`,
      {
        headers: this.getHeaders()
      }
    );
  }
  createCommand(data: {

    client_id: number;

    operation_type: string;

    lines: CommandLine[];

  }): Observable<any> {

    return this.http.post(
      this.apiUrl,
      data,
      {
        headers: this.getHeaders()
      }
    );
  }


  updateStatus(
    commandId: number,
    status: string
  ): Observable<any> {

    return this.http.put(
      `${this.apiUrl}/${commandId}/status`,
      {
        status
      },
      {
        headers: this.getHeaders()
      }
    );
  }
}