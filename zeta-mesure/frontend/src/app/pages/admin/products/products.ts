import {
  Component,
  OnInit,
  ChangeDetectorRef
} from '@angular/core';

import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';

import {
  ProductService,
  Product
} from '../../../services/product';


@Component({
  selector: 'app-products',

  standalone: true,

  imports: [
    CommonModule,
    FormsModule
  ],

  templateUrl: './products.html',

  styleUrl: './products.scss'
})
export class Products implements OnInit {

  products: Product[] = [];

  loading = false;
  saving = false;

  errorMessage = '';
  successMessage = '';

  // CREATE
  showCreateForm = false;

  newProduct = {
    code: '',
    name: '',
    description: '',
    unit: 'KG'
  };

  // EDIT
  showEditForm = false;

  selectedProduct: Product | null = null;

  editProduct = {
    code: '',
    name: '',
    description: '',
    unit: 'KG'
  };


  constructor(
    private productService: ProductService,
    private cdr: ChangeDetectorRef
  ) {}


  ngOnInit(): void {

    this.loadProducts();

  }


  // =====================================================
  // LOAD PRODUCTS
  // =====================================================

  loadProducts(): void {

    this.loading = true;

    this.errorMessage = '';

    this.productService
      .getProducts()
      .subscribe({

        next: (products) => {

          this.products = products;

          this.loading = false;

          this.cdr.detectChanges();

        },

        error: (error) => {

          console.error(
            'Error loading products',
            error
          );

          this.errorMessage =
            error.error?.message ||
            'Unable to load products.';

          this.loading = false;

          this.cdr.detectChanges();

        }

      });

  }


  // =====================================================
  // CREATE PRODUCT
  // =====================================================

  openCreateForm(): void {

    this.showCreateForm = true;

    this.showEditForm = false;

    this.errorMessage = '';

    this.successMessage = '';

  }


  closeCreateForm(): void {

    this.showCreateForm = false;

    this.resetNewProduct();

  }


  createProduct(): void {

    this.errorMessage = '';

    this.successMessage = '';


    if (
      !this.newProduct.code.trim() ||
      !this.newProduct.name.trim()
    ) {

      this.errorMessage =
        'Product code and name are required.';

      return;

    }


    this.saving = true;


    this.productService
      .createProduct({

        code:
          this.newProduct.code.trim(),

        name:
          this.newProduct.name.trim(),

        description:
          this.newProduct.description.trim() || null,

        unit:
          this.newProduct.unit

      })
      .subscribe({

        next: () => {

          this.saving = false;

          this.showCreateForm = false;

          this.resetNewProduct();

          this.successMessage =
            'Product created successfully.';

          this.loadProducts();

        },

        error: (error) => {

          console.error(
            'Error creating product',
            error
          );

          this.saving = false;

          this.errorMessage =
            error.error?.message ||
            'Unable to create product.';

          this.cdr.detectChanges();

        }

      });

  }


  // =====================================================
  // EDIT PRODUCT
  // =====================================================

  openEditForm(product: Product): void {

    this.selectedProduct = product;

    this.showEditForm = true;

    this.showCreateForm = false;

    this.errorMessage = '';

    this.successMessage = '';


    this.editProduct = {

      code:
        product.code,

      name:
        product.name,

      description:
        product.description || '',

      unit:
        product.unit

    };

  }


  closeEditForm(): void {

    this.showEditForm = false;

    this.selectedProduct = null;

  }


  updateProduct(): void {

    if (!this.selectedProduct) {

      return;

    }


    this.errorMessage = '';

    this.successMessage = '';


    if (
      !this.editProduct.code.trim() ||
      !this.editProduct.name.trim()
    ) {

      this.errorMessage =
        'Product code and name are required.';

      return;

    }


    this.saving = true;


    this.productService
      .updateProduct(

        this.selectedProduct.product_id,

        {

          code:
            this.editProduct.code.trim(),

          name:
            this.editProduct.name.trim(),

          description:
            this.editProduct.description.trim() || null,

          unit:
            this.editProduct.unit

        }

      )
      .subscribe({

        next: () => {

          this.saving = false;

          this.showEditForm = false;

          this.selectedProduct = null;

          this.successMessage =
            'Product updated successfully.';

          this.loadProducts();

        },

        error: (error) => {

          console.error(
            'Error updating product',
            error
          );

          this.saving = false;

          this.errorMessage =
            error.error?.message ||
            'Unable to update product.';

          this.cdr.detectChanges();

        }

      });

  }


  // =====================================================
  // DELETE PRODUCT
  // =====================================================

  deleteProduct(product: Product): void {

    const confirmed =
      confirm(
        `Are you sure you want to delete "${product.name}"?`
      );


    if (!confirmed) {

      return;

    }


    this.errorMessage = '';

    this.successMessage = '';

    this.saving = true;


    this.productService
      .deleteProduct(product.product_id)
      .subscribe({

        next: () => {

          this.saving = false;

          this.successMessage =
            'Product deleted successfully.';

          this.loadProducts();

        },

        error: (error) => {

          console.error(
            'Error deleting product',
            error
          );

          this.saving = false;

          this.errorMessage =
            error.error?.message ||
            'Unable to delete product.';

          this.cdr.detectChanges();

        }

      });

  }


  // =====================================================
  // RESET
  // =====================================================

  resetNewProduct(): void {

    this.newProduct = {

      code: '',

      name: '',

      description: '',

      unit: 'KG'

    };

  }

}