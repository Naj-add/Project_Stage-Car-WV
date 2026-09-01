import {
  Component,
  OnInit,
  ChangeDetectorRef
} from '@angular/core';

import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';

import {
  SectionService,
  Section,
  SectionConfiguration
} from '../../../services/section';

import {
  ProductService,
  Product
} from '../../../services/product';


@Component({
  selector: 'app-sections',
  standalone: true,

  imports: [
    CommonModule,
    FormsModule
  ],

  templateUrl: './sections.html',

  styleUrl: './sections.scss'
})


export class Sections implements OnInit {


  // =====================================================
  // DATA
  // =====================================================

  sections: Section[] = [];

  // All products
  products: Product[] = [];

  // Products assigned to selected section
  sectionProducts: Product[] = [];

  configurations:
    SectionConfiguration[] = [];

  selectedSection:
    Section | null = null;


  // =====================================================
  // FORMS VISIBILITY
  // =====================================================

  showSectionForm = false;

  showConfigurationForm = false;


  // =====================================================
  // PRODUCT SELECTION
  // =====================================================

  selectedProductId:
    number | null = null;


  // =====================================================
  // EDITING
  // =====================================================

  editingSectionId:
    number | null = null;


  // =====================================================
  // SECTION FORM
  // =====================================================

  sectionForm = {

    code: '',

    name: '',

    description: ''

  };


  // =====================================================
  // CONFIGURATION FORM
  // =====================================================

  configurationForm = {

    configuration_type: '',

    configuration_name: '',

    quantity: 1,

    is_required: 1,

    details: ''

  };


  // =====================================================
  // CONSTRUCTOR
  // =====================================================

  constructor(

    private sectionService: SectionService,

    private productService: ProductService,

    private cdr: ChangeDetectorRef

  ) {}


  // =====================================================
  // INIT
  // =====================================================

  ngOnInit(): void {

    this.loadSections();

    this.loadProducts();

  }


  // =====================================================
  // LOAD SECTIONS
  // =====================================================

  loadSections(): void {

    this.sectionService
      .getSections()
      .subscribe({

        next: (data) => {

          this.sections = data;

          this.cdr.detectChanges();

        },

        error: (error) => {

          console.error(
            'Error loading sections:',
            error
          );

        }

      });

  }


  // =====================================================
  // LOAD ALL PRODUCTS
  // =====================================================

  loadProducts(): void {

    this.productService
      .getProducts()
      .subscribe({

        next: (data) => {

          this.products = data;

          this.cdr.detectChanges();

        },

        error: (error) => {

          console.error(
            'Error loading products:',
            error
          );

        }

      });

  }


  // =====================================================
  // SELECT SECTION
  // =====================================================

  selectSection(
    section: Section
  ): void {

    this.selectedSection = section;

    // Reset product selection
    this.selectedProductId = null;

    // Load products of this section
    this.loadSectionProducts(
      section.section_id
    );

    // Load configurations
    this.loadConfigurations(
      section.section_id
    );

    this.cdr.detectChanges();

  }


  // =====================================================
  // LOAD PRODUCTS OF SELECTED SECTION
  // =====================================================

  loadSectionProducts(
    sectionId: number
  ): void {

    this.sectionService
      .getSectionProducts(sectionId)
      .subscribe({

        next: (data) => {

          this.sectionProducts = data;

          this.cdr.detectChanges();

        },

        error: (error) => {

          console.error(
            'Error loading section products:',
            error
          );

          this.sectionProducts = [];

        }

      });

  }


  // =====================================================
  // PRODUCTS AVAILABLE FOR ASSIGNMENT
  // =====================================================

  getAvailableProducts(): Product[] {

    const assignedIds =
      this.sectionProducts.map(
        product => product.product_id
      );

    return this.products.filter(
      product =>
        !assignedIds.includes(
          product.product_id
        )
    );

  }


  // =====================================================
  // ASSIGN PRODUCT
  // =====================================================

  assignProduct(): void {

    if (!this.selectedSection) {

      return;

    }

    if (this.selectedProductId === null) {

      alert(
        'Please select a product.'
      );

      return;

    }


    this.sectionService
      .assignProduct(

        this.selectedSection.section_id,

        this.selectedProductId

      )
      .subscribe({

        next: () => {

          // Reset dropdown
          this.selectedProductId = null;

          // Reload products of section
          this.loadSectionProducts(
            this.selectedSection!.section_id
          );

          this.cdr.detectChanges();

        },

        error: (error) => {

          alert(
            error.error?.message ||
            'Error assigning product.'
          );

        }

      });

  }


  // =====================================================
  // REMOVE PRODUCT
  // =====================================================

  removeProduct(
    product: Product
  ): void {

    if (!this.selectedSection) {

      return;

    }


    if (
      !confirm(
        `Remove "${product.name}" from this section?`
      )
    ) {

      return;

    }


    this.sectionService
      .removeProduct(

        this.selectedSection.section_id,

        product.product_id

      )
      .subscribe({

        next: () => {

          this.loadSectionProducts(
            this.selectedSection!.section_id
          );

          this.cdr.detectChanges();

        },

        error: (error) => {

          alert(
            error.error?.message ||
            'Error removing product.'
          );

        }

      });

  }


