import reflex as rx
from app.states.credit_card_state import CreditCardState
from app.models import CreditCard


def card_visual(card: CreditCard) -> rx.Component:
    """Visual representation of a credit card."""
    return rx.el.div(
        rx.el.div(
            rx.el.div(
                rx.cond(
                    card.brand == "visa",
                    rx.el.h3(
                        "VISA",
                        class_name="text-white italic font-black text-xl opacity-90",
                    ),
                    rx.el.div(
                        rx.el.div(
                            class_name="w-6 h-6 rounded-full bg-[#EB001B] opacity-90"
                        ),
                        rx.el.div(
                            class_name="w-6 h-6 rounded-full bg-[#F79E1B] -ml-3 opacity-90"
                        ),
                        class_name="flex",
                    ),
                ),
                rx.icon("rss", class_name="text-white/50 w-8 h-8 rotate-90"),
                class_name="flex justify-between items-start mb-8",
            ),
            rx.el.div(
                class_name="w-10 h-8 bg-[#E0E0E0] rounded-md mb-4 bg-gradient-to-br from-[#f0f0f0] to-[#c0c0c0] border border-black/10"
            ),
            rx.el.div(
                rx.el.span(
                    "•••• •••• •••• ",
                    class_name="text-white/70 text-lg tracking-widest",
                ),
                rx.el.span(
                    card.last_4_digits,
                    class_name="text-white text-xl tracking-widest font-mono",
                ),
                class_name="mb-4",
            ),
            rx.el.div(
                rx.el.div(
                    rx.el.span(
                        "TITULAR",
                        class_name="text-[10px] text-white/60 uppercase block",
                    ),
                    rx.el.span(
                        card.name,
                        class_name="text-white text-sm font-medium tracking-wider uppercase truncate max-w-[180px]",
                    ),
                    class_name="mr-8",
                ),
                rx.el.div(
                    rx.el.span(
                        "VENCIMENTO",
                        class_name="text-[10px] text-white/60 uppercase block",
                    ),
                    rx.el.span(
                        f"DIA {card.due_day}",
                        class_name="text-white text-sm font-medium tracking-wider",
                    ),
                ),
                class_name="flex justify-between items-end",
            ),
            class_name="absolute inset-0 p-6 flex flex-col justify-between z-10",
        ),
        rx.el.div(
            rx.el.button(
                rx.icon("pencil", class_name="w-5 h-5"),
                on_click=CreditCardState.open_edit_modal(card),
                class_name="p-2 bg-white/20 hover:bg-white/30 rounded-full text-white backdrop-blur-sm transition-colors",
            ),
            rx.el.button(
                rx.icon("trash-2", class_name="w-5 h-5"),
                on_click=CreditCardState.open_delete_alert(card.id),
                class_name="p-2 bg-white/20 hover:bg-red-500/50 rounded-full text-white backdrop-blur-sm transition-colors",
            ),
            class_name="absolute top-4 right-4 flex gap-2 opacity-0 group-hover:opacity-100 transition-opacity z-20",
        ),
        class_name="relative w-full aspect-[1.586] rounded-2xl shadow-lg overflow-hidden group transition-transform hover:scale-[1.02] duration-300",
        style={
            "background": f"linear-gradient(135deg, {card.color}, {card.color}99)",
            "boxShadow": "0 4px 15px -3px rgba(0, 0, 0, 0.3)",
        },
    )


