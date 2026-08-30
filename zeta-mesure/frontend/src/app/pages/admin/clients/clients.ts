import { Component, OnInit, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';

import {
  ClientService,
  Client
} from '../../../services/client';

@Component({
  selector: 'app-clients',
  standalone: true,
  imports: [
    CommonModule,
    FormsModule
  ],
  templateUrl: './clients.html',
  styleUrl: './clients.scss'
})
export class Clients implements OnInit {

  clients: Client[] = [];

  loading = false;
  errorMessage = '';
  successMessage = '';

  showCreateForm = false;
  showEditForm = false;

  selectedClient: Client | null = null;

  newClient = {
    name: '',
    email: '',
    phone: '',
    address: ''
  };

  editClient = {
    name: '',
    email: '',
    phone: '',
    address: ''
  };

  constructor(
    private clientService: ClientService,
    private cdr: ChangeDetectorRef
  ) {}

  ngOnInit(): void {
    this.loadClients();
  }

  // =====================================================
  // LOAD CLIENTS
  // =====================================================

  loadClients(): void {

    this.loading = true;
    this.errorMessage = '';

    this.clientService.getClients().subscribe({

      next: (clients) => {

        this.clients = clients;
        this.loading = false;

        this.cdr.detectChanges();
      },

      error: (error) => {

        console.error(error);

        this.errorMessage =
          error.error?.message ||
          'Unable to load clients.';

        this.loading = false;

        this.cdr.detectChanges();
      }

    });
  }

  // =====================================================
  // CREATE FORM
  // =====================================================

  openCreateForm(): void {

    this.showCreateForm = true;
    this.showEditForm = false;

    this.successMessage = '';
    this.errorMessage = '';
  }

  closeCreateForm(): void {

    this.showCreateForm = false;

    this.newClient = {
      name: '',
      email: '',
      phone: '',
      address: ''
    };
  }

  // =====================================================
  // CREATE CLIENT
  // =====================================================

  createClient(): void {

    this.errorMessage = '';
    this.successMessage = '';

    if (!this.newClient.name.trim()) {

      this.errorMessage =
        'Client name is required.';

      return;
    }

    this.clientService.createClient(
      this.newClient
    ).subscribe({

      next: () => {

        this.successMessage =
          'Client created successfully.';

        this.closeCreateForm();

        this.loadClients();

        this.cdr.detectChanges();
      },

      error: (error) => {

        console.error(error);

        this.errorMessage =
          error.error?.message ||
          'Unable to create client.';

        this.cdr.detectChanges();
      }

    });
  }

  // =====================================================
  // EDIT FORM
  // =====================================================

  openEditForm(client: Client): void {

    this.selectedClient = client;

    this.editClient = {
      name: client.name,
      email: client.email || '',
      phone: client.phone || '',
      address: client.address || ''
    };

    this.showEditForm = true;
    this.showCreateForm = false;

    this.successMessage = '';
    this.errorMessage = '';

    window.scrollTo({
      top: 0,
      behavior: 'smooth'
    });
  }

  closeEditForm(): void {

    this.showEditForm = false;
    this.selectedClient = null;

    this.editClient = {
      name: '',
      email: '',
      phone: '',
      address: ''
    };
  }

  // =====================================================
  // UPDATE CLIENT
  // =====================================================

  updateClient(): void {

    if (!this.selectedClient) {
      return;
    }

    this.errorMessage = '';
    this.successMessage = '';

    if (!this.editClient.name.trim()) {

      this.errorMessage =
        'Client name is required.';

      return;
    }

    this.clientService.updateClient(
      this.selectedClient.client_id,
      this.editClient
    ).subscribe({

      next: () => {

        this.successMessage =
          'Client updated successfully.';

        this.closeEditForm();

        this.loadClients();

        this.cdr.detectChanges();
      },

      error: (error) => {

        console.error(error);

        this.errorMessage =
          error.error?.message ||
          'Unable to update client.';

        this.cdr.detectChanges();
      }

    });
  }

  // =====================================================
  // DELETE CLIENT
  // =====================================================

  deleteClient(client: Client): void {

    const confirmed = confirm(
      `Are you sure you want to delete "${client.name}"?`
    );

    if (!confirmed) {
      return;
    }

    this.clientService.deleteClient(
      client.client_id
    ).subscribe({

      next: () => {

        this.successMessage =
          'Client deleted successfully.';

        this.loadClients();

        this.cdr.detectChanges();
      },

      error: (error) => {

        console.error(error);

        this.errorMessage =
          error.error?.message ||
          'Unable to delete client.';

        this.cdr.detectChanges();
      }

    });
  }
}