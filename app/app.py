import reflex as rx
from app.states.dashboard_state import DashboardState
from app.components.sidebars import left_sidebar, sub_sidebar
from app.components.header import header
from app.components.charts import (
    sparkline,
    pie_chart_card,
    monthly_analysis_chart,
    expenses_detail_chart,
    annual_participation_gauges,
    income_expenses_area_chart,
)
from app.components.transactions import (
    transaction_list,
    transaction_form_modal,
    delete_confirmation_alert,
)
from app.components.credit_cards import cards_list
from app.states.credit_card_state import CreditCardState


def dashboard_grid() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.div(
                rx.el.div(
                    rx.el.h3(
                        "Saldo do Mês", class_name="text-gray-400 text-sm font-medium"
                    ),
                    rx.el.p(
                        f"R$ {DashboardState.monthly_balance:,.0f}".replace(",", "."),
                        class_name=rx.cond(
                            DashboardState.monthly_balance >= 0,
                            "text-2xl font-bold text-[#2ECC71] mt-1",
                            "text-2xl font-bold text-[#FF6B6B] mt-1",
                        ),
                    ),
                    class_name="mb-4",
                ),
                sparkline(DashboardState.monthly_balance_history, "#5865F2", "#5865F2"),
                class_name="bg-[#16213e] p-6 rounded-2xl border border-white/5 flex flex-col justify-between overflow-hidden",
            ),
            rx.el.div(
                rx.el.div(
                    rx.el.h3(
                        "Despesas do Mês",
                        class_name="text-gray-400 text-sm font-medium",
                    ),
                    rx.el.p(
                        f"R$ {DashboardState.monthly_expenses:,.0f}".replace(",", "."),
                        class_name="text-2xl font-bold text-[#DA70D6] mt-1",
                    ),
                    class_name="mb-4",
                ),
                sparkline(
                    DashboardState.monthly_expenses_history, "#DA70D6", "#DA70D6"
                ),
                class_name="bg-[#16213e] p-6 rounded-2xl border border-white/5 flex flex-col justify-between overflow-hidden",
            ),
            pie_chart_card("Despesas no Mês", DashboardState.expenses_pie_data_month),
            pie_chart_card("Despesas no Ano", DashboardState.expenses_pie_data_year),
            class_name="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-6 h-[240px]",
        ),
        rx.el.div(
            monthly_analysis_chart(),
            expenses_detail_chart(),
            class_name="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6",
        ),
        rx.el.div(annual_participation_gauges(), class_name="mb-6"),
        rx.el.div(income_expenses_area_chart(), class_name="mb-6"),
        rx.el.div(transaction_list(), class_name="mb-6"),
        class_name="flex flex-col w-full pb-10",
    )


def index() -> rx.Component:
    return rx.el.div(
        transaction_form_modal(),
        delete_confirmation_alert(),
        rx.el.div(left_sidebar(), sub_sidebar(), class_name="flex h-full shrink-0"),
        rx.el.div(
            header(),
            rx.el.main(
                rx.cond(
                    DashboardState.is_loading,
                    rx.el.div(
                        rx.spinner(size="3", color="#5865F2"),
                        rx.el.p(
                            "Carregando dados financeiros...",
                            class_name="text-gray-400 mt-4 text-sm animate-pulse",
                        ),
                        class_name="flex flex-col items-center justify-center h-full w-full",
                    ),
                    rx.el.div(
                        dashboard_grid(),
                        class_name="p-8 overflow-y-auto h-[calc(100vh-5rem)]",
                    ),
                ),
                class_name="flex-1 flex flex-col min-w-0 bg-[#1a1a2e] relative",
            ),
            class_name="flex flex-col flex-1 min-w-0 h-full",
        ),
        class_name="flex h-screen w-screen bg-[#1a1a2e] text-white overflow-hidden font-['Inter']",
    )


def cards_page() -> rx.Component:
    return rx.el.div(
        rx.el.div(left_sidebar(), sub_sidebar(), class_name="flex h-full shrink-0"),
        rx.el.div(
            header(),
            rx.el.main(
                rx.el.div(
                    cards_list(), class_name="p-8 overflow-y-auto h-[calc(100vh-5rem)]"
                ),
                class_name="flex-1 flex flex-col min-w-0 bg-[#1a1a2e] relative",
            ),
            class_name="flex flex-col flex-1 min-w-0 h-full",
        ),
        class_name="flex h-screen w-screen bg-[#1a1a2e] text-white overflow-hidden font-['Inter']",
    )


from app.components.vehicles import vehicles_list
from app.states.vehicle_state import VehicleState


def vehicles_page() -> rx.Component:
    return rx.el.div(
        rx.el.div(left_sidebar(), sub_sidebar(), class_name="flex h-full shrink-0"),
        rx.el.div(
            header(),
            rx.el.main(
                rx.el.div(
                    vehicles_list(),
                    class_name="p-8 overflow-y-auto h-[calc(100vh-5rem)]",
                ),
                class_name="flex-1 flex flex-col min-w-0 bg-[#1a1a2e] relative",
            ),
            class_name="flex flex-col flex-1 min-w-0 h-full",
        ),
        class_name="flex h-screen w-screen bg-[#1a1a2e] text-white overflow-hidden font-['Inter']",
    )


app = rx.App(
    theme=rx.theme(appearance="light"),
    stylesheets=[
        "https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap"
    ],
)
app.add_page(index, route="/", on_load=DashboardState.on_load)
app.add_page(
    cards_page,
    route="/cards",
    on_load=[DashboardState.on_load, CreditCardState.on_load],
)
app.add_page(
    vehicles_page,
    route="/vehicles",
    on_load=[DashboardState.on_load, VehicleState.on_load],
)