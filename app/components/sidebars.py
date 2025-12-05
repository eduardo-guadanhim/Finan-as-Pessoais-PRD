import reflex as rx
from app.states.dashboard_state import DashboardState


def year_item(year: int) -> rx.Component:
    """Sidebar item for a year."""
    return rx.el.button(
        rx.el.span(year, class_name="font-bold text-sm"),
        on_click=lambda: DashboardState.set_year(year),
        class_name=rx.cond(
            DashboardState.selected_year == year,
            "w-12 h-12 rounded-xl bg-[#5865F2] text-white flex items-center justify-center shadow-lg shadow-indigo-500/20 transition-all duration-200",
            "w-12 h-12 rounded-xl bg-transparent text-gray-400 hover:bg-white/5 hover:text-white flex items-center justify-center transition-all duration-200",
        ),
    )


def month_item(month: dict) -> rx.Component:
    """Sidebar item for a month."""
    return rx.el.button(
        rx.el.div(
            rx.el.span(month["short"], class_name="font-medium"),
            class_name="flex items-center gap-3",
        ),
        on_click=lambda: DashboardState.set_month(month["id"]),
        class_name=rx.cond(
            DashboardState.selected_month == month["id"],
            "w-full px-4 py-3 rounded-xl bg-[#5865F2] text-white text-sm transition-all duration-200 flex items-center shadow-md",
            "w-full px-4 py-3 rounded-xl text-gray-400 hover:bg-white/5 hover:text-white text-sm transition-all duration-200 flex items-center",
        ),
    )


def nav_item(icon: str, url: str, is_active_regex: str) -> rx.Component:
    """A navigation item for the main sidebar."""
    current_path = rx.State.router.page.path
    is_active = rx.cond(url == "/", current_path == "/", current_path == url)
    return rx.el.a(
        rx.icon(
            icon,
            class_name=rx.cond(
                is_active,
                "w-6 h-6 text-[#5865F2]",
                "w-6 h-6 text-gray-400 group-hover:text-white transition-colors",
            ),
        ),
        href=url,
        class_name=rx.cond(
            is_active,
            "w-12 h-12 flex items-center justify-center rounded-xl bg-[#5865F2]/10 transition-all mb-4",
            "w-12 h-12 flex items-center justify-center rounded-xl hover:bg-white/5 transition-all mb-4 group",
        ),
    )


def left_sidebar() -> rx.Component:
    """The main left sidebar with navigation and years."""
    return rx.el.aside(
        rx.el.div(
            rx.icon("wallet", class_name="w-8 h-8 text-[#5865F2]"),
            class_name="h-20 flex items-center justify-center border-b border-white/5 w-full mb-6",
        ),
        rx.el.div(
            nav_item("layout-dashboard", "/", "^"),
            nav_item("credit-card", "/cards", "cards"),
            nav_item("truck", "/vehicles", "vehicles"),
            class_name="flex flex-col items-center w-full border-b border-white/5 pb-4 mb-4 px-2",
        ),
        rx.el.div(
            rx.foreach(DashboardState.years, year_item),
            class_name="flex flex-col items-center gap-4 py-8 w-full",
        ),
        class_name="w-20 bg-[#16213e] flex flex-col items-center border-r border-white/5 h-full shrink-0 z-20",
    )


def sub_sidebar() -> rx.Component:
    """The secondary sidebar with months."""
    return rx.el.aside(
        rx.el.div(
            rx.el.span(
                "Período",
                class_name="text-gray-400 text-xs font-bold uppercase tracking-wider",
            ),
            class_name="h-20 flex items-center px-6 border-b border-white/5",
        ),
        rx.el.div(
            rx.foreach(DashboardState.months, month_item),
            class_name="flex flex-col gap-2 p-4 overflow-y-auto scrollbar-none",
        ),
        class_name="w-48 bg-[#16213e]/50 backdrop-blur-sm border-r border-white/5 h-full shrink-0 hidden md:flex flex-col",
    )