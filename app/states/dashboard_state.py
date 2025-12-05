import reflex as rx
import random
from datetime import datetime, timedelta
from app.models import Category, Transaction
import asyncio
import logging


class DashboardState(rx.State):
    """Main state for the dashboard."""

    selected_year: int = 2024
    selected_month: int = 1
    years: list[int] = [2023, 2024, 2025]
    months: list[dict[str, str | int]] = [
        {"id": 1, "name": "Janeiro", "short": "Jan"},
        {"id": 2, "name": "Fevereiro", "short": "Fev"},
        {"id": 3, "name": "Março", "short": "Mar"},
        {"id": 4, "name": "Abril", "short": "Abr"},
        {"id": 5, "name": "Maio", "short": "Mai"},
        {"id": 6, "name": "Junho", "short": "Jun"},
        {"id": 7, "name": "Julho", "short": "Jul"},
        {"id": 8, "name": "Agosto", "short": "Ago"},
        {"id": 9, "name": "Setembro", "short": "Set"},
        {"id": 10, "name": "Outubro", "short": "Out"},
        {"id": 11, "name": "Novembro", "short": "Nov"},
        {"id": 12, "name": "Dezembro", "short": "Dez"},
    ]
    categories: list[Category] = []
    current_year_transactions: list[Transaction] = []
    all_transactions: list[Transaction] = []
    is_loading: bool = False

    @rx.event
    def get_month_name(self, month_id: int) -> str:
        for month in self.months:
            if month["id"] == month_id:
                return month["name"]
        return ""

    is_form_open: bool = False
    form_mode: str = "add"
    editing_transaction_id: int = 0
    form_date: str = ""
    form_type: str = "expense"
    form_category_id: str = ""
    form_amount: str = ""
    form_description: str = ""
    is_delete_alert_open: bool = False
    deleting_transaction_id: int = 0

    @rx.var
    def filtered_transactions(self) -> list[Transaction]:
        """Filter transactions by the selected month."""
        month_str = f"{self.selected_month:02d}"
        return [
            t
            for t in self.current_year_transactions
            if t.date.split("-")[1] == month_str
        ]

    @rx.var
    def filtered_transactions_enriched(self) -> list[dict]:
        """Filter transactions by month and include category names for display."""
        month_str = f"{self.selected_month:02d}"
        cat_map = {c.id: c.name for c in self.categories}
        res = []
        sorted_txs = sorted(
            self.current_year_transactions, key=lambda t: t.date, reverse=True
        )
        for t in sorted_txs:
            if t.date.split("-")[1] == month_str:
                res.append(
                    {
                        "id": t.id,
                        "date": t.date,
                        "type": t.type,
                        "category_id": t.category_id,
                        "amount": t.amount,
                        "description": t.description,
                        "category_name": cat_map.get(t.category_id, "Desconhecido"),
                    }
                )
        return res

    @rx.var
    def form_category_options(self) -> list[Category]:
        """Get categories valid for the current form type."""
        return [c for c in self.categories if c.type == self.form_type]

    @rx.event
    def open_add_transaction_modal(self):
        """Open the modal to add a new transaction."""
        today = datetime.now().strftime("%Y-%m-%d")
        self.form_mode = "add"
        self.form_date = today
        self.form_type = "expense"
        self.form_category_id = ""
        self.form_amount = ""
        self.form_description = ""
        self.is_form_open = True

    @rx.event
    def open_edit_transaction_modal(self, transaction: dict):
        """Open the modal to edit an existing transaction."""
        self.form_mode = "edit"
        self.editing_transaction_id = transaction["id"]
        self.form_date = transaction["date"]
        self.form_type = transaction["type"]
        self.form_category_id = str(transaction["category_id"])
        self.form_amount = str(transaction["amount"])
        self.form_description = transaction["description"]
        self.is_form_open = True

    @rx.event
    def close_transaction_modal(self):
        """Close the transaction modal."""
        self.is_form_open = False

    @rx.event
    def set_form_type(self, type_val: str):
        """Set the form type and reset category selection."""
        self.form_type = type_val
        self.form_category_id = ""

    @rx.event
    def handle_transaction_submit(self, form_data: dict):
        """Handle the form submission for adding or editing."""
        if (
            not form_data.get("date")
            or not form_data.get("amount")
            or (not form_data.get("category_id"))
        ):
            return rx.toast.error("Por favor, preencha todos os campos obrigatórios")
        try:
            amount = float(form_data["amount"])
            if amount <= 0:
                return rx.toast.error("O valor deve ser maior que zero")
        except ValueError as e:
            logging.exception(f"Error: {e}")
            return rx.toast.error("Valor inválido")
        category_id = int(form_data["category_id"])
        description = form_data.get("description", "")
        date = form_data["date"]
        type_val = self.form_type
        if self.form_mode == "add":
            new_id = max([t.id for t in self.all_transactions], default=0) + 1
            new_tx = Transaction(
                id=new_id,
                date=date,
                amount=amount,
                description=description,
                category_id=category_id,
                type=type_val,
            )
            self.all_transactions.append(new_tx)
            self._refresh_current_year_transactions()
            self.is_form_open = False
            return rx.toast.success("Transação adicionada com sucesso!")
        elif self.form_mode == "edit":
            for i, tx in enumerate(self.all_transactions):
                if tx.id == self.editing_transaction_id:
                    updated_tx = Transaction(
                        id=self.editing_transaction_id,
                        date=date,
                        amount=amount,
                        description=description,
                        category_id=category_id,
                        type=type_val,
                    )
                    self.all_transactions[i] = updated_tx
                    break
            self._refresh_current_year_transactions()
            self.is_form_open = False
            return rx.toast.success("Transação atualizada com sucesso!")

    @rx.event
    def open_delete_alert(self, tx_id: int):
        """Open delete confirmation."""
        self.deleting_transaction_id = tx_id
        self.is_delete_alert_open = True

    @rx.event
    def confirm_delete_transaction(self):
        """Delete the selected transaction."""
        self.all_transactions = [
            t for t in self.all_transactions if t.id != self.deleting_transaction_id
        ]
        self._refresh_current_year_transactions()
        self.is_delete_alert_open = False
        return rx.toast.success("Transação excluída com sucesso!")

    def _refresh_current_year_transactions(self):
        """Helper to refresh the current year list from all transactions."""
        year_prefix = str(self.selected_year)
        self.current_year_transactions = [
            t for t in self.all_transactions if t.date.startswith(year_prefix)
        ]

    credit_card_monthly_total: float = 0.0

    @rx.event
    def set_credit_card_total(self, total: float):
        self.credit_card_monthly_total = total

    @rx.var
    def monthly_balance(self) -> float:
        """Calculate balance for the selected month."""
        income = sum(
            (t.amount for t in self.filtered_transactions if t.type == "income")
        )
        expense = self.monthly_expenses
        return income - expense

    @rx.var
    def monthly_expenses(self) -> float:
        """Calculate total expenses for the selected month."""
        regular = sum(
            (t.amount for t in self.filtered_transactions if t.type == "expense")
        )
        return regular + self.credit_card_monthly_total

    @rx.var
    def monthly_income(self) -> float:
        """Calculate total income for the selected month."""
        return sum((t.amount for t in self.filtered_transactions if t.type == "income"))

    @rx.var
    def monthly_balance_history(self) -> list[dict[str, int | float]]:
        """Get 6-month history for balance sparkline."""
        data = []
        current_idx = self.selected_month
        start_idx = max(1, current_idx - 5)
        year_txs = self.current_year_transactions
        for m in range(start_idx, current_idx + 1):
            m_str = f"{m:02d}"
            m_txs = [t for t in year_txs if t.date.split("-")[1] == m_str]
            income = sum((t.amount for t in m_txs if t.type == "income"))
            expense = sum((t.amount for t in m_txs if t.type == "expense"))
            data.append({"name": str(m), "value": income - expense})
        return data

    @rx.var
    def monthly_expenses_history(self) -> list[dict[str, int | float]]:
        """Get 6-month history for expenses sparkline."""
        data = []
        current_idx = self.selected_month
        start_idx = max(1, current_idx - 5)
        year_txs = self.current_year_transactions
        for m in range(start_idx, current_idx + 1):
            m_str = f"{m:02d}"
            m_txs = [t for t in year_txs if t.date.split("-")[1] == m_str]
            expense = sum((t.amount for t in m_txs if t.type == "expense"))
            data.append({"name": str(m), "value": expense})
        return data

    @rx.var
    def expenses_pie_data_month(self) -> list[dict[str, str | float]]:
        """Data for monthly expenses pie chart."""
        cat_map = {c.id: c for c in self.categories}
        data = {}
        for t in self.filtered_transactions:
            if t.type == "expense":
                cat_name = (
                    cat_map[t.category_id].name
                    if t.category_id in cat_map
                    else "Outros"
                )
                cat_color = (
                    cat_map[t.category_id].color if t.category_id in cat_map else "#999"
                )
                if cat_name not in data:
                    data[cat_name] = {"name": cat_name, "value": 0.0, "fill": cat_color}
                data[cat_name]["value"] += t.amount
        return list(data.values())

    @rx.var
    def expenses_pie_data_year(self) -> list[dict[str, str | float]]:
        """Data for annual expenses pie chart."""
        cat_map = {c.id: c for c in self.categories}
        data = {}
        for t in self.current_year_transactions:
            if t.type == "expense":
                cat_name = (
                    cat_map[t.category_id].name
                    if t.category_id in cat_map
                    else "Outros"
                )
                cat_color = (
                    cat_map[t.category_id].color if t.category_id in cat_map else "#999"
                )
                if cat_name not in data:
                    data[cat_name] = {"name": cat_name, "value": 0.0, "fill": cat_color}
                data[cat_name]["value"] += t.amount
        return list(data.values())

    @rx.var
    def monthly_analysis_data(self) -> list[dict[str, str | float]]:
        """Data for Salary vs Other Income bar chart."""
        data = []
        year_txs = self.current_year_transactions
        cat_salary = next((c.id for c in self.categories if c.name == "Salário"), 0)
        for m in self.months:
            m_id = m["id"]
            m_str = f"{m_id:02d}"
            m_txs = [
                t
                for t in year_txs
                if t.date.split("-")[1] == m_str and t.type == "income"
            ]
            salary = sum((t.amount for t in m_txs if t.category_id == cat_salary))
            others = sum((t.amount for t in m_txs if t.category_id != cat_salary))
            data.append(
                {"name": str(m["short"]), "Salário": salary, "Outras Receitas": others}
            )
        return data

    @rx.var
    def expenses_detail_data(self) -> list[dict[str, str | float]]:
        """Data for horizontal bar chart of expenses."""
        data = [
            {**item, "value": round(item["value"], 2)}
            for item in self.expenses_pie_data_month
        ]
        return sorted(data, key=lambda x: x["value"], reverse=True)

    @rx.var
    def annual_category_percentages(self) -> list[dict[str, str | float | list]]:
        """Data for gauge charts."""
        target_categories = [
            "Moradia",
            "Alimentação",
            "Transporte",
            "Saúde",
            "Lazer",
            "Vestuário",
        ]
        cat_map = {c.name: c.id for c in self.categories}
        total_expenses = sum(
            (t.amount for t in self.current_year_transactions if t.type == "expense")
        )
        if total_expenses == 0:
            total_expenses = 1
        gauges = []
        for name in target_categories:
            cat_id = cat_map.get(name)
            if cat_id:
                amount = sum(
                    (
                        t.amount
                        for t in self.current_year_transactions
                        if t.category_id == cat_id
                    )
                )
                percent = int(amount / total_expenses * 100)
                color = next(
                    (c.color for c in self.categories if c.name == name), "#5865F2"
                )
                chart_data = [
                    {"name": name, "value": percent, "fill": color},
                    {"name": "Remainder", "value": 100 - percent, "fill": "#333333"},
                ]
                gauges.append(
                    {
                        "name": name,
                        "percent": percent,
                        "color": color,
                        "data": chart_data,
                    }
                )
        return gauges

    @rx.var
    def income_expenses_data(self) -> list[dict[str, str | float]]:
        """Data for Income vs Expenses area chart."""
        data = []
        year_txs = self.current_year_transactions
        for m in self.months:
            m_id = m["id"]
            m_str = f"{m_id:02d}"
            m_txs = [t for t in year_txs if t.date.split("-")[1] == m_str]
            income = sum((t.amount for t in m_txs if t.type == "income"))
            expense = sum((t.amount for t in m_txs if t.type == "expense"))
            data.append(
                {"name": str(m["short"]), "Receita": income, "Despesa": expense}
            )
        return data

    @rx.event
    async def set_year(self, year: int):
        self.selected_year = year
        self.is_loading = True
        yield
        await asyncio.sleep(0.2)
        year_prefix = str(self.selected_year)
        self.current_year_transactions = [
            t for t in self.all_transactions if t.date.startswith(year_prefix)
        ]
        self.is_loading = False
        from app.states.credit_card_state import CreditCardState

        cc_state = await self.get_state(CreditCardState)
        await cc_state.calculate_dashboard_total()

    @rx.event
    async def set_month(self, month: int):
        self.selected_month = month
        from app.states.credit_card_state import CreditCardState

        cc_state = await self.get_state(CreditCardState)
        await cc_state.calculate_dashboard_total()

    @rx.event(background=True)
    async def on_load(self):
        """Initialize the app, seed data if necessary."""
        async with self:
            self.is_loading = True
            if not self.categories:
                initial_categories_data = [
                    {"name": "Salário", "color": "#2ECC71", "type": "income"},
                    {"name": "Outras Receitas", "color": "#3498DB", "type": "income"},
                    {"name": "Moradia", "color": "#FF6B6B", "type": "expense"},
                    {"name": "Alimentação", "color": "#FFE66D", "type": "expense"},
                    {"name": "Transporte", "color": "#1A535C", "type": "expense"},
                    {"name": "Saúde", "color": "#FF9F1C", "type": "expense"},
                    {"name": "Lazer", "color": "#C7F9CC", "type": "expense"},
                    {"name": "Vestuário", "color": "#4ECDC4", "type": "expense"},
                ]
                self.categories = [
                    Category(id=i + 1, **data)
                    for i, data in enumerate(initial_categories_data)
                ]
            if not self.all_transactions:
                transactions = []
                expense_cats = [c for c in self.categories if c.type == "expense"]
                income_cats = [c for c in self.categories if c.type == "income"]
                salary_cat = next(
                    (c for c in income_cats if c.name == "Salário"), income_cats[0]
                )
                t_id = 1
                for year in [2023, 2024, 2025]:
                    for month in range(1, 13):
                        transactions.append(
                            Transaction(
                                id=t_id,
                                date=f"{year}-{month:02d}-05",
                                amount=random.uniform(4500, 5500),
                                description="Salário Mensal",
                                category_id=salary_cat.id,
                                type="income",
                            )
                        )
                        t_id += 1
                        num_expenses = random.randint(5, 15)
                        for _ in range(num_expenses):
                            cat = random.choice(expense_cats)
                            day = random.randint(1, 28)
                            amount = random.uniform(20, 500)
                            if cat.name == "Moradia":
                                amount = random.uniform(1000, 1500)
                            transactions.append(
                                Transaction(
                                    id=t_id,
                                    date=f"{year}-{month:02d}-{day:02d}",
                                    amount=round(amount, 2),
                                    description=f"Despesa {cat.name}",
                                    category_id=cat.id,
                                    type="expense",
                                )
                            )
                            t_id += 1
                self.all_transactions = transactions
            year_prefix = str(self.selected_year)
            self.current_year_transactions = [
                t for t in self.all_transactions if t.date.startswith(year_prefix)
            ]
            self.is_loading = False