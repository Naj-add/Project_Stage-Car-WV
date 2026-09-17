import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';

import {
  StockService,
  Stock,
  StockMovement,
  StockMovementRequest
} from '../../../services/stock';

import {
  SectionService,
  Section
} from '../../../services/section';

import {
  ProductService,
  Product
} from '../../../services/product';


@Component({
  selector: 'app-stock',
  standalone: true,

  imports: [
    CommonModule,
    FormsModule
  ],

  templateUrl: './stock.html',
  styleUrl: './stock.scss'
})
export class StockComponent implements OnInit {

  // =====================================================
  // DATA
  // =====================================================

  stocks: Stock[] = [];

  movements: StockMovement[] = [];

  sections: Section[] = [];

  products: Product[] = [];


  // =====================================================
  // LOADING
  // =====================================================

  loading = false;

  movementLoading = false;

  initializeLoading = false;


  // =====================================================
  // MESSAGES
  // =====================================================

  errorMessage = '';

  successMessage = '';


  // =====================================================
  // TABS
  // =====================================================

  activeTab: 'stock' | 'movements' = 'stock';


  // =====================================================
  // MOVEMENT MODAL
  // =====================================================

  showMovementModal = false;

  movementType:
    | 'ALIMENTATION'
    | 'LIQUIDATION' = 'ALIMENTATION';

  selectedStock: Stock | null = null;

  movementQuantity: number | null = null;

  movementReason = '';


  // =====================================================
  // INITIALIZE STOCK MODAL
  // =====================================================

  showInitializeModal = false;

  initializeSectionId: number | null = null;

  initializeProductId: number | null = null;

  initializeQuantity: number | null = null;


  constructor(

    private stockService: StockService,

    private sectionService: SectionService,

    private productService: ProductService

  ) {}


  // =====================================================
  // INIT
  // =====================================================

  ngOnInit(): void {

    this.loadStocks();

    this.loadMovements();

    this.loadSections();

    this.loadProducts();

  }


  // =====================================================
  // LOAD STOCKS
  // =====================================================

  loadStocks(): void {

    this.loading = true;

    this.stockService.getStocks().subscribe({

      next: (data) => {

        this.stocks = data;

        this.loading = false;

      },

      error: (error) => {

        console.error(
          'Error loading stocks:',
          error
        );

        this.errorMessage =
          this.getErrorMessage(
            error,
            'Unable to load stocks.'
          );

        this.loading = false;

      }

    });

  }


  // =====================================================
  // LOAD MOVEMENTS
  // =====================================================

  loadMovements(): void {

    this.movementLoading = true;

    this.stockService.getMovements().subscribe({

      next: (data) => {

        this.movements = data;

        this.movementLoading = false;

      },

      error: (error) => {

        console.error(
          'Error loading movements:',
          error
        );

        this.errorMessage =
          this.getErrorMessage(
            error,
            'Unable to load movement history.'
          );

        this.movementLoading = false;

      }

    });

  }


  // =====================================================
  // LOAD SECTIONS
  // =====================================================

  loadSections(): void {

    this.sectionService.getSections().subscribe({

      next: (data) => {

        this.sections = data.filter(
          section => section.is_active === 1
        );

      },

      error: (error) => {

        console.error(
          'Error loading sections:',
          error
        );

        this.errorMessage =
          this.getErrorMessage(
            error,
            'Unable to load sections.'
          );

      }

    });

  }


  // =====================================================
  // LOAD PRODUCTS
  // =====================================================

  loadProducts(): void {

    this.productService.getProducts().subscribe({

      next: (data) => {

        this.products = data;

      },

      error: (error) => {

        console.error(
          'Error loading products:',
          error
        );

        this.errorMessage =
          this.getErrorMessage(
            error,
            'Unable to load products.'
          );

      }

    });

  }


  // =====================================================
  // INITIALIZE STOCK
  // =====================================================

  openInitializeModal(): void {

    this.clearMessages();

    this.initializeSectionId = null;

    this.initializeProductId = null;

    this.initializeQuantity = null;

    this.showInitializeModal = true;

  }


  closeInitializeModal(): void {

    if (this.initializeLoading) {
      return;
    }

    this.showInitializeModal = false;

  }