def card_stats_display(card: CreditCard) -> rx.Component:
    """Utilization and balance stats for a card."""
    stats = CreditCardState.card_stats[card.id]
    return rx.el.div(
        rx.el.div(
            rx.el.div(
                rx.el.span(
                    "Limite Disponível", class_name="text-gray-400 text-xs mb-1"
                ),
                rx.el.span(
                    stats["available_fmt"], class_name="text-white font-bold text-lg"
                ),
                class_name="flex flex-col",
            ),
            rx.el.div(
                rx.el.span(
                    "Fatura Atual", class_name="text-gray-400 text-xs mb-1 text-right"
                ),
                rx.el.span(
                    stats["current_balance_fmt"],
                    class_name="text-[#5865F2] font-bold text-lg text-right",
                ),
                class_name="flex flex-col items-end",
            ),
            class_name="flex justify-between items-center mb-3",
        ),
        rx.el.div(
            rx.el.div(
                class_name="h-full bg-[#5865F2] rounded-full transition-all duration-500",
                style={"width": f"{stats['utilization']}%"},
            ),
            class_name="w-full h-2 bg-white/5 rounded-full overflow-hidden",
        ),
        rx.el.div(
            rx.el.span(
                f"{stats['utilization']}% utilizado", class_name="text-xs text-gray-500"
            ),
            rx.el.span(stats["limit_fmt"], class_name="text-xs text-gray-500"),
            class_name="flex justify-between mt-2",
        ),
        class_name="bg-[#16213e] p-4 rounded-xl border border-white/5 mt-4",
    )


def transaction_item(tx: dict) -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.span(tx["date"], class_name="text-gray-400 text-xs font-mono"),
            rx.el.div(
                rx.el.span(
                    tx["description"], class_name="text-white text-sm font-medium block"
                ),
                rx.el.span(tx["category_name"], class_name="text-gray-500 text-xs"),
                class_name="ml-3 flex-1",
            ),
            class_name="flex items-start",
        ),
        rx.el.div(
            rx.el.span(tx["amount_fmt"], class_name="text-white text-sm font-bold"),
            rx.cond(
                tx["installments_text"] != "",
                rx.el.span(
                    tx["installments_text"],
                    class_name="text-gray-500 text-[10px] block text-right",
                ),
            ),
            rx.el.div(
                rx.el.button(
                    rx.icon("pencil", class_name="w-3 h-3"),
                    on_click=CreditCardState.open_edit_tx_modal(tx["id"]),
                    class_name="p-1 hover:text-[#5865F2] transition-colors",
                ),
                rx.el.button(
                    rx.icon("trash-2", class_name="w-3 h-3"),
                    on_click=CreditCardState.open_tx_delete_alert(tx["id"]),
                    class_name="p-1 hover:text-red-500 transition-colors ml-1",
                ),
                class_name="flex justify-end mt-1 opacity-0 group-hover:opacity-100 transition-opacity",
            ),
            class_name="flex flex-col items-end ml-2",
        ),
        class_name="flex justify-between items-start py-3 border-b border-white/5 last:border-0 group",
    )


def statement_view(card_id: int) -> rx.Component:
    return rx.el.div(
        rx.el.h4(
            "Fatura Atual / Transações Recentes",
            class_name="text-gray-400 text-xs uppercase tracking-wider font-bold mb-3 mt-2",
        ),
        rx.cond(
            CreditCardState.card_transactions_display[card_id].length() > 0,
            rx.el.div(
                rx.foreach(
                    CreditCardState.card_transactions_display[card_id], transaction_item
                ),
                class_name="flex flex-col",
            ),
            rx.el.p(
                "Nenhuma transação recente.",
                class_name="text-gray-500 text-sm italic py-2",
            ),
        ),
        class_name="mt-4 pt-4 border-t border-white/10 animate-in fade-in slide-in-from-top-2 duration-300",
    )


def card_grid_item(card: CreditCard) -> rx.Component:
    return rx.el.div(
        card_visual(card),
        card_stats_display(card),
        rx.el.div(
            rx.el.button(
                rx.icon("plus", class_name="w-4 h-4 mr-2"),
                "Nova Despesa",
                on_click=CreditCardState.open_tx_modal(card.id),
                class_name="flex-1 bg-[#5865F2]/10 hover:bg-[#5865F2]/20 text-[#5865F2] text-sm font-bold py-2 rounded-lg transition-colors flex items-center justify-center",
            ),
            rx.el.button(
                rx.cond(
                    CreditCardState.expanded_card_id == card.id,
                    "Ocultar Fatura",
                    "Ver Fatura",
                ),
                on_click=CreditCardState.toggle_card_details(card.id),
                class_name="flex-1 bg-white/5 hover:bg-white/10 text-gray-300 text-sm font-medium py-2 rounded-lg transition-colors ml-2",
            ),
            class_name="flex mt-4",
        ),
        rx.cond(CreditCardState.expanded_card_id == card.id, statement_view(card.id)),
        class_name="flex flex-col",
    )