  // =====================================================
  // LOAD CONFIGURATIONS
  // =====================================================

  loadConfigurations(
    sectionId: number
  ): void {

    this.sectionService
      .getConfigurations(sectionId)
      .subscribe({

        next: (data) => {

          this.configurations = data;

          this.cdr.detectChanges();

        },

        error: (error) => {

          console.error(
            'Error loading configurations:',
            error
          );

        }

      });

  }


  // =====================================================
  // CREATE SECTION FORM
  // =====================================================

  openCreateSection(): void {

    this.editingSectionId = null;

    this.sectionForm = {

      code: '',

      name: '',

      description: ''

    };

    this.showSectionForm = true;

    this.cdr.detectChanges();

  }


  // =====================================================
  // EDIT SECTION
  // =====================================================

  openEditSection(
    section: Section
  ): void {

    this.editingSectionId =
      section.section_id;

    this.sectionForm = {

      code: section.code,

      name: section.name,

      description:
        section.description ?? ''

    };

    this.showSectionForm = true;

    this.cdr.detectChanges();

  }


  // =====================================================
  // CANCEL SECTION FORM
  // =====================================================

  cancelSectionForm(): void {

    this.showSectionForm = false;

    this.cdr.detectChanges();

  }


  // =====================================================
  // SAVE SECTION
  // =====================================================

  saveSection(): void {

    if (
      !this.sectionForm.code ||
      !this.sectionForm.name
    ) {

      alert(
        'Code and name are required.'
      );

      return;

    }


    if (
      this.editingSectionId === null
    ) {

      this.sectionService
        .createSection(
          this.sectionForm
        )
        .subscribe({

          next: () => {

            this.showSectionForm = false;

            this.loadSections();

            this.cdr.detectChanges();

          },

          error: (error) => {

            alert(
              error.error?.message ||
              'Error creating section.'
            );

          }

        });

    }

    else {

      this.sectionService
        .updateSection(

          this.editingSectionId,

          this.sectionForm

        )
        .subscribe({

          next: () => {

            this.showSectionForm = false;

            this.loadSections();

            this.cdr.detectChanges();

          },

          error: (error) => {

            alert(
              error.error?.message ||
              'Error updating section.'
            );

          }

        });

    }

  }


  // =====================================================
  // DELETE SECTION
  // =====================================================

  deleteSection(
    section: Section
  ): void {

    if (
      !confirm(
        `Delete section "${section.name}"?`
      )
    ) {

      return;

    }


    this.sectionService
      .deleteSection(
        section.section_id
      )
      .subscribe({

        next: () => {

          if (
            this.selectedSection?.section_id ===
            section.section_id
          ) {

            this.selectedSection = null;

            this.sectionProducts = [];

            this.configurations = [];

          }


          this.loadSections();

          this.cdr.detectChanges();

        },

        error: (error) => {

          alert(
            error.error?.message ||
            'Error deleting section.'
          );

        }

      });

  }


  // =====================================================
  // CONFIGURATION FORM
  // =====================================================

  openConfigurationForm(): void {

    if (!this.selectedSection) {

      alert(
        'Select a section first.'
      );

      return;

    }


    this.configurationForm = {

      configuration_type: '',

      configuration_name: '',

      quantity: 1,

      is_required: 1,

      details: ''

    };


    this.showConfigurationForm = true;

    this.cdr.detectChanges();

  }


  // =====================================================
  // CANCEL CONFIGURATION
  // =====================================================

  cancelConfigurationForm(): void {

    this.showConfigurationForm = false;

    this.cdr.detectChanges();

  }


  // =====================================================
  // SAVE CONFIGURATION
  // =====================================================

  saveConfiguration(): void {

    if (!this.selectedSection) {

      return;

    }


    if (
      !this.configurationForm.configuration_type ||
      !this.configurationForm.configuration_name
    ) {

      alert(
        'Configuration type and name are required.'
      );

      return;

    }


    this.sectionService
      .createConfiguration(

        this.selectedSection.section_id,

        this.configurationForm

      )
      .subscribe({

        next: () => {

          this.showConfigurationForm = false;

          this.loadConfigurations(
            this.selectedSection!.section_id
          );

          this.cdr.detectChanges();

        },

        error: (error) => {

          alert(
            error.error?.message ||
            'Error creating configuration.'
          );

        }

      });

  }


  // =====================================================
  // DELETE CONFIGURATION
  // =====================================================

  deleteConfiguration(
    configuration: SectionConfiguration
  ): void {

    if (
      !confirm(
        `Delete "${configuration.configuration_name}"?`
      )
    ) {

      return;

    }


    this.sectionService
      .deleteConfiguration(
        configuration.configuration_id
      )
      .subscribe({

        next: () => {

          if (this.selectedSection) {

            this.loadConfigurations(
              this.selectedSection.section_id
            );

          }

          this.cdr.detectChanges();

        },

        error: (error) => {

          alert(
            error.error?.message ||
            'Error deleting configuration.'
          );

        }

      });

  }

}