  submitInitializeStock(): void {

    this.clearMessages();


    if (
      this.initializeSectionId === null ||
      this.initializeSectionId <= 0
    ) {

      this.errorMessage =
        'Please select a section.';

      return;

    }


    if (
      this.initializeProductId === null ||
      this.initializeProductId <= 0
    ) {

      this.errorMessage =
        'Please select a product.';

      return;

    }


    if (
      this.initializeQuantity === null ||
      this.initializeQuantity < 0
    ) {

      this.errorMessage =
        'Initial quantity cannot be negative.';

      return;

    }


    const existingStock =
      this.stocks.find(

        stock =>
          stock.section_id ===
            this.initializeSectionId &&
          stock.product_id ===
            this.initializeProductId

      );


    if (existingStock) {

      this.errorMessage =
        'Stock already exists for this section and product. Use Alimentation instead.';

      return;

    }


    this.initializeLoading = true;


    this.stockService
      .initializeStock(

        this.initializeSectionId,

        this.initializeProductId,

        this.initializeQuantity

      )
      .subscribe({

        next: () => {

          this.initializeLoading = false;

          this.showInitializeModal = false;

          this.successMessage =
            'Stock initialized successfully.';

          this.loadStocks();

          this.loadMovements();

        },

        error: (error) => {

          console.error(
            'Error initializing stock:',
            error
          );

          this.initializeLoading = false;

          this.errorMessage =
            this.getErrorMessage(
              error,
              'Unable to initialize stock.'
            );

        }

      });

  }


  // =====================================================
  // MOVEMENT
  // =====================================================

  openMovement(

    stock: Stock,

    type:
      | 'ALIMENTATION'
      | 'LIQUIDATION'

  ): void {

    this.clearMessages();

    this.selectedStock = stock;

    this.movementType = type;

    this.movementQuantity = null;

    this.movementReason = '';

    this.showMovementModal = true;

  }


  closeMovement(): void {

    if (this.loading) {
      return;
    }

    this.showMovementModal = false;

    this.selectedStock = null;

  }


  // =====================================================
  // SUBMIT MOVEMENT
  // =====================================================

  submitMovement(): void {

    this.clearMessages();


    if (!this.selectedStock) {

      this.errorMessage =
        'No stock selected.';

      return;

    }


    if (
      this.movementQuantity === null ||
      this.movementQuantity <= 0
    ) {

      this.errorMessage =
        'Quantity must be greater than zero.';

      return;

    }


    if (
      this.movementType === 'LIQUIDATION' &&
      this.movementQuantity >
        this.selectedStock.quantity
    ) {

      this.errorMessage =
        `Insufficient stock. Available quantity: ${this.selectedStock.quantity} ${this.selectedStock.unit}.`;

      return;

    }


    const request: StockMovementRequest = {

      section_id:
        this.selectedStock.section_id,

      product_id:
        this.selectedStock.product_id,

      movement_type:
        this.movementType,

      quantity:
        this.movementQuantity,

      reason:
        this.movementReason.trim()

    };


    this.loading = true;


    this.stockService
      .createMovement(request)
      .subscribe({

        next: () => {

          this.loading = false;

          this.showMovementModal = false;

          this.selectedStock = null;

          this.successMessage =
            this.movementType === 'ALIMENTATION'
              ? 'Stock alimentation recorded successfully.'
              : 'Stock liquidation recorded successfully.';

          this.loadStocks();

          this.loadMovements();

        },

        error: (error) => {

          console.error(
            'Error creating stock movement:',
            error
          );

          this.loading = false;

          this.errorMessage =
            this.getErrorMessage(
              error,
              'Unable to record stock movement.'
            );

        }

      });

  }


  // =====================================================
  // REFRESH
  // =====================================================

  refresh(): void {

    this.clearMessages();

    this.loadStocks();

    this.loadMovements();

  }


  // =====================================================
  // HELPERS
  // =====================================================

  getStockClass(
    quantity: number
  ): string {

    if (quantity <= 0) {
      return 'stock-empty';
    }

    if (quantity < 100) {
      return 'stock-low';
    }

    return 'stock-normal';

  }


  formatDate(
    date: string | null
  ): string {

    if (!date) {
      return '-';
    }

    return new Date(date).toLocaleString();

  }


  getErrorMessage(
    error: any,
    fallback: string
  ): string {

    if (
      error?.error?.message
    ) {

      return error.error.message;

    }

    if (
      typeof error?.error === 'string'
    ) {

      return error.error;

    }

    if (error?.message) {

      return error.message;

    }

    return fallback;

  }


  clearMessages(): void {

    this.errorMessage = '';

    this.successMessage = '';

  }

}