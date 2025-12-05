import reflex as rx
from app.models import Vehicle, VehicleExpense
import logging
import random
from datetime import datetime, timedelta


class VehicleState(rx.State):
    """State for vehicle management."""

    vehicles: list[Vehicle] = []
    vehicle_expenses: list[VehicleExpense] = []
    is_form_open: bool = False
    form_mode: str = "add"
    editing_vehicle_id: int = 0
    form_name: str = ""
    form_brand: str = ""
    form_model: str = ""
    form_year: str = ""
    form_license_plate: str = ""
    form_purchase_date: str = ""
    form_purchase_price: str = ""
    form_vehicle_type: str = "Carro"
    form_color: str = "#5865F2"
    form_current_odometer: str = ""
    is_delete_alert_open: bool = False
    deleting_vehicle_id: int = 0
    vehicle_expense_categories: list[str] = [
        "Combustível",
        "Manutenção",
        "Seguro",
        "IPVA",
        "Lavagem",
        "Estacionamento",
        "Pedágio",
        "Multa",
    ]
    is_expense_form_open: bool = False
    expense_form_mode: str = "add"
    editing_expense_id: int = 0
    expense_form_vehicle_id: int = 0
    expense_form_date: str = ""
    expense_form_type: str = "Combustível"
    expense_form_amount: str = ""
    expense_form_description: str = ""
    expense_form_odometer: str = ""
    expense_form_liters: str = ""
    is_expense_delete_alert_open: bool = False
    deleting_expense_id: int = 0
    expanded_vehicle_id: int = -1

    @rx.var
    def total_patrimony(self) -> str:
        """Calculate total value of all vehicles."""
        total = sum([v.purchase_price for v in self.vehicles])
        return f"R$ {total:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

    @rx.var
    def vehicle_count(self) -> int:
        """Count of vehicles."""
        return len(self.vehicles)

    @rx.var
    def vehicle_stats(self) -> dict[int, dict]:
        """Calculate statistics for each vehicle."""
        stats = {}
        today = datetime.now()
        for v in self.vehicles:
            v_id = v.id
            expenses = [e for e in self.vehicle_expenses if e.vehicle_id == v_id]
            total_expenses = sum((e.amount for e in expenses))
            total_invested = v.purchase_price + total_expenses
            fuel_expenses = [e for e in expenses if e.expense_type == "Combustível"]
            total_liters = sum((e.liters for e in fuel_expenses))
            total_fuel_cost = sum((e.amount for e in fuel_expenses))
            km_per_liter = 0.0
            cost_per_km = 0.0
            if expenses:
                expense_odometers = [
                    e.odometer_reading for e in expenses if e.odometer_reading > 0
                ]
                if expense_odometers:
                    max_odo = max(expense_odometers + [v.current_odometer])
                    min_odo = min(expense_odometers + [v.current_odometer])
                    distance = max_odo - min(expense_odometers)
                    if distance > 0 and total_liters > 0:
                        km_per_liter = distance / total_liters
            avg_monthly_cost = 0.0
            if expenses:
                dates = [datetime.strptime(e.date, "%Y-%m-%d") for e in expenses]
                if dates:
                    min_date = min(dates)
                    months_diff = (
                        (today.year - min_date.year) * 12
                        + today.month
                        - min_date.month
                        + 1
                    )
                    avg_monthly_cost = total_expenses / max(1, months_diff)
            last_expense_date = max([e.date for e in expenses], default="-")
            stats[v_id] = {
                "total_expenses": total_expenses,
                "total_invested": total_invested,
                "avg_monthly_cost": avg_monthly_cost,
                "km_per_liter": round(km_per_liter, 1),
                "last_expense_date": last_expense_date,
                "formatted_total_expenses": f"R$ {total_expenses:,.2f}".replace(
                    ",", "X"
                )
                .replace(".", ",")
                .replace("X", "."),
                "formatted_total_invested": f"R$ {total_invested:,.2f}".replace(
                    ",", "X"
                )
                .replace(".", ",")
                .replace("X", "."),
                "formatted_avg_monthly": f"R$ {avg_monthly_cost:,.2f}".replace(",", "X")
                .replace(".", ",")
                .replace("X", "."),
            }
        return stats

    @rx.var
    def vehicle_expenses_grouped(self) -> dict[int, list[dict]]:
        """Group expenses by vehicle and sort by date."""
        grouped = {}
        for v in self.vehicles:
            v_expenses = [e for e in self.vehicle_expenses if e.vehicle_id == v.id]
            v_expenses.sort(key=lambda x: x.date, reverse=True)
            formatted_list = []
            for e in v_expenses:
                formatted_amount = (
                    f"R$ {e.amount:,.2f}".replace(",", "X")
                    .replace(".", ",")
                    .replace("X", ".")
                )
                formatted_list.append(
                    {
                        "id": e.id,
                        "vehicle_id": e.vehicle_id,
                        "date": e.date,
                        "expense_type": e.expense_type,
                        "amount": e.amount,
                        "formatted_amount": formatted_amount,
                        "description": e.description,
                        "odometer_reading": e.odometer_reading,
                        "liters": e.liters,
                    }
                )
            grouped[v.id] = formatted_list
        return grouped

    @rx.var
    def vehicle_charts_data(self) -> dict[int, dict]:
        """Prepare data for charts."""
        charts = {}
        today = datetime.now()
        for v in self.vehicles:
            v_id = v.id
            expenses = [e for e in self.vehicle_expenses if e.vehicle_id == v_id]
            by_category = {}
            for e in expenses:
                if e.expense_type not in by_category:
                    by_category[e.expense_type] = 0
                by_category[e.expense_type] += e.amount
            pie_data = []
            colors = [
                "#5865F2",
                "#DA70D6",
                "#2ECC71",
                "#FF6B6B",
                "#FFD700",
                "#1A535C",
                "#4ECDC4",
                "#F7FFF7",
            ]
            for i, (cat, amount) in enumerate(by_category.items()):
                pie_data.append(
                    {"name": cat, "value": amount, "fill": colors[i % len(colors)]}
                )
            trend_data = []
            for i in range(5, -1, -1):
                target_date = today - timedelta(days=i * 30)
                month_str = f"{target_date.year}-{target_date.month:02d}"
                month_name = [
                    "Jan",
                    "Fev",
                    "Mar",
                    "Abr",
                    "Mai",
                    "Jun",
                    "Jul",
                    "Ago",
                    "Set",
                    "Out",
                    "Nov",
                    "Dez",
                ][target_date.month - 1]
                total = sum(
                    (e.amount for e in expenses if e.date.startswith(month_str))
                )
                trend_data.append({"name": month_name, "value": total})
            charts[v_id] = {"pie": pie_data, "trend": trend_data}
        return charts

    @rx.event
    def toggle_vehicle_details(self, v_id: int):
        if self.expanded_vehicle_id == v_id:
            self.expanded_vehicle_id = -1
        else:
            self.expanded_vehicle_id = v_id

    @rx.event
    def open_expense_modal(self, vehicle_id: int):
        self.expense_form_mode = "add"
        self.expense_form_vehicle_id = vehicle_id
        self.expense_form_date = datetime.now().strftime("%Y-%m-%d")
        self.expense_form_type = "Combustível"
        self.expense_form_amount = ""
        self.expense_form_description = ""
        self.expense_form_odometer = ""
        self.expense_form_liters = ""
        self.is_expense_form_open = True

    @rx.event
    def open_edit_expense_modal(self, expense: dict):
        self.expense_form_mode = "edit"
        self.editing_expense_id = expense["id"]
        self.expense_form_vehicle_id = expense["vehicle_id"]
        self.expense_form_date = expense["date"]
        self.expense_form_type = expense["expense_type"]
        self.expense_form_amount = str(expense["amount"])
        self.expense_form_description = expense["description"]
        self.expense_form_odometer = str(expense["odometer_reading"])
        self.expense_form_liters = str(expense.get("liters", "0"))
        self.is_expense_form_open = True

    @rx.event
    def close_expense_modal(self):
        self.is_expense_form_open = False

    @rx.event
    def set_expense_form_type(self, val: str):
        self.expense_form_type = val

    @rx.event
    def handle_expense_submit(self, form_data: dict):
        try:
            amount = float(form_data.get("amount", 0))
            date = form_data.get("date")
            desc = form_data.get("description", "")
            exp_type = self.expense_form_type
            odometer = float(form_data.get("odometer", 0))
            liters = (
                float(form_data.get("liters", 0)) if form_data.get("liters") else 0.0
            )
            if amount <= 0:
                return rx.toast.error("O valor deve ser maior que zero.")
            if odometer < 0:
                return rx.toast.error("Odômetro inválido.")
            vehicle = next(
                (v for v in self.vehicles if v.id == self.expense_form_vehicle_id), None
            )
            if (
                vehicle
                and odometer < vehicle.current_odometer
                and (self.expense_form_mode == "add")
            ):
                pass
            if self.expense_form_mode == "add":
                new_id = max([e.id for e in self.vehicle_expenses], default=0) + 1
                new_exp = VehicleExpense(
                    id=new_id,
                    vehicle_id=self.expense_form_vehicle_id,
                    date=date,
                    expense_type=exp_type,
                    amount=amount,
                    description=desc,
                    odometer_reading=odometer,
                    liters=liters,
                )
                self.vehicle_expenses.append(new_exp)
                if vehicle and odometer > vehicle.current_odometer:
                    idx = self.vehicles.index(vehicle)
                    updated_v = vehicle.model_copy(
                        update={"current_odometer": odometer}
                    )
                    self.vehicles[idx] = updated_v
                self.is_expense_form_open = False
                return rx.toast.success("Despesa adicionada!")
            elif self.expense_form_mode == "edit":
                for i, e in enumerate(self.vehicle_expenses):
                    if e.id == self.editing_expense_id:
                        self.vehicle_expenses[i] = VehicleExpense(
                            id=self.editing_expense_id,
                            vehicle_id=self.expense_form_vehicle_id,
                            date=date,
                            expense_type=exp_type,
                            amount=amount,
                            description=desc,
                            odometer_reading=odometer,
                            liters=liters,
                        )
                        break
                self.is_expense_form_open = False
                return rx.toast.success("Despesa atualizada!")
        except ValueError as e:
            logging.exception(f"Error in vehicle expense numeric data: {e}")
            return rx.toast.error("Verifique os valores numéricos.")

    @rx.event
    def open_delete_expense_alert(self, exp_id: int):
        self.deleting_expense_id = exp_id
        self.is_expense_delete_alert_open = True

    @rx.event
    def confirm_delete_expense(self):
        self.vehicle_expenses = [
            e for e in self.vehicle_expenses if e.id != self.deleting_expense_id
        ]
        self.is_expense_delete_alert_open = False
        return rx.toast.success("Despesa excluída!")

    @rx.event
    def open_add_modal(self):
        """Open modal to add a new vehicle."""
        self.form_mode = "add"
        self.form_name = ""
        self.form_brand = ""
        self.form_model = ""
        self.form_year = ""
        self.form_license_plate = ""
        self.form_purchase_date = datetime.now().strftime("%Y-%m-%d")
        self.form_purchase_price = ""
        self.form_vehicle_type = "Carro"
        self.form_color = "#5865F2"
        self.form_current_odometer = ""
        self.is_form_open = True

    @rx.event
    def open_edit_modal(self, vehicle: Vehicle):
        """Open modal to edit a vehicle."""
        self.form_mode = "edit"
        self.editing_vehicle_id = vehicle.id
        self.form_name = vehicle.name
        self.form_brand = vehicle.brand
        self.form_model = vehicle.model
        self.form_year = str(vehicle.year)
        self.form_license_plate = vehicle.license_plate
        self.form_purchase_date = vehicle.purchase_date
        self.form_purchase_price = str(vehicle.purchase_price)
        self.form_vehicle_type = vehicle.vehicle_type
        self.form_color = vehicle.color
        self.form_current_odometer = str(vehicle.current_odometer)
        self.is_form_open = True

    @rx.event
    def close_modal(self):
        self.is_form_open = False

    @rx.event
    def set_form_color(self, color: str):
        self.form_color = color

    @rx.event
    def set_form_vehicle_type(self, type_val: str):
        self.form_vehicle_type = type_val

    @rx.event
    def handle_submit(self, form_data: dict):
        """Handle vehicle form submission."""
        try:
            name = form_data.get("name", "")
            brand = form_data.get("brand", "")
            model = form_data.get("model", "")
            year_str = form_data.get("year", "")
            license_plate = form_data.get("license_plate", "")
            purchase_date = form_data.get("purchase_date", "")
            purchase_price_str = form_data.get("purchase_price", "")
            current_odometer_str = form_data.get("current_odometer", "")
            if not all(
                [
                    name,
                    brand,
                    model,
                    year_str,
                    license_plate,
                    purchase_date,
                    purchase_price_str,
                    current_odometer_str,
                ]
            ):
                return rx.toast.error("Preencha todos os campos obrigatórios.")
            year = int(year_str)
            purchase_price = float(purchase_price_str)
            current_odometer = float(current_odometer_str)
            if not 1900 <= year <= 2025:
                return rx.toast.error("O ano deve ser entre 1900 e 2025.")
            if purchase_price < 0 or current_odometer < 0:
                return rx.toast.error("Valores numéricos devem ser positivos.")
            if self.form_mode == "add":
                new_id = max([v.id for v in self.vehicles], default=0) + 1
                new_vehicle = Vehicle(
                    id=new_id,
                    name=name,
                    brand=brand,
                    model=model,
                    year=year,
                    license_plate=license_plate,
                    purchase_date=purchase_date,
                    purchase_price=purchase_price,
                    color=self.form_color,
                    vehicle_type=self.form_vehicle_type,
                    current_odometer=current_odometer,
                )
                self.vehicles.append(new_vehicle)
                self.is_form_open = False
                return rx.toast.success("Veículo adicionado com sucesso!")
            elif self.form_mode == "edit":
                for i, v in enumerate(self.vehicles):
                    if v.id == self.editing_vehicle_id:
                        self.vehicles[i] = Vehicle(
                            id=self.editing_vehicle_id,
                            name=name,
                            brand=brand,
                            model=model,
                            year=year,
                            license_plate=license_plate,
                            purchase_date=purchase_date,
                            purchase_price=purchase_price,
                            color=self.form_color,
                            vehicle_type=self.form_vehicle_type,
                            current_odometer=current_odometer,
                        )
                        break
                self.is_form_open = False
                return rx.toast.success("Veículo atualizado com sucesso!")
        except ValueError as e:
            logging.exception(f"Error in vehicle numeric data: {e}")
            return rx.toast.error("Verifique os dados numéricos.")
        except Exception as e:
            logging.exception(f"Error submitting vehicle: {e}")
            return rx.toast.error("Erro ao salvar veículo.")

    @rx.event
    def open_delete_alert(self, vehicle_id: int):
        self.deleting_vehicle_id = vehicle_id
        self.is_delete_alert_open = True

    @rx.event
    def confirm_delete(self):
        self.vehicles = [v for v in self.vehicles if v.id != self.deleting_vehicle_id]
        self.vehicle_expenses = [
            e for e in self.vehicle_expenses if e.vehicle_id != self.deleting_vehicle_id
        ]
        self.is_delete_alert_open = False
        return rx.toast.success("Veículo removido com sucesso!")

    @rx.event(background=True)
    async def on_load(self):
        """Initialize with seed data if empty."""
        async with self:
            cleaned_vehicles = []
            for v in self.vehicles:
                if isinstance(v, dict):
                    cleaned_vehicles.append(Vehicle(**v))
                else:
                    cleaned_vehicles.append(v)
            self.vehicles = cleaned_vehicles
            cleaned_expenses = []
            for e in self.vehicle_expenses:
                if isinstance(e, dict):
                    cleaned_expenses.append(VehicleExpense(**e))
                else:
                    cleaned_expenses.append(e)
            self.vehicle_expenses = cleaned_expenses
            if not self.vehicles:
                self.vehicles = [
                    Vehicle(
                        id=1,
                        name="Meu Carro",
                        brand="Honda",
                        model="Civic Touring",
                        year=2020,
                        license_plate="ABC-1234",
                        purchase_date="2020-05-15",
                        purchase_price=135000.0,
                        color="#E74C3C",
                        vehicle_type="Carro",
                        current_odometer=45000.0,
                    ),
                    Vehicle(
                        id=2,
                        name="Moto Trabalho",
                        brand="Yamaha",
                        model="XTZ 250 Lander",
                        year=2019,
                        license_plate="XYZ-9876",
                        purchase_date="2019-11-20",
                        purchase_price=22000.0,
                        color="#3498DB",
                        vehicle_type="Moto",
                        current_odometer=32500.0,
                    ),
                    Vehicle(
                        id=3,
                        name="Carro Família",
                        brand="Toyota",
                        model="Corolla Hybrid",
                        year=2021,
                        license_plate="DEF-5678",
                        purchase_date="2021-08-10",
                        purchase_price=165000.0,
                        color="#2ECC71",
                        vehicle_type="Carro",
                        current_odometer=28000.0,
                    ),
                ]
            if not self.vehicle_expenses:
                expenses_data = []
                exp_id = 1
                today_year = datetime.now().year
                for v in self.vehicles:
                    for _ in range(5):
                        cat_name = random.choice(self.vehicle_expense_categories)
                        month = random.randint(1, 12)
                        day = random.randint(1, 28)
                        amount = random.uniform(50, 500)
                        if cat_name == "Seguro":
                            amount = random.uniform(2000, 5000)
                        elif cat_name == "IPVA":
                            amount = v.purchase_price * 0.04
                        expenses_data.append(
                            VehicleExpense(
                                id=exp_id,
                                vehicle_id=v.id,
                                date=f"{today_year}-{month:02d}-{day:02d}",
                                expense_type=cat_name,
                                amount=round(amount, 2),
                                description=f"{cat_name} - {v.model}",
                                odometer_reading=v.current_odometer
                                - random.uniform(100, 1000),
                                category_id=0,
                            )
                        )
                        exp_id += 1
                self.vehicle_expenses = expenses_data