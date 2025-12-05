import reflex as rx
from app.states.dashboard_state import DashboardState
from app.models import Category


def transaction_status_badge(type_val: str) -> rx.Component:
    return rx.cond(
        type_val == "income",
        rx.el.span(
            "Receita",
            class_name="bg-[#2ECC71]/20 text-[#2ECC71] px-2 py-1 rounded text-xs font-bold",
        ),
        rx.el.span(
            "Despesa",
            class_name="bg-[#FF6B6B]/20 text-[#FF6B6B] px-2 py-1 rounded text-xs font-bold",
        ),
    )


def transaction_row(transaction: dict) -> rx.Component:
    return rx.el.tr(
        rx.el.td(
            transaction["date"],
            class_name="px-6 py-4 whitespace-nowrap text-sm text-gray-300",
        ),
        rx.el.td(
            transaction_status_badge(transaction["type"]),
            class_name="px-6 py-4 whitespace-nowrap",
        ),
        rx.el.td(
            transaction["category_name"],
            class_name="px-6 py-4 whitespace-nowrap text-sm text-gray-300",
        ),
        rx.el.td(
            transaction["description"],
            class_name="px-6 py-4 whitespace-nowrap text-sm text-gray-300",
        ),
        rx.el.td(
            rx.cond(
                transaction["type"] == "income",
                rx.el.span(
                    f"R$ {transaction['amount']}", class_name="text-[#2ECC71] font-bold"
                ),
                rx.el.span(
                    f"- R$ {transaction['amount']}",
                    class_name="text-[#FF6B6B] font-bold",
                ),
            ),
            class_name="px-6 py-4 whitespace-nowrap text-sm",
        ),
        rx.el.td(
            rx.el.div(
                rx.el.button(
                    rx.icon("pencil", class_name="w-4 h-4"),
                    on_click=DashboardState.open_edit_transaction_modal(transaction),
                    class_name="text-blue-400 hover:text-blue-300 transition-colors p-1",
                ),
                rx.el.button(
                    rx.icon("trash-2", class_name="w-4 h-4"),
                    on_click=DashboardState.open_delete_alert(transaction["id"]),
                    class_name="text-red-400 hover:text-red-300 transition-colors p-1 ml-2",
                ),
                class_name="flex items-center",
            ),
            class_name="px-6 py-4 whitespace-nowrap text-sm font-medium",
        ),
        class_name="hover:bg-white/5 transition-colors border-b border-white/5 last:border-0",
    )


def transaction_list() -> rx.Component:
    return rx.el.div(
        rx.el.h3(
            "Transações Recentes", class_name="text-lg font-semibold text-white mb-4"
        ),
        rx.cond(
            DashboardState.filtered_transactions_enriched.length() > 0,
            rx.el.div(
                rx.el.table(
                    rx.el.thead(
                        rx.el.tr(
                            rx.el.th(
                                "Data",
                                class_name="px-6 py-3 text-left text-xs font-medium text-gray-400 uppercase tracking-wider",
                            ),
                            rx.el.th(
                                "Tipo",
                                class_name="px-6 py-3 text-left text-xs font-medium text-gray-400 uppercase tracking-wider",
                            ),
                            rx.el.th(
                                "Categoria",
                                class_name="px-6 py-3 text-left text-xs font-medium text-gray-400 uppercase tracking-wider",
                            ),
                            rx.el.th(
                                "Descrição",
                                class_name="px-6 py-3 text-left text-xs font-medium text-gray-400 uppercase tracking-wider",
                            ),
                            rx.el.th(
                                "Valor",
                                class_name="px-6 py-3 text-left text-xs font-medium text-gray-400 uppercase tracking-wider",
                            ),
                            rx.el.th(
                                "Ações",
                                class_name="px-6 py-3 text-left text-xs font-medium text-gray-400 uppercase tracking-wider",
                            ),
                        ),
                        class_name="bg-[#1a1a2e] border-b border-white/10",
                    ),
                    rx.el.tbody(
                        rx.foreach(
                            DashboardState.filtered_transactions_enriched,
                            transaction_row,
                        ),
                        class_name="divide-y divide-white/5",
                    ),
                    class_name="min-w-full divide-y divide-white/5",
                ),
                class_name="overflow-x-auto rounded-xl border border-white/5",
            ),
            rx.el.div(
                rx.icon("inbox", class_name="w-12 h-12 text-gray-600 mb-2"),
                rx.el.p(
                    "Nenhuma transação encontrada para este mês.",
                    class_name="text-gray-500",
                ),
                class_name="flex flex-col items-center justify-center py-12 bg-[#16213e] rounded-xl border border-white/5",
            ),
        ),
        class_name="bg-[#16213e] p-6 rounded-2xl border border-white/5 w-full mt-6",
    )