def transaction_form_modal() -> rx.Component:
    return rx.dialog.root(
        rx.dialog.content(
            rx.dialog.title(
                rx.cond(
                    CreditCardState.tx_form_mode == "add",
                    "Nova Despesa no Cartão",
                    "Editar Despesa",
                ),
                class_name="text-xl font-bold text-white mb-4",
            ),
            rx.el.form(
                card_form_field(
                    "Data",
                    rx.el.input(
                        type="date",
                        name="date",
                        default_value=CreditCardState.tx_form_date,
                        class_name="w-full bg-[#1a1a2e] border border-white/10 rounded-lg p-2 text-white focus:outline-none focus:border-[#5865F2]",
                    ),
                ),
                card_form_field(
                    "Descrição",
                    rx.el.input(
                        name="description",
                        default_value=CreditCardState.tx_form_description,
                        placeholder="Ex: Almoço",
                        class_name="w-full bg-[#1a1a2e] border border-white/10 rounded-lg p-2 text-white focus:outline-none focus:border-[#5865F2]",
                    ),
                ),
                rx.el.div(
                    card_form_field(
                        "Valor (R$)",
                        rx.el.input(
                            type="number",
                            step="0.01",
                            name="amount",
                            default_value=CreditCardState.tx_form_amount,
                            placeholder="0.00",
                            class_name="w-full bg-[#1a1a2e] border border-white/10 rounded-lg p-2 text-white focus:outline-none focus:border-[#5865F2]",
                        ),
                    ),
                    card_form_field(
                        "Parcelas",
                        rx.el.select(
                            rx.foreach(
                                list(range(1, 13)),
                                lambda i: rx.el.option(f"{i}x", value=i),
                            ),
                            name="installments",
                            value=CreditCardState.tx_form_installments,
                            on_change=CreditCardState.set_tx_form_installments,
                            disabled=CreditCardState.tx_form_mode == "edit",
                            class_name="w-full bg-[#1a1a2e] border border-white/10 rounded-lg p-2 text-white focus:outline-none focus:border-[#5865F2]",
                        ),
                    ),
                    class_name="grid grid-cols-2 gap-4",
                ),
                card_form_field(
                    "Categoria",
                    rx.el.select(
                        rx.el.option("Selecione", value=""),
                        rx.foreach(
                            CreditCardState.form_categories,
                            lambda c: rx.el.option(c.name, value=c.id),
                        ),
                        name="category_id",
                        value=CreditCardState.tx_form_category_id,
                        on_change=CreditCardState.set_tx_form_category_id,
                        class_name="w-full bg-[#1a1a2e] border border-white/10 rounded-lg p-2 text-white focus:outline-none focus:border-[#5865F2]",
                    ),
                ),
                rx.el.div(
                    rx.el.button(
                        "Cancelar",
                        type="button",
                        on_click=CreditCardState.close_tx_modal,
                        class_name="px-4 py-2 text-gray-400 hover:text-white transition-colors",
                    ),
                    rx.el.button(
                        "Salvar",
                        type="submit",
                        class_name="px-4 py-2 bg-[#5865F2] hover:bg-[#4752c4] text-white rounded-lg transition-colors",
                    ),
                    class_name="flex justify-end gap-2 mt-6",
                ),
                on_submit=CreditCardState.handle_tx_submit,
                reset_on_submit=False,
            ),
            class_name="bg-[#16213e] border border-white/10 p-6 rounded-xl max-w-md w-full fixed top-1/2 left-1/2 transform -translate-x-1/2 -translate-y-1/2 z-50",
        ),
        open=CreditCardState.is_tx_form_open,
        on_open_change=CreditCardState.set_is_tx_form_open,
    )


