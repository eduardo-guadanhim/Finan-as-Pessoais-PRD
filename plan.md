# Dashboard de Finanças Pessoais - Implementation Plan

## Phase 1: Foundation - Database, State Management, Layout & Navigation ✅
- [x] Create SQLite database schema with transactions and categories tables
- [x] Seed initial categories (Moradia, Vestuário, Alimentação, Transporte, Saúde, Lazer, Salário, Outras Receitas)
- [x] Generate sample transaction data for testing (2023-2025)
- [x] Build main state class with year/month selection, transaction management, and calculation methods
- [x] Implement base layout: header with logo and title, left sidebar (years), second sidebar (months), main content grid
- [x] Add year and month navigation with selection highlighting
- [x] Implement data filtering logic based on selected year/month

---

## Phase 2: Metrics Cards & Core Visualizations ✅
- [x] Implement business logic: calculate monthly balance, monthly expenses, category percentages, annual aggregations
- [x] Create "Saldo do Mês" metric card with sparkline trend chart
- [x] Create "Despesas do Mês" metric card with sparkline chart
- [x] Build "Despesas no Mês" donut/pie chart showing category distribution
- [x] Build "Despesas no Ano" donut/pie chart showing annual category distribution
- [x] Implement "Análise Mensal" grouped bar chart (Salário vs Outras Receitas by month)
- [x] Create "Detalhamento de Despesas" horizontal bar chart by category
- [x] Build 6 gauge charts for "Participação na Base Anual" (Moradia, Subsistência, Transporte, Saúde, Lazer, Vestuário)
- [x] Implement "Receitas e Despesas" area/line chart with timeline
- [x] Apply dark theme styling with specified color palette (#1a1a2e, #16213e, #5865F2, #DA70D6, etc.)

---

## Phase 3: Transaction Management & CRUD Operations ✅
- [x] Create "Nova Transação" button and modal/form
- [x] Build transaction form with fields: date, type (receita/despesa), category dropdown, amount, description
- [x] Implement form validation (required fields, positive amounts, valid dates)
- [x] Add transaction creation functionality that updates database and refreshes dashboard
- [x] Create transaction list view with edit and delete buttons
- [x] Implement edit transaction functionality with pre-filled form
- [x] Implement delete transaction with confirmation
- [x] Add success/error toast notifications for all CRUD operations
- [x] Ensure dashboard auto-updates after any transaction change
- [x] Add responsive design adjustments for mobile/tablet views

---

## UI Verification Phase ✅
- [x] Test dashboard loads correctly with all charts and metrics visible
- [x] Test year/month navigation updates all visualizations properly
- [x] Test "Nova Transação" button opens modal correctly with all form fields
- [x] Test all charts render without errors (sparklines, pie charts, bar charts, gauges, area chart)
- [x] Test data updates dynamically when switching between years and months
- [x] Fixed number formatting issue in expense detail chart (floating point precision errors)
- [x] Verified all metric cards display correct calculations
- [x] Verified pie charts show proper category distribution with legends
- [x] Verified bar charts display properly with correct scales and labels
- [x] Verified transaction form modal opens with all required fields and validation

---

## Phase 4: Credit Card Data Model & Management ✅
- [x] Create CreditCard model (id, name, last_4_digits, brand, limit, color, due_day, closing_day)
- [x] Create CreditCardTransaction model (id, card_id, date, amount, description, category_id, installments, current_installment)
- [x] Add credit card state management (list, selected card, form states)
- [x] Create credit card seeding function with sample cards (Visa, Mastercard, Amex)
- [x] Build credit card list/grid view with card visuals (card design with brand, last 4 digits, holder name)
- [x] Implement "Novo Cartão" button and modal form (name, last 4 digits, brand dropdown, limit, due day, closing day, color picker)
- [x] Add credit card CRUD operations (add, edit, delete with confirmation)
- [x] Create credit card detail view showing card info, current balance, available limit, utilization percentage

---

## Phase 5: Credit Card Transactions & Statements ✅
- [x] Build credit card transaction form (card selector, date, amount, description, category, installments option 1-12x)
- [x] Implement transaction form validation (amount within limit, valid dates, installment logic)
- [x] Create installment payment generation (split amount across N months with tracking)
- [x] Build credit card statement view (monthly transactions grouped by card and billing cycle)
- [x] Add current statement metrics (total spent, minimum payment, full payment, due date countdown)
- [x] Implement statement filtering (current month, previous months, by card)
- [x] Create transaction list for each card with edit/delete functionality
- [x] Add expandable "Ver Fatura" section showing current month's transactions with installment info
- [x] Integrate credit card expenses into main dashboard expense calculations

---

## Phase 6: Credit Card Analytics & Integration ✅
- [x] Test credit card transaction flow end-to-end with screenshots
- [x] Verify dashboard shows updated expenses when credit card transactions are added
- [x] Test installment transactions appear in correct future months
- [x] Verify card utilization calculations update correctly
- [x] Test edit/delete operations on credit card transactions
- [x] Create multi-state UI test: card with transactions, expanded view, transaction modal
- [x] Verify all credit card features work seamlessly with main dashboard navigation

---

## Credit Card UI Verification Phase ✅
- [x] Test credit card list displays all cards with correct information
- [x] Test adding new credit card with all form fields and validation
- [x] Test editing and deleting credit cards
- [x] Test adding credit card transactions with installment options
- [x] Test statement view shows correct billing cycle and totals
- [x] Test transaction edit/delete from expanded card view
- [x] Test integration with main dashboard (expenses include card transactions)
- [x] Verify card stats (balance, available, utilization) calculate correctly

---

## Phase 7: Vehicle Manager - Data Models & CRUD ✅
- [x] Create Vehicle model (id, name, brand, model, year, license_plate, purchase_date, purchase_price, color, vehicle_type, current_odometer)
- [x] Create VehicleExpense model (id, vehicle_id, date, type, amount, description, odometer_reading, category_id)
- [x] Add vehicle expense categories (Combustível, Manutenção, Seguro, IPVA, Lavagem, Estacionamento, Pedágio, Multa)
- [x] Create VehicleState class with vehicle list, selected vehicle, form states
- [x] Build vehicle list/grid view with vehicle cards (icon based on type, name, model, year, license plate, odometer)
- [x] Implement "Novo Veículo" button and modal form (name, brand, model, year, license plate, purchase info, vehicle type dropdown, color picker)
- [x] Add vehicle CRUD operations (add, edit, delete with confirmation)
- [x] Create vehicle seeding function with 3 sample vehicles (Honda Civic 2020, Yamaha XTZ 2019, Toyota Corolla 2021)
- [x] Add "Veículos" navigation item to sidebar with truck icon
- [x] Create /vehicles page route with full layout integration

---

## Phase 8: Vehicle Expenses & Analytics
- [ ] Build vehicle expense form (vehicle selector, date, expense type, amount, description, odometer reading, liters for fuel)
- [ ] Implement expense form validation (positive amounts, valid dates, odometer validation)
- [ ] Create vehicle expense list view (grouped by vehicle, sorted by date)
- [ ] Add expense CRUD operations (add, edit, delete with confirmation alerts)
- [ ] Build vehicle detail view showing: total invested, monthly average cost, last expense date
- [ ] Create vehicle expense charts: monthly cost trend (6 months area chart), expense breakdown by category (pie chart)
- [ ] Implement fuel efficiency tracking (capture liters for fuel expenses)
- [ ] Add expandable vehicle details with "Ver Detalhes" / "Ocultar Detalhes" toggle
- [ ] Create expense timeline with icons based on type (fuel, wrench, shield, etc.)
- [ ] Add expense statistics calculation (total, average, last expense)
- [ ] Format all currency values properly (R$ format with comma/period swap)

---

## Phase 9: Vehicle Integration & Navigation
- [ ] Integrate vehicle expenses into main dashboard "Transporte" category
- [ ] Add vehicle expense quick-add button on vehicles page
- [ ] Create vehicle expense timeline view (chronological list with icons)
- [ ] Build vehicle statistics cards (total spent this month/year, average per vehicle, most expensive vehicle)
- [ ] Add vehicle filter to main dashboard (toggle to show/hide vehicle-related expenses)
- [ ] Implement vehicle expense export functionality (CSV with all vehicle data)

---

## Vehicle UI Verification Phase
- [ ] Test vehicle list displays all vehicles with correct information
- [ ] Test adding new vehicle with all form fields and validation
- [ ] Test editing and deleting vehicles
- [ ] Test adding vehicle expenses with odometer validation
- [ ] Test expense charts render correctly (monthly trend, category breakdown)
- [ ] Test fuel efficiency calculations are accurate
- [ ] Test vehicle detail view shows correct metrics (total cost, cost per km, monthly average)
- [ ] Test integration with main dashboard (vehicle expenses appear in Transporte category)
- [ ] Test navigation between dashboard, credit cards, and vehicles pages
