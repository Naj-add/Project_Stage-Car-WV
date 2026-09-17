import { ChangeDetectorRef, Component, inject } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { Router } from '@angular/router';
import { Auth } from '../../services/auth';

@Component({
  selector: 'app-login',
  standalone: true,
  imports: [FormsModule],
  templateUrl: './login.html',
  styleUrl: './login.scss',
})
export class Login {

  private auth = inject(Auth);
  private router = inject(Router);
  private cdr = inject(ChangeDetectorRef);

  username = '';
  password = '';

  loading = false;
  errorMessage = '';
  successMessage = '';

  loggedIn = false;
  currentUser: any = null;

  constructor() {
    this.checkLogin();
  }

  login(): void {

    this.errorMessage = '';
    this.successMessage = '';

    if (!this.username || !this.password) {
      this.errorMessage =
        'Please enter your username and password.';
      return;
    }

    this.loading = true;

    this.auth.login({
      username: this.username,
      password: this.password,
    }).subscribe({

      next: (response) => {

        this.loading = false;

        this.loggedIn = true;
        this.currentUser = response.user;

        this.successMessage = 'Login successful!';

        this.password = '';

        this.cdr.detectChanges();

        switch (response.user.role_id) {

         case 1:
         // BACK OFFICE
           this.router.navigate(['/back-office']);
           break;

         case 2:
         // ADMIN
           this.router.navigate(['/admin/dashboard']);
           break;

         case 3:
          // DISPATCH
           this.router.navigate(['/dispatch/assignments']);
           break;

         case 4:
          // AGENT
           this.router.navigate(['/agent/dashboard']);
           break;

         case 5:
          // CLIENT
           this.router.navigate(['/client/dashboard']);
           break;

         default:
           this.errorMessage = 'Unknown user role.';
           break;
        }
      },

      error: (error) => {

        this.loading = false;

        if (error.status === 401) {

          this.errorMessage =
            'Invalid username or password.';

        } else if (error.status === 0) {

          this.errorMessage =
            'Cannot connect to the backend. Make sure Flask is running.';

        } else {

          this.errorMessage =
            'Login failed. Please try again.';
        }

        this.cdr.detectChanges();
      },

    });
  }

  logout(): void {

    this.auth.logout();

    this.loggedIn = false;
    this.currentUser = null;

    this.username = '';
    this.password = '';

    this.successMessage = '';
    this.errorMessage = '';

    this.router.navigate(['/login']);
  }

  private checkLogin(): void {

    if (this.auth.isLoggedIn()) {

      this.loggedIn = true;
      this.currentUser = this.auth.getUser();

    }
  }
}