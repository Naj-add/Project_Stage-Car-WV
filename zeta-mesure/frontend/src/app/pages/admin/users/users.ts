import { Component, OnInit, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';

import {
  UserService,
  User,
  UpdateUserRequest
} from '../../../services/user';

@Component({
  selector: 'app-users',
  standalone: true,
  imports: [
    CommonModule,
    FormsModule
  ],
  templateUrl: './users.html',
  styleUrl: './users.scss'
})
export class Users implements OnInit {

  users: User[] = [];

  loading = false;
  errorMessage = '';
  successMessage = '';

  // CREATE
  showCreateForm = false;

  // UPDATE
  showEditForm = false;
  selectedUser: User | null = null;

  newUser = {
    username: '',
    password: '',
    full_name: '',
    email: '',
    role_id: 3
  };

  editUser = {
    full_name: '',
    email: '',
    role_id: 3,
    is_active: 1
  };

  constructor(
    private userService: UserService,
    private cdr: ChangeDetectorRef
  ) {}

  ngOnInit(): void {
    this.loadUsers();
  }

  // =====================================================
  // LOAD USERS
  // =====================================================

  loadUsers(): void {

    this.loading = true;
    this.errorMessage = '';

    this.userService.getUsers().subscribe({

      next: (users) => {

        this.users = users;
        this.loading = false;

        this.cdr.detectChanges();
      },

      error: (error) => {

        console.error(error);

        this.errorMessage =
          error.error?.message ||
          'Unable to load users.';

        this.loading = false;

        this.cdr.detectChanges();
      }

    });
  }

  // =====================================================
  // CREATE USER
  // =====================================================

  openCreateForm(): void {

    this.showCreateForm = true;
    this.showEditForm = false;

    this.successMessage = '';
    this.errorMessage = '';
  }

  closeCreateForm(): void {

    this.showCreateForm = false;

    this.newUser = {
      username: '',
      password: '',
      full_name: '',
      email: '',
      role_id: 3
    };
  }

  createUser(): void {

    this.errorMessage = '';
    this.successMessage = '';

    if (
      !this.newUser.username ||
      !this.newUser.password ||
      !this.newUser.role_id
    ) {

      this.errorMessage =
        'Username, password and role are required.';

      return;
    }

    this.userService.createUser(this.newUser).subscribe({

      next: () => {

        this.successMessage =
          'User created successfully.';

        this.closeCreateForm();

        this.loadUsers();

        this.cdr.detectChanges();
      },

      error: (error) => {

        console.error(error);

        this.errorMessage =
          error.error?.message ||
          'Unable to create user.';

        this.cdr.detectChanges();
      }

    });
  }

  // =====================================================
  // UPDATE USER
  // =====================================================

  openEditForm(user: User): void {

    this.selectedUser = user;

    this.showEditForm = true;
    this.showCreateForm = false;

    this.successMessage = '';
    this.errorMessage = '';

    this.editUser = {
      full_name: user.full_name || '',
      email: user.email || '',
      role_id: user.role_id,
      is_active: user.is_active
    };

    this.cdr.detectChanges();
  }

  closeEditForm(): void {

    this.showEditForm = false;
    this.selectedUser = null;

    this.editUser = {
      full_name: '',
      email: '',
      role_id: 3,
      is_active: 1
    };
  }

  updateUser(): void {

    this.errorMessage = '';
    this.successMessage = '';

    if (!this.selectedUser) {

      this.errorMessage =
        'No user selected.';

      return;
    }

    const data: UpdateUserRequest = {
      full_name: this.editUser.full_name,
      email: this.editUser.email,
      role_id: Number(this.editUser.role_id),
      is_active: Number(this.editUser.is_active)
    };

    this.userService.updateUser(
      this.selectedUser.user_id,
      data
    ).subscribe({

      next: () => {

        this.successMessage =
          'User updated successfully.';

        this.closeEditForm();

        this.loadUsers();

        this.cdr.detectChanges();
      },

      error: (error) => {

        console.error(error);

        this.errorMessage =
          error.error?.message ||
          'Unable to update user.';

        this.cdr.detectChanges();
      }

    });
  }

  // =====================================================
  // DELETE / DEACTIVATE USER
  // =====================================================

  deleteUser(user: User): void {

    const confirmed = confirm(
      `Are you sure you want to deactivate "${user.username}"?`
    );

    if (!confirmed) {
      return;
    }

    this.errorMessage = '';
    this.successMessage = '';

    this.userService.deleteUser(
      user.user_id
    ).subscribe({

      next: () => {

        this.successMessage =
          'User deactivated successfully.';

        this.loadUsers();

        this.cdr.detectChanges();
      },

      error: (error) => {

        console.error(error);

        this.errorMessage =
          error.error?.message ||
          'Unable to deactivate user.';

        this.cdr.detectChanges();
      }

    });
  }

  // =====================================================
  // ROLE NAME
  // =====================================================

  getRoleName(roleId: number): string {

    switch (roleId) {

      case 1:
        return 'Back Office';

      case 2:
        return 'Administrator';

      case 3:
        return 'Dispatch';

      case 4:
        return 'Agent';

      case 5:
        return 'Client';

      default:
        return 'Unknown';
    }
  }
}