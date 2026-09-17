import {
  Component,
  OnInit,
  ChangeDetectorRef
} from '@angular/core';

import {
  CommonModule
} from '@angular/common';

import {
  FormsModule
} from '@angular/forms';

import {
  ThresholdService,
  Threshold
} from '../../../services/threshold';

import {
  ProductService,
  Product
} from '../../../services/product';


@Component({
  selector: 'app-thresholds',

  standalone: true,

  imports: [
    CommonModule,
    FormsModule
  ],

  templateUrl: './thresholds.html',

  styleUrl: './thresholds.scss'
})


export class Thresholds implements OnInit {

  thresholds: Threshold[] = [];

  products: Product[] = [];

  loading = false;

  loadingProducts = false;

  saving = false;

  errorMessage = '';

  successMessage = '';


  showForm = false;


  editingThreshold: Threshold | null = null;


  form = {

    product_id: null as number | null,

    threshold_kg: null as number | null

  };


  constructor(

    private thresholdService: ThresholdService,

    private productService: ProductService,

    private cdr: ChangeDetectorRef

  ) {}


  ngOnInit(): void {

    this.loadProducts();

    this.loadThresholds();

  }


  // =====================================================
  // LOAD PRODUCTS
  // =====================================================

  loadProducts(): void {

    this.loadingProducts = true;

    this.productService
      .getProducts()
      .subscribe({

        next: (products) => {

          this.products = products;

          this.loadingProducts = false;

          this.cdr.detectChanges();

        },

        error: (error) => {

          console.error(error);

          this.loadingProducts = false;

          this.errorMessage =
            error.error?.message ||
            'Unable to load products.';

          this.cdr.detectChanges();

        }

      });

  }


  // =====================================================
  // LOAD THRESHOLDS
  // =====================================================

  loadThresholds(): void {

    this.loading = true;

    this.errorMessage = '';

    this.thresholdService
      .getThresholds()
      .subscribe({

        next: (thresholds) => {

          this.thresholds = thresholds;

          this.loading = false;

          this.cdr.detectChanges();

        },

        error: (error) => {

          console.error(error);

          this.errorMessage =
            error.error?.message ||
            error.error?.msg ||
            'Unable to load thresholds.';

          this.loading = false;

          this.cdr.detectChanges();

        }

      });

  }


  // =====================================================
  // REFRESH
  // =====================================================

  refresh(): void {

    this.successMessage = '';

    this.loadThresholds();

  }


  // =====================================================
  // CREATE
  // =====================================================

  openCreateForm(): void {

    this.editingThreshold = null;

    this.form = {

      product_id: null,

      threshold_kg: null

    };

    this.showForm = true;

    this.errorMessage = '';

    this.successMessage = '';

  }


  // =====================================================
  // EDIT
  // =====================================================

  openEditForm(
    threshold: Threshold
  ): void {

    this.editingThreshold = threshold;

    this.form = {

      product_id: threshold.product_id,

      threshold_kg: Number(
        threshold.threshold_kg
      )

    };

    this.showForm = true;

    this.errorMessage = '';

    this.successMessage = '';

  }


  // =====================================================
  // CLOSE
  // =====================================================

  closeForm(): void {

    this.showForm = false;

    this.editingThreshold = null;

    this.form = {

      product_id: null,

      threshold_kg: null

    };

  }


  // =====================================================
  // SAVE
  // =====================================================

  saveThreshold(): void {

    this.errorMessage = '';

    this.successMessage = '';


    if (!this.form.product_id) {

      this.errorMessage =
        'Please select a product.';

      return;

    }


    if (
      this.form.threshold_kg === null ||
      this.form.threshold_kg === undefined
    ) {

      this.errorMessage =
        'Threshold is required.';

      return;

    }


    if (this.form.threshold_kg < 0) {

      this.errorMessage =
        'Threshold cannot be negative.';

      return;

    }


    this.saving = true;


    this.thresholdService
      .saveThreshold({

        product_id:
          this.form.product_id,

        threshold_kg:
          this.form.threshold_kg

      })
      .subscribe({

        next: () => {

          this.saving = false;

          this.successMessage =
            this.editingThreshold
              ? 'Threshold updated successfully.'
              : 'Threshold saved successfully.';

          this.closeForm();

          this.loadThresholds();

        },

        error: (error) => {

          console.error(error);

          this.saving = false;

          this.errorMessage =
            error.error?.message ||
            'Unable to save threshold.';

          this.cdr.detectChanges();

        }

      });

  }


  // =====================================================
  // DELETE
  // =====================================================

  deleteThreshold(
    threshold: Threshold
  ): void {

    const productName =
      threshold.product?.name ||
      `Product #${threshold.product_id}`;


    const confirmed = confirm(

      `Are you sure you want to delete the threshold for "${productName}"?`

    );


    if (!confirmed) {

      return;

    }


    this.thresholdService
      .deleteThreshold(
        threshold.threshold_id
      )
      .subscribe({

        next: () => {

          this.successMessage =
            'Threshold deleted successfully.';

          this.loadThresholds();

        },

        error: (error) => {

          console.error(error);

          this.errorMessage =
            error.error?.message ||
            'Unable to delete threshold.';

        }

      });

  }


  // =====================================================
  // PRODUCT NAME
  // =====================================================

  getProductName(
    threshold: Threshold
  ): string {

    if (threshold.product?.name) {

      return threshold.product.name;

    }


    const product =
      this.products.find(
        p =>
          p.product_id === threshold.product_id
      );


    return product?.name ||
      `Product #${threshold.product_id}`;

  }

}