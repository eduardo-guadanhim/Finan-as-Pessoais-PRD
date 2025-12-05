import reflex as rx
from app.states.dashboard_state import DashboardState


def header() -> rx.Component:
    return rx.el.header(
        rx.el.div(
            rx.el.h1(
                "Dashboard Finanças Pessoais", class_name="text-xl font-bold text-white"
            ),
            rx.el.div(
                rx.el.span(
                    f"Dados de {DashboardState.selected_year}",
                    class_name="text-sm text-gray-400",
                ),
                class_name="flex flex-col",
            ),
            class_name="flex flex-col gap-1",
        ),
        rx.el.div(
            rx.el.button(
                rx.icon("plus", class_name="w-5 h-5"),
                rx.el.span("Nova Transação"),
                on_click=DashboardState.open_add_transaction_modal,
                class_name="flex items-center gap-2 bg-[#5865F2] hover:bg-[#4752c4] text-white px-4 py-2 rounded-lg text-sm font-medium transition-colors shadow-lg shadow-indigo-500/20",
            ),
            rx.el.div(
                rx.image(
                    src=f"https://api.dicebear.com/9.x/notionists/svg?seed=Alex",
                    class_name="w-10 h-10 rounded-full bg-[#2a2a40] p-0.5",
                ),
                class_name="ml-4 border-l border-white/10 pl-4",
            ),
            class_name="flex items-center",
        ),
        class_name="h-20 border-b border-white/5 px-8 flex items-center justify-between bg-[#1a1a2e] sticky top-0 z-10",
    )