import {
    Component,
    OnInit,
    ChangeDetectorRef
} from '@angular/core';

import { CommonModule } from '@angular/common';

import {
    UserService,
    User
} from '../../../services/user';

import {
    ClientService,
    Client
} from '../../../services/client';

import {
    VehicleService,
    Vehicle
} from '../../../services/vehicle';

import {
    SectionService,
    Section
} from '../../../services/section';

import {
    ProductService,
    Product
} from '../../../services/product';

import {
    StockService,
    Stock,
    StockMovement
} from '../../../services/stock';

@Component({
    selector: 'app-admin-dashboard',
    standalone: true,
    imports: [
        CommonModule
    ],
    templateUrl: './dashboard.html',
    styleUrl: './dashboard.scss'
})
export class AdminDashboard implements OnInit {

    // =====================================================
    // DATA
    // =====================================================

    users: User[] = [];
    clients: Client[] = [];
    vehicles: Vehicle[] = [];
    sections: Section[] = [];
    products: Product[] = [];
    stocks: Stock[] = [];
    movements: StockMovement[] = [];

    // =====================================================
    // LOADING
    // =====================================================

    loading = true;

    usersLoading = true;
    clientsLoading = true;
    vehiclesLoading = true;
    sectionsLoading = true;
    productsLoading = true;
    stockLoading = true;

    // =====================================================
    // ERROR
    // =====================================================

    errorMessage = '';

    constructor(
        private userService: UserService,
        private clientService: ClientService,
        private vehicleService: VehicleService,
        private sectionService: SectionService,
        private productService: ProductService,
        private stockService: StockService,
        private cdr: ChangeDetectorRef
    ) {}

    // =====================================================
    // INITIALIZATION
    // =====================================================

    ngOnInit(): void {
        this.loadDashboard();
    }

    // =====================================================
    // LOAD DASHBOARD
    // =====================================================

    loadDashboard(): void {
        this.loading = true;
        this.errorMessage = '';

        this.loadUsers();
        this.loadClients();
        this.loadVehicles();
        this.loadSections();
        this.loadProducts();
        this.loadStock();
        this.loadMovements();
    }

    // =====================================================
    // USERS
    // =====================================================

    loadUsers(): void {
        this.usersLoading = true;

        this.userService.getUsers().subscribe({
            next: (data) => {
                this.users = data;
                this.usersLoading = false;
                this.updateGlobalLoading();
                this.cdr.detectChanges();
            },
            error: (error) => {
                console.error('Error loading users:', error);
                this.users = [];
                this.usersLoading = false;
                this.updateGlobalLoading();
                this.cdr.detectChanges();
            }
        });
    }

    // =====================================================
    // CLIENTS
    // =====================================================

    loadClients(): void {
        this.clientsLoading = true;

        this.clientService.getClients().subscribe({
            next: (data) => {
                this.clients = data;
                this.clientsLoading = false;
                this.updateGlobalLoading();
                this.cdr.detectChanges();
            },
            error: (error) => {
                console.error('Error loading clients:', error);
                this.clients = [];
                this.clientsLoading = false;
                this.updateGlobalLoading();
                this.cdr.detectChanges();
            }
        });
    }

    // =====================================================
    // VEHICLES
    // =====================================================

    loadVehicles(): void {
        this.vehiclesLoading = true;

        this.vehicleService.getVehicles().subscribe({
            next: (data) => {
                this.vehicles = data;
                this.vehiclesLoading = false;
                this.updateGlobalLoading();
                this.cdr.detectChanges();
            },
            error: (error) => {
                console.error('Error loading vehicles:', error);
                this.vehicles = [];
                this.vehiclesLoading = false;
                this.updateGlobalLoading();
                this.cdr.detectChanges();
            }
        });
    }

    // =====================================================
    // SECTIONS
    // =====================================================

    loadSections(): void {
        this.sectionsLoading = true;

        this.sectionService.getSections().subscribe({
            next: (data) => {
                this.sections = data;
                this.sectionsLoading = false;
                this.updateGlobalLoading();
                this.cdr.detectChanges();
            },
            error: (error) => {
                console.error('Error loading sections:', error);
                this.sections = [];
                this.sectionsLoading = false;
                this.updateGlobalLoading();
                this.cdr.detectChanges();
            }
        });
    }

    // =====================================================
    // PRODUCTS
    // =====================================================

