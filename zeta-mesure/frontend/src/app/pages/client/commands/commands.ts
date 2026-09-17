import {
  Component,
  OnInit, ChangeDetectorRef
} from '@angular/core';

import {
  CommonModule
} from '@angular/common';
import {
  RouterLink
}from '@angular/router';
import {
  FormsModule
} from '@angular/forms';

import {
  CommandService,
  Command
} from '../../../services/commands';

import {
  ProductService,
  Product
} from '../../../services/product';


interface CommandLineForm {
  product_id: number | null;
  expected_weight: number | null;
}


@Component({
  selector: 'app-client-commands',

  standalone: true,

  imports: [
    CommonModule,
    FormsModule,
    RouterLink
  ],

  templateUrl: './commands.html',

  styleUrl: './commands.scss'
})
export class Commands implements OnInit {

  commands: Command[] = [];

  products: Product[] = [];

  loading = false;

  loadingProducts = false;

  saving = false;

  clientId: number | null = null;

  operationType = 'ACHAT';

  lines: CommandLineForm[] = [
    {
      product_id: null,
      expected_weight: null
    }
  ];


  constructor(
    private commandService: CommandService,
    private productService: ProductService,
    private cdr : ChangeDetectorRef
  ) {}


  ngOnInit(): void {

    /*
     * For now the client ID is entered here
     * because app_users is not yet linked directly
     * to clients in the current database schema.
     */
    this.clientId = 1;

    this.loadProducts();

    this.loadCommands();
  }


  loadProducts(): void {

    this.loadingProducts = true;

    this.productService
      .getProducts()
      .subscribe({

        next: (data) => {

          this.products = data;

          this.loadingProducts = false;
          this.cdr.detectChanges();

        },

        error: (error) => {

          console.error(
            'Error loading products',
            error
          );

          this.loadingProducts = false;
          this.cdr.detectChanges();
          alert(
            'Unable to load products.'
          );

        }

      });
  }


  loadCommands(): void {

    this.loading = true;

    this.commandService
      .getCommands()
      .subscribe({

        next: (data) => {

          this.commands = data;

          this.loading = false;
          this.cdr.detectChanges();
        },

        error: (error) => {

          console.error(
            'Error loading commands',
            error
          );

          this.loading = false;
          this.cdr.detectChanges();
        }

      });
  }


  addLine(): void {

    this.lines.push({
      product_id: null,
      expected_weight: null
    });

  }


  removeLine(index: number): void {

    if (this.lines.length === 1) {

      return;

    }

    this.lines.splice(index, 1);

  }


  getProductName(productId: number): string {

    const product =
      this.products.find(
        p => p.product_id === productId
      );

    return product
      ? product.name
      : 'Unknown product';
  }


  createCommand(): void {

    if (this.clientId === null) {

      alert(
        'Client information is required.'
      );

      return;
    }


    if (this.lines.length === 0) {

      alert(
        'At least one product is required.'
      );

      return;
    }


    const invalidLine =
      this.lines.some(
        line =>
          line.product_id === null ||
          line.expected_weight === null ||
          line.expected_weight <= 0
      );


    if (invalidLine) {

      alert(
        'Please select a product and enter a valid expected weight for every line.'
      );

      return;
    }


    this.saving = true;


    this.commandService
      .createCommand({

        client_id: this.clientId,

        operation_type:
          this.operationType,

        lines: this.lines.map(line => ({

          product_id:
            line.product_id as number,

          expected_weight:
            line.expected_weight as number

        }))

      })
      .subscribe({

        next: () => {

          alert(
            'Command created successfully.'
          );

          this.saving = false;

          this.lines = [
            {
              product_id: null,
              expected_weight: null
            }
          ];
          this.cdr.detectChanges();
          this.loadCommands();
          
        },

        error: (error) => {

          console.error(
            'Error creating command',
            error
          );

          alert(
            error.error?.message ||
            'Error creating command.'
          );

          this.saving = false;
          this.cdr.detectChanges();
        }

      });
  }
}