def delete_tx_alert() -> rx.Component:
    return rx.alert_dialog.root(
        rx.alert_dialog.content(
            rx.alert_dialog.title(
                "Excluir Despesa", class_name="text-white text-lg font-bold"
            ),
            rx.alert_dialog.description(
                "Tem certeza que deseja excluir esta despesa?",
                class_name="text-gray-400 mt-2 mb-4",
            ),
            rx.el.div(
                rx.alert_dialog.cancel(
                    rx.el.button(
                        "Cancelar",
                        class_name="px-4 py-2 bg-transparent text-gray-400 hover:text-white transition-colors",
                    )
                ),
                rx.alert_dialog.action(
                    rx.el.button(
                        "Excluir",
                        on_click=CreditCardState.confirm_delete_tx,
                        class_name="px-4 py-2 bg-red-500 hover:bg-red-600 text-white rounded-lg transition-colors ml-2",
                    )
                ),
                class_name="flex justify-end",
            ),
            class_name="bg-[#16213e] border border-white/10 p-6 rounded-xl max-w-sm w-full fixed top-1/2 left-1/2 transform -translate-x-1/2 -translate-y-1/2 z-50",
        ),
        open=CreditCardState.is_tx_delete_alert_open,
    )


def add_card_button() -> rx.Component:
    return rx.el.button(
        rx.el.div(
            rx.icon("plus", class_name="w-8 h-8 text-gray-400 mb-2"),
            rx.el.span("Adicionar Novo Cartão", class_name="text-gray-400 font-medium"),
            class_name="flex flex-col items-center",
        ),
        on_click=CreditCardState.open_add_modal,
        class_name="w-full h-[220px] rounded-2xl border-2 border-dashed border-white/10 hover:border-[#5865F2]/50 hover:bg-[#5865F2]/5 flex items-center justify-center transition-all cursor-pointer group",
    )


def card_form_field(label: str, component: rx.Component) -> rx.Component:
    return rx.el.div(
        rx.el.label(label, class_name="block text-sm font-medium text-gray-400 mb-1"),
        component,
        class_name="mb-4",
    )


