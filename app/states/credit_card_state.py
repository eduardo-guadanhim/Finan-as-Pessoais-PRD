import reflex as rx
from app.models import CreditCard, CreditCardTransaction, Category
import logging
from datetime import datetime, timedelta
import uuid


def add_months(source_date, months):
    month = source_date.month - 1 + months
    year = source_date.year + month // 12
    month = month % 12 + 1
    day = min(
        source_date.day,
        [
            31,
            29 if year % 4 == 0 and (not year % 100 == 0) or year % 400 == 0 else 28,
            31,
            30,
            31,
            30,
            31,
            31,
            30,
            31,
            30,
            31,
        ][month - 1],
    )
    return datetime(year, month, day)


class CreditCardState(rx.State):
    """State for credit card management."""

    cards: list[CreditCard] = []
    transactions: list[CreditCardTransaction] = []
    form_categories: list[Category] = []
    is_loading: bool = False
    is_form_open: bool = False
    form_mode: str = "add"
    editing_card_id: int = 0
    form_name: str = ""
    form_last_4: str = ""
    form_brand: str = "visa"
    form_limit: str = ""
    form_due_day: str = ""
    form_closing_day: str = ""
    form_color: str = "#5865F2"
    is_delete_alert_open: bool = False
    deleting_card_id: int = 0
    is_tx_form_open: bool = False
    tx_form_mode: str = "add"
    tx_form_card_id: int = 0
    tx_form_date: str = ""
    tx_form_amount: str = ""
    tx_form_description: str = ""
    tx_form_category_id: str = ""
    tx_form_installments: str = "1"
    editing_tx_id: int = 0
    is_tx_delete_alert_open: bool = False
    deleting_tx_id: int = 0
    expanded_card_id: int = -1

    def _get_val(self, item, attr):
        """Helper to get value from object or dict."""
        if isinstance(item, dict):
            return item.get(attr)
        return getattr(item, attr, None)

    @rx.var
    def card_stats(self) -> dict[int, dict]:
        """Calculate stats for each card based on current date/statement."""
        stats = {}
        today = datetime.now()

        @rx.event
        def fmt_currency(val: float) -> str:
            return (
                f"R$ {val:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
            )

        for card in self.cards:
            try:
                c_id = self._get_val(card, "id")
                c_closing_day = self._get_val(card, "closing_day")
                c_limit = self._get_val(card, "limit")
                c_due_day = self._get_val(card, "due_day")
                current_month = today.month
                current_year = today.year
                prefix = f"{current_year}-{current_month:02d}"
                current_balance = 0.0
                for t in self.transactions:
                    t_card_id = self._get_val(t, "card_id")
                    t_date = self._get_val(t, "date")
                    t_amount = self._get_val(t, "amount")
                    if t_card_id == c_id and t_date and t_date.startswith(prefix):
                        current_balance += t_amount or 0.0
            except Exception as e:
                logging.exception(f"Error calculating balance: {e}")
                c_id = self._get_val(card, "id") or 0
                c_limit = self._get_val(card, "limit") or 0.0
                c_due_day = self._get_val(card, "due_day") or 1
                current_balance = 0.0
            limit = c_limit
            available = limit - current_balance
            utilization = current_balance / limit * 100 if limit > 0 else 0.0
            min_payment = current_balance * 0.05
            due_date = f"{c_due_day}/{today.month:02d}"
            stats[c_id] = {
                "current_balance": current_balance,
                "current_balance_fmt": fmt_currency(current_balance),
                "utilization": round(utilization, 1),
                "available": available,
                "available_fmt": fmt_currency(available),
                "limit": limit,
                "limit_fmt": fmt_currency(limit),
                "min_payment_fmt": fmt_currency(min_payment),
                "due_date": due_date,
            }
        return stats

    @rx.var
    def card_transactions_display(self) -> dict[int, list[dict]]:
        """Get transactions for display enriched with metadata."""
        res = {}
        cat_map = {c.id: c.name for c in self.form_categories}
        today = datetime.now()
        current_month_str = f"{today.year}-{today.month:02d}"
        for card in self.cards:
            c_id = self._get_val(card, "id")
            txs = []
            for t in self.transactions:
                t_card_id = self._get_val(t, "card_id")
                t_date = self._get_val(t, "date")
                if (
                    t_card_id == c_id
                    and t_date
                    and t_date.startswith(current_month_str)
                ):
                    txs.append(t)
            txs.sort(key=lambda x: self._get_val(x, "date"), reverse=True)
            display_list = []
            for t in txs:
                t_id = self._get_val(t, "id")
                t_date = self._get_val(t, "date")
                t_desc = self._get_val(t, "description")
                t_cat_id = self._get_val(t, "category_id")
                t_amount = self._get_val(t, "amount")
                t_installments = self._get_val(t, "installments")
                t_curr_inst = self._get_val(t, "current_installment")
                display_list.append(
                    {
                        "id": t_id,
                        "date": t_date,
                        "description": t_desc,
                        "category_name": cat_map.get(t_cat_id, "Outros"),
                        "amount": t_amount,
                        "amount_fmt": f"R$ {t_amount:,.2f}".replace(",", "X")
                        .replace(".", ",")
                        .replace("X", "."),
                        "installments_text": f"{t_curr_inst}/{t_installments}"
                        if t_installments and t_installments > 1
                        else "",
                    }
                )
            res[c_id] = display_list
        return res

    @rx.event
    def toggle_card_details(self, card_id: int):
        if self.expanded_card_id == card_id:
            self.expanded_card_id = -1
        else:
            self.expanded_card_id = card_id

    @rx.event
    async def open_tx_modal(self, card_id: int):
        """Open transaction modal."""
        from app.states.dashboard_state import DashboardState

        dash_state = await self.get_state(DashboardState)
        self.form_categories = dash_state.categories
        self.tx_form_mode = "add"
        self.tx_form_card_id = card_id
        self.tx_form_date = datetime.now().strftime("%Y-%m-%d")
        self.tx_form_amount = ""
        self.tx_form_description = ""
        self.tx_form_category_id = ""
        self.tx_form_installments = "1"
        self.is_tx_form_open = True

    @rx.event
    async def open_edit_tx_modal(self, tx_id: int):
        """Open modal to edit transaction."""
        from app.states.dashboard_state import DashboardState

        dash_state = await self.get_state(DashboardState)
        self.form_categories = dash_state.categories
        tx = next((t for t in self.transactions if t.id == tx_id), None)
        if tx:
            self.tx_form_mode = "edit"
            self.editing_tx_id = tx_id
            self.tx_form_card_id = tx.card_id
            self.tx_form_date = tx.date
            self.tx_form_amount = str(tx.amount)
            self.tx_form_description = tx.description
            self.tx_form_category_id = str(tx.category_id)
            self.tx_form_installments = str(tx.installments)
            self.is_tx_form_open = True

    @rx.event
    def close_tx_modal(self):
        self.is_tx_form_open = False

    @rx.event
    async def handle_tx_submit(self, form_data: dict):
        """Handle transaction form submission."""
        try:
            amount = float(form_data.get("amount", 0))
            date_str = form_data.get("date")
            desc = form_data.get("description", "")
            cat_id = int(form_data.get("category_id", 0))
            installments = int(form_data.get("installments", 1))
            if amount <= 0:
                yield rx.toast.error("O valor deve ser maior que zero.")
                return
            if not date_str or not cat_id:
                yield rx.toast.error("Preencha todos os campos obrigatórios.")
                return
            if not 1 <= installments <= 12:
                yield rx.toast.error("Parcelas devem ser entre 1 e 12.")
                return
            date_obj = datetime.strptime(date_str, "%Y-%m-%d")
            if self.tx_form_mode == "add":
                series_id = str(uuid.uuid4()) if installments > 1 else None
                installment_amount = amount / installments
                new_txs = []
                base_id = max([t.id for t in self.transactions], default=0) + 1
                for i in range(installments):
                    tx_date = add_months(date_obj, i)
                    new_txs.append(
                        CreditCardTransaction(
                            id=base_id + i,
                            card_id=self.tx_form_card_id,
                            date=tx_date.strftime("%Y-%m-%d"),
                            amount=installment_amount,
                            description=desc,
                            category_id=cat_id,
                            installments=installments,
                            current_installment=i + 1,
                            series_id=series_id,
                        )
                    )
                self.transactions.extend(new_txs)
                self.is_tx_form_open = False
                yield CreditCardState.calculate_dashboard_total
                yield rx.toast.success("Despesa adicionada com sucesso!")
                return
            elif self.tx_form_mode == "edit":
                for i, tx in enumerate(self.transactions):
                    if tx.id == self.editing_tx_id:
                        updated_tx = CreditCardTransaction(
                            id=tx.id,
                            card_id=self.tx_form_card_id,
                            date=date_str,
                            amount=amount,
                            description=desc,
                            category_id=cat_id,
                            installments=tx.installments,
                            current_installment=tx.current_installment,
                            series_id=tx.series_id,
                        )
                        self.transactions[i] = updated_tx
                        break
                self.is_tx_form_open = False
                yield CreditCardState.calculate_dashboard_total
                yield rx.toast.success("Transação atualizada!")
                return
        except ValueError as e:
            logging.exception(f"Error submitting tx: {e}")
            yield rx.toast.error("Dados inválidos.")
            return

    @rx.event
    def open_tx_delete_alert(self, tx_id: int):
        self.deleting_tx_id = tx_id
        self.is_tx_delete_alert_open = True

    @rx.event
    async def confirm_delete_tx(self):
        self.transactions = [
            t for t in self.transactions if t.id != self.deleting_tx_id
        ]
        self.is_tx_delete_alert_open = False
        yield CreditCardState.calculate_dashboard_total
        yield rx.toast.success("Transação excluída!")
        return

    @rx.event
    async def calculate_dashboard_total(self):
        """Calculate total for current dashboard period and push to DashboardState."""
        from app.states.dashboard_state import DashboardState

        dash_state = await self.get_state(DashboardState)
        year = dash_state.selected_year
        month = dash_state.selected_month
        prefix = f"{year}-{month:02d}"
        total = 0.0
        for t in self.transactions:
            t_date = self._get_val(t, "date")
            t_amount = self._get_val(t, "amount")
            if t_date and t_date.startswith(prefix):
                total += t_amount or 0.0
        dash_state.set_credit_card_total(total)

    @rx.event
    def open_add_modal(self):
        """Open modal to add a new card."""
        self.form_mode = "add"
        self.form_name = ""
        self.form_last_4 = ""
        self.form_brand = "visa"
        self.form_limit = ""
        self.form_due_day = ""
        self.form_closing_day = ""
        self.form_color = "#5865F2"
        self.is_form_open = True

    @rx.event
    def open_edit_modal(self, card: CreditCard):
        """Open modal to edit a card."""
        self.form_mode = "edit"
        self.editing_card_id = card.id
        self.form_name = card.name
        self.form_last_4 = card.last_4_digits
        self.form_brand = card.brand
        self.form_limit = str(card.limit)
        self.form_due_day = str(card.due_day)
        self.form_closing_day = str(card.closing_day)
        self.form_color = card.color
        self.is_form_open = True

    @rx.event
    def close_modal(self):
        self.is_form_open = False

    @rx.event
    def set_form_brand(self, value: str):
        self.form_brand = value

    @rx.event
    def set_form_color(self, value: str):
        self.form_color = value

    @rx.event
    def handle_submit(self, form_data: dict):
        """Handle form submission."""
        name = form_data.get("name", "")
        last_4 = form_data.get("last_4_digits", "")
        limit_str = form_data.get("limit", "0")
        due_day_str = form_data.get("due_day", "0")
        closing_day_str = form_data.get("closing_day", "0")
        if (
            not name
            or not last_4
            or (not limit_str)
            or (not due_day_str)
            or (not closing_day_str)
        ):
            return rx.toast.error("Preencha todos os campos obrigatórios.")
        if len(last_4) != 4 or not last_4.isdigit():
            return rx.toast.error("Os últimos 4 dígitos devem ser 4 números.")
        try:
            limit = float(limit_str)
            due_day = int(due_day_str)
            closing_day = int(closing_day_str)
            if limit <= 0:
                return rx.toast.error("O limite deve ser maior que zero.")
            if not 1 <= due_day <= 31 or not 1 <= closing_day <= 31:
                return rx.toast.error(
                    "Dias de vencimento/fechamento devem ser entre 1 e 31."
                )
        except ValueError as e:
            logging.exception(f"Error: {e}")
            return rx.toast.error("Valores numéricos inválidos.")
        if self.form_mode == "add":
            new_id = max([c.id for c in self.cards], default=0) + 1
            new_card = CreditCard(
                id=new_id,
                name=name,
                last_4_digits=last_4,
                brand=self.form_brand,
                limit=limit,
                color=self.form_color,
                due_day=due_day,
                closing_day=closing_day,
            )
            self.cards.append(new_card)
            self.is_form_open = False
            return rx.toast.success("Cartão adicionado com sucesso!")
        elif self.form_mode == "edit":
            for i, card in enumerate(self.cards):
                if card.id == self.editing_card_id:
                    self.cards[i] = CreditCard(
                        id=self.editing_card_id,
                        name=name,
                        last_4_digits=last_4,
                        brand=self.form_brand,
                        limit=limit,
                        color=self.form_color,
                        due_day=due_day,
                        closing_day=closing_day,
                    )
                    break
            self.is_form_open = False
            return rx.toast.success("Cartão atualizado com sucesso!")

    @rx.event
    def open_delete_alert(self, card_id: int):
        self.deleting_card_id = card_id
        self.is_delete_alert_open = True

    @rx.event
    def confirm_delete(self):
        self.cards = [c for c in self.cards if c.id != self.deleting_card_id]
        self.is_delete_alert_open = False
        return rx.toast.success("Cartão excluído com sucesso!")

    @rx.event(background=True)
    async def on_load(self):
        """Initialize with seed data if empty."""
        async with self:
            cleaned_cards = []
            for c in self.cards:
                if isinstance(c, dict):
                    cleaned_cards.append(CreditCard(**c))
                else:
                    cleaned_cards.append(c)
            self.cards = cleaned_cards
            cleaned_txs = []
            for t in self.transactions:
                if isinstance(t, dict):
                    cleaned_txs.append(CreditCardTransaction(**t))
                else:
                    cleaned_txs.append(t)
            self.transactions = cleaned_txs
            if not self.cards:
                self.cards = [
                    CreditCard(
                        id=1,
                        name="Nubank Principal",
                        last_4_digits="8829",
                        brand="mastercard",
                        limit=15000.0,
                        color="#820AD1",
                        due_day=10,
                        closing_day=3,
                    ),
                    CreditCard(
                        id=2,
                        name="XP Visa Infinite",
                        last_4_digits="1290",
                        brand="visa",
                        limit=45000.0,
                        color="#111111",
                        due_day=25,
                        closing_day=18,
                    ),
                    CreditCard(
                        id=3,
                        name="Inter Black",
                        last_4_digits="4451",
                        brand="mastercard",
                        limit=22500.0,
                        color="#FF7A00",
                        due_day=15,
                        closing_day=8,
                    ),
                ]
            from app.states.dashboard_state import DashboardState

            dash_state = await self.get_state(DashboardState)
            self.form_categories = dash_state.categories
            await self.calculate_dashboard_total()