def form_field(label: str, component: rx.Component) -> rx.Component:
    return rx.el.div(
        rx.el.label(label, class_name="block text-sm font-medium text-gray-400 mb-1"),
        component,
        class_name="mb-4",
    )


def transaction_form_modal() -> rx.Component:
    return rx.dialog.root(
        rx.dialog.content(
            rx.dialog.title(
                rx.cond(
                    DashboardState.form_mode == "add",
                    "Nova Transação",
                    "Editar Transação",
                ),
                class_name="text-xl font-bold text-white mb-4",
            ),
            rx.el.form(
                form_field(
                    "Tipo",
                    rx.el.div(
                        rx.el.label(
                            rx.el.input(
                                type="radio",
                                name="type",
                                value="income",
                                checked=DashboardState.form_type == "income",
                                on_click=lambda: DashboardState.set_form_type("income"),
                                class_name="mr-2",
                            ),
                            "Receita",
                            class_name="flex items-center mr-4 text-white cursor-pointer",
                        ),
                        rx.el.label(
                            rx.el.input(
                                type="radio",
                                name="type",
                                value="expense",
                                checked=DashboardState.form_type == "expense",
                                on_click=lambda: DashboardState.set_form_type(
                                    "expense"
                                ),
                                class_name="mr-2",
                            ),
                            "Despesa",
                            class_name="flex items-center text-white cursor-pointer",
                        ),
                        class_name="flex items-center",
                    ),
                ),
                form_field(
                    "Data",
                    rx.el.input(
                        type="date",
                        name="date",
                        default_value=DashboardState.form_date,
                        class_name="w-full bg-[#1a1a2e] border border-white/10 rounded-lg p-2 text-white focus:outline-none focus:border-[#5865F2]",
                    ),
                ),
                form_field(
                    "Categoria",
                    rx.el.select(
                        rx.el.option("Selecione uma categoria", value=""),
                        rx.foreach(
                            DashboardState.form_category_options,
                            lambda c: rx.el.option(c.name, value=c.id),
                        ),
                        name="category_id",
                        value=DashboardState.form_category_id,
                        on_change=DashboardState.set_form_category_id,
                        class_name="w-full bg-[#1a1a2e] border border-white/10 rounded-lg p-2 text-white focus:outline-none focus:border-[#5865F2]",
                    ),
                ),
                form_field(
                    "Descrição",
                    rx.el.input(
                        name="description",
                        default_value=DashboardState.form_description,
                        placeholder="Ex: Compras de Supermercado",
                        class_name="w-full bg-[#1a1a2e] border border-white/10 rounded-lg p-2 text-white focus:outline-none focus:border-[#5865F2]",
                    ),
                ),
                form_field(
                    "Valor (R$)",
                    rx.el.input(
                        type="number",
                        step="0.01",
                        name="amount",
                        default_value=DashboardState.form_amount,
                        placeholder="0.00",
                        class_name="w-full bg-[#1a1a2e] border border-white/10 rounded-lg p-2 text-white focus:outline-none focus:border-[#5865F2]",
                    ),
                ),
                rx.el.div(
                    rx.el.button(
                        "Cancelar",
                        type="button",
                        on_click=DashboardState.close_transaction_modal,
                        class_name="px-4 py-2 text-gray-400 hover:text-white transition-colors",
                    ),
                    rx.el.button(
                        "Salvar",
                        type="submit",
                        class_name="px-4 py-2 bg-[#5865F2] hover:bg-[#4752c4] text-white rounded-lg transition-colors",
                    ),
                    class_name="flex justify-end gap-2 mt-6",
                ),
                on_submit=DashboardState.handle_transaction_submit,
                reset_on_submit=False,
            ),
            class_name="bg-[#16213e] border border-white/10 p-6 rounded-xl max-w-md w-full fixed top-1/2 left-1/2 transform -translate-x-1/2 -translate-y-1/2",
        ),
        open=DashboardState.is_form_open,
        on_open_change=DashboardState.set_is_form_open,
    )


def delete_confirmation_alert() -> rx.Component:
    return rx.alert_dialog.root(
        rx.alert_dialog.content(
            rx.alert_dialog.title(
                "Excluir Transação", class_name="text-white text-lg font-bold"
            ),
            rx.alert_dialog.description(
                "Tem certeza que deseja excluir esta transação? Esta ação não pode ser desfeita.",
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
                        on_click=DashboardState.confirm_delete_transaction,
                        class_name="px-4 py-2 bg-red-500 hover:bg-red-600 text-white rounded-lg transition-colors ml-2",
                    )
                ),
                class_name="flex justify-end",
            ),
            class_name="bg-[#16213e] border border-white/10 p-6 rounded-xl max-w-sm w-full fixed top-1/2 left-1/2 transform -translate-x-1/2 -translate-y-1/2",
        ),
        open=DashboardState.is_delete_alert_open,
    )