def card_form_modal() -> rx.Component:
    return rx.dialog.root(
        rx.dialog.content(
            rx.dialog.title(
                rx.cond(
                    CreditCardState.form_mode == "add", "Novo Cartão", "Editar Cartão"
                ),
                class_name="text-xl font-bold text-white mb-4",
            ),
            rx.el.form(
                card_form_field(
                    "Apelido do Cartão",
                    rx.el.input(
                        name="name",
                        default_value=CreditCardState.form_name,
                        placeholder="Ex: Nubank Principal",
                        class_name="w-full bg-[#1a1a2e] border border-white/10 rounded-lg p-2 text-white focus:outline-none focus:border-[#5865F2]",
                    ),
                ),
                rx.el.div(
                    card_form_field(
                        "Últimos 4 dígitos",
                        rx.el.input(
                            name="last_4_digits",
                            default_value=CreditCardState.form_last_4,
                            max_length=4,
                            placeholder="0000",
                            class_name="w-full bg-[#1a1a2e] border border-white/10 rounded-lg p-2 text-white focus:outline-none focus:border-[#5865F2] font-mono",
                        ),
                    ),
                    card_form_field(
                        "Bandeira",
                        rx.el.select(
                            rx.el.option("Visa", value="visa"),
                            rx.el.option("Mastercard", value="mastercard"),
                            name="brand",
                            value=CreditCardState.form_brand,
                            on_change=CreditCardState.set_form_brand,
                            class_name="w-full bg-[#1a1a2e] border border-white/10 rounded-lg p-2 text-white focus:outline-none focus:border-[#5865F2]",
                        ),
                    ),
                    class_name="grid grid-cols-2 gap-4",
                ),
                card_form_field(
                    "Limite Total (R$)",
                    rx.el.input(
                        name="limit",
                        type="number",
                        step="0.01",
                        default_value=CreditCardState.form_limit,
                        placeholder="0.00",
                        class_name="w-full bg-[#1a1a2e] border border-white/10 rounded-lg p-2 text-white focus:outline-none focus:border-[#5865F2]",
                    ),
                ),
                rx.el.div(
                    card_form_field(
                        "Dia Vencimento",
                        rx.el.input(
                            name="due_day",
                            type="number",
                            min="1",
                            max="31",
                            default_value=CreditCardState.form_due_day,
                            placeholder="Dia",
                            class_name="w-full bg-[#1a1a2e] border border-white/10 rounded-lg p-2 text-white focus:outline-none focus:border-[#5865F2]",
                        ),
                    ),
                    card_form_field(
                        "Dia Fechamento",
                        rx.el.input(
                            name="closing_day",
                            type="number",
                            min="1",
                            max="31",
                            default_value=CreditCardState.form_closing_day,
                            placeholder="Dia",
                            class_name="w-full bg-[#1a1a2e] border border-white/10 rounded-lg p-2 text-white focus:outline-none focus:border-[#5865F2]",
                        ),
                    ),
                    class_name="grid grid-cols-2 gap-4",
                ),
                card_form_field(
                    "Cor do Cartão",
                    rx.el.div(
                        rx.foreach(
                            [
                                "#5865F2",
                                "#820AD1",
                                "#111111",
                                "#FF7A00",
                                "#2ECC71",
                                "#DA70D6",
                                "#E74C3C",
                                "#3498DB",
                            ],
                            lambda c: rx.el.div(
                                on_click=lambda: CreditCardState.set_form_color(c),
                                class_name=rx.cond(
                                    CreditCardState.form_color == c,
                                    "w-8 h-8 rounded-full cursor-pointer ring-2 ring-white ring-offset-2 ring-offset-[#1a1a2e]",
                                    "w-8 h-8 rounded-full cursor-pointer hover:scale-110 transition-transform",
                                ),
                                style={"backgroundColor": c},
                            ),
                        ),
                        class_name="flex flex-wrap gap-3",
                    ),
                ),
                rx.el.div(
                    rx.el.button(
                        "Cancelar",
                        type="button",
                        on_click=CreditCardState.close_modal,
                        class_name="px-4 py-2 text-gray-400 hover:text-white transition-colors",
                    ),
                    rx.el.button(
                        "Salvar",
                        type="submit",
                        class_name="px-4 py-2 bg-[#5865F2] hover:bg-[#4752c4] text-white rounded-lg transition-colors",
                    ),
                    class_name="flex justify-end gap-2 mt-6",
                ),
                on_submit=CreditCardState.handle_submit,
                reset_on_submit=False,
            ),
            class_name="bg-[#16213e] border border-white/10 p-6 rounded-xl max-w-md w-full fixed top-1/2 left-1/2 transform -translate-x-1/2 -translate-y-1/2",
        ),
        open=CreditCardState.is_form_open,
        on_open_change=CreditCardState.set_is_form_open,
    )


def delete_card_alert() -> rx.Component:
    return rx.alert_dialog.root(
        rx.alert_dialog.content(
            rx.alert_dialog.title(
                "Excluir Cartão", class_name="text-white text-lg font-bold"
            ),
            rx.alert_dialog.description(
                "Tem certeza que deseja excluir este cartão? Todas as transações associadas também serão perdidas.",
                class_name="text-gray-400 mt-2 mb-4",
            ),
            rx.el.div(
                rx.alert_dialog.cancel(
                    rx.el.button(
                        "Cancelar",
                        class_name="px-4 py-2 bg-transparent text-gray-400 hover:text-white transition-colors",
                    )
                ),
                rx.alert_dialog.action(
                    rx.el.button(
                        "Excluir",
                        on_click=CreditCardState.confirm_delete,
                        class_name="px-4 py-2 bg-red-500 hover:bg-red-600 text-white rounded-lg transition-colors ml-2",
                    )
                ),
                class_name="flex justify-end",
            ),
            class_name="bg-[#16213e] border border-white/10 p-6 rounded-xl max-w-sm w-full fixed top-1/2 left-1/2 transform -translate-x-1/2 -translate-y-1/2",
        ),
        open=CreditCardState.is_delete_alert_open,
    )


def cards_list() -> rx.Component:
    return rx.el.div(
        rx.el.h2("Meus Cartões", class_name="text-2xl font-bold text-white mb-6"),
        rx.el.div(
            rx.foreach(CreditCardState.cards, card_grid_item),
            add_card_button(),
            class_name="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6",
        ),
        card_form_modal(),
        transaction_form_modal(),
        delete_card_alert(),
        delete_tx_alert(),
        class_name="w-full",
    )