    loadProducts(): void {
        this.productsLoading = true;

        this.productService.getProducts().subscribe({
            next: (data) => {
                this.products = data;
                this.productsLoading = false;
                this.updateGlobalLoading();
                this.cdr.detectChanges();
            },
            error: (error) => {
                console.error('Error loading products:', error);
                this.products = [];
                this.productsLoading = false;
                this.updateGlobalLoading();
                this.cdr.detectChanges();
            }
        });
    }

    // =====================================================
    // STOCK
    // =====================================================

    loadStock(): void {
        this.stockLoading = true;

        this.stockService.getStocks().subscribe({
            next: (data) => {
                this.stocks = data;
                this.stockLoading = false;
                this.updateGlobalLoading();
                this.cdr.detectChanges();
            },
            error: (error) => {
                console.error('Error loading stock:', error);
                this.stocks = [];
                this.stockLoading = false;
                this.updateGlobalLoading();
                this.cdr.detectChanges();
            }
        });
    }

    // =====================================================
    // STOCK MOVEMENTS
    // =====================================================

    loadMovements(): void {
        this.stockService.getMovements().subscribe({
            next: (data) => {
                this.movements = data;
                this.cdr.detectChanges();
            },
            error: (error) => {
                console.error('Error loading stock movements:', error);
                this.movements = [];
                this.cdr.detectChanges();
            }
        });
    }

    // =====================================================
    // GLOBAL LOADING
    // =====================================================

    updateGlobalLoading(): void {
        this.loading =
            this.usersLoading ||
            this.clientsLoading ||
            this.vehiclesLoading ||
            this.sectionsLoading ||
            this.productsLoading ||
            this.stockLoading;
    }

    // =====================================================
    // USER STATISTICS
    // =====================================================

    get totalUsers(): number {
        return this.users.length;
    }

    get activeUsers(): number {
        return this.users.filter(
            user => user.is_active === 1
        ).length;
    }

    get inactiveUsers(): number {
        return this.users.filter(
            user => user.is_active !== 1
        ).length;
    }

    // =====================================================
    // CLIENT STATISTICS
    // =====================================================

    get totalClients(): number {
        return this.clients.length;
    }

    // =====================================================
    // VEHICLE STATISTICS
    // =====================================================

    get totalVehicles(): number {
        return this.vehicles.length;
    }

    // =====================================================
    // SECTION STATISTICS
    // =====================================================

    get totalSections(): number {
        return this.sections.length;
    }

    get activeSections(): number {
        return this.sections.filter(
            section => section.is_active === 1
        ).length;
    }

    get inactiveSections(): number {
        return this.sections.filter(
            section => section.is_active !== 1
        ).length;
    }

    // =====================================================
    // PRODUCT STATISTICS
    // =====================================================

    get totalProducts(): number {
        return this.products.length;
    }

    // =====================================================
    // STOCK STATISTICS
    // =====================================================

    get totalStockQuantity(): number {
        return this.stocks.reduce(
            (total, stock) => total + Number(stock.quantity || 0), 0
        );
    }

    get stockItemCount(): number {
        return this.stocks.length;
    }

    get lowStockItems(): Stock[] {
        return this.stocks
            .filter(stock => Number(stock.quantity) < 1000)
            .sort((a, b) => Number(a.quantity) - Number(b.quantity))
            .slice(0, 5);
    }

    // =====================================================
    // RECENT MOVEMENTS
    // =====================================================

    get recentMovements(): StockMovement[] {
        return [...this.movements]
            .sort((a, b) => {
                const dateA = new Date(a.created_at || 0).getTime();
                const dateB = new Date(b.created_at || 0).getTime();
                return dateB - dateA;
            })
            .slice(0, 5);
    }

    // =====================================================
    // MOVEMENT LABEL
    // =====================================================

    getMovementLabel(type: string): string {
        switch (type) {
            case 'ALIMENTATION':
                return 'Stock supply';
            case 'LIQUIDATION':
                return 'Stock withdrawal';
            default:
                return type;
        }
    }

    // =====================================================
    // MOVEMENT CLASS
    // =====================================================

    getMovementClass(type: string): string {
        switch (type) {
            case 'ALIMENTATION':
                return 'movement-in';
            case 'LIQUIDATION':
                return 'movement-out';
            default:
                return '';
        }
    }

    // =====================================================
    // REFRESH
    // =====================================================

    refreshDashboard(): void {
        this.loadDashboard();
    }
}