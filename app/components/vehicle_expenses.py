import reflex as rx
from app.states.vehicle_state import VehicleState


def vehicle_stats_cards(vehicle_id: int) -> rx.Component:
    """Display statistics cards for a specific vehicle."""
    stats = VehicleState.vehicle_stats[vehicle_id]
    return rx.el.div(
        rx.el.div(
            rx.el.h4(
                "Total Investido", class_name="text-gray-400 text-xs font-medium mb-1"
            ),
            rx.el.p(
                stats["formatted_total_invested"],
                class_name="text-white font-bold text-lg",
            ),
            class_name="bg-[#1a1a2e] p-3 rounded-xl border border-white/5",
        ),
        rx.el.div(
            rx.el.h4(
                "Custo Médio/Mês", class_name="text-gray-400 text-xs font-medium mb-1"
            ),
            rx.el.p(
                stats["formatted_avg_monthly"],
                class_name="text-white font-bold text-lg",
            ),
            class_name="bg-[#1a1a2e] p-3 rounded-xl border border-white/5",
        ),
        rx.el.div(
            rx.el.h4(
                "Última Despesa", class_name="text-gray-400 text-xs font-medium mb-1"
            ),
            rx.el.p(
                stats["last_expense_date"], class_name="text-white font-bold text-lg"
            ),
            class_name="bg-[#1a1a2e] p-3 rounded-xl border border-white/5",
        ),
        class_name="grid grid-cols-3 gap-4 mb-6",
    )


def vehicle_charts(vehicle_id: int) -> rx.Component:
    """Charts for vehicle expenses."""
    charts = VehicleState.vehicle_charts_data[vehicle_id]
    return rx.el.div(
        rx.el.div(
            rx.el.h4(
                "Tendência de Custos (6 Meses)",
                class_name="text-gray-400 text-xs font-bold mb-4 uppercase tracking-wider",
            ),
            rx.recharts.area_chart(
                rx.recharts.cartesian_grid(
                    stroke_dasharray="3 3", vertical=False, stroke="#333"
                ),
                rx.el.svg.defs(
                    rx.el.svg.linear_gradient(
                        rx.el.svg.stop(
                            offset="5%", stop_color="#5865F2", stop_opacity=0.3
                        ),
                        rx.el.svg.stop(
                            offset="95%", stop_color="#5865F2", stop_opacity=0
                        ),
                        id="colorVehicleExp",
                        x1="0",
                        y1="0",
                        x2="0",
                        y2="1",
                    )
                ),
                rx.recharts.x_axis(
                    data_key="name",
                    stroke="#666",
                    tick_size=0,
                    dy=10,
                    custom_attrs={"fontSize": "10px"},
                ),
                rx.recharts.y_axis(hide=True),
                rx.recharts.tooltip(
                    content_style={
                        "backgroundColor": "#1a1a2e",
                        "borderColor": "#333",
                        "color": "white",
                    }
                ),
                rx.recharts.area(
                    data_key="value",
                    type_="monotone",
                    stroke="#5865F2",
                    fill="url(#colorVehicleExp)",
                    stroke_width=2,
                ),
                data=charts["trend"],
                width="100%",
                height=150,
            ),
            class_name="bg-[#1a1a2e] p-4 rounded-xl border border-white/5",
        ),
        rx.el.div(
            rx.el.h4(
                "Despesas por Categoria",
                class_name="text-gray-400 text-xs font-bold mb-4 uppercase tracking-wider",
            ),
            rx.el.div(
                rx.recharts.pie_chart(
                    rx.recharts.pie(
                        data=charts["pie"],
                        data_key="value",
                        name_key="name",
                        cx="50%",
                        cy="50%",
                        inner_radius=30,
                        outer_radius=50,
                        padding_angle=2,
                        stroke="none",
                        stroke_width=0,
                    ),
                    rx.recharts.tooltip(
                        content_style={
                            "backgroundColor": "#1a1a2e",
                            "borderColor": "#333",
                            "color": "white",
                        }
                    ),
                    width="100%",
                    height=150,
                ),
                class_name="flex items-center justify-center",
            ),
            class_name="bg-[#1a1a2e] p-4 rounded-xl border border-white/5",
        ),
        class_name="grid grid-cols-1 md:grid-cols-2 gap-4 mb-6",
    )


def expense_type_icon(exp_type: str) -> rx.Component:
    return rx.match(
        exp_type,
        ("Combustível", rx.icon("fuel", class_name="w-4 h-4 text-[#FFD700]")),
        ("Manutenção", rx.icon("wrench", class_name="w-4 h-4 text-[#FF6B6B]")),
        ("Seguro", rx.icon("shield", class_name="w-4 h-4 text-[#5865F2]")),
        ("IPVA", rx.icon("file-text", class_name="w-4 h-4 text-[#DA70D6]")),
        ("Lavagem", rx.icon("droplets", class_name="w-4 h-4 text-[#4ECDC4]")),
        rx.icon("dollar-sign", class_name="w-4 h-4 text-gray-400"),
    )


def expense_item(expense: dict) -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.div(
                expense_type_icon(expense["expense_type"]),
                class_name="w-8 h-8 rounded-full bg-white/5 flex items-center justify-center mr-3",
            ),
            rx.el.div(
                rx.el.span(
                    expense["expense_type"],
                    class_name="text-white text-sm font-medium block",
                ),
                rx.el.span(expense["date"], class_name="text-gray-500 text-xs"),
                class_name="flex flex-col",
            ),
            class_name="flex items-center",
        ),
        rx.el.div(
            rx.el.span(
                expense["formatted_amount"], class_name="text-white text-sm font-bold"
            ),
            rx.el.div(
                rx.el.button(
                    rx.icon("pencil", class_name="w-3 h-3"),
                    on_click=VehicleState.open_edit_expense_modal(expense),
                    class_name="p-1 hover:text-[#5865F2] transition-colors",
                ),
                rx.el.button(
                    rx.icon("trash-2", class_name="w-3 h-3"),
                    on_click=VehicleState.open_delete_expense_alert(expense["id"]),
                    class_name="p-1 hover:text-red-500 transition-colors ml-1",
                ),
                class_name="flex justify-end mt-1 opacity-0 group-hover:opacity-100 transition-opacity",
            ),
            class_name="flex flex-col items-end",
        ),
        class_name="flex justify-between items-start py-3 border-b border-white/5 last:border-0 group",
    )


def vehicle_expenses_list(vehicle_id: int) -> rx.Component:
    return rx.el.div(
        rx.el.h4(
            "Histórico de Despesas",
            class_name="text-gray-400 text-xs font-bold mb-4 uppercase tracking-wider mt-2",
        ),
        rx.cond(
            VehicleState.vehicle_expenses_grouped[vehicle_id].length() > 0,
            rx.el.div(
                rx.foreach(
                    VehicleState.vehicle_expenses_grouped[vehicle_id], expense_item
                ),
                class_name="flex flex-col max-h-[300px] overflow-y-auto pr-2",
            ),
            rx.el.div(
                rx.el.p(
                    "Nenhuma despesa registrada.",
                    class_name="text-gray-500 text-sm italic text-center py-4",
                )
            ),
        ),
        class_name="animate-in fade-in slide-in-from-top-2 duration-300",
    )


def vehicle_expense_form() -> rx.Component:
    return rx.dialog.root(
        rx.dialog.content(
            rx.dialog.title(
                rx.cond(
                    VehicleState.expense_form_mode == "add",
                    "Nova Despesa",
                    "Editar Despesa",
                ),
                class_name="text-xl font-bold text-white mb-4",
            ),
            rx.el.form(
                rx.el.div(
                    rx.el.div(
                        rx.el.label(
                            "Tipo",
                            class_name="block text-sm font-medium text-gray-400 mb-1",
                        ),
                        rx.el.select(
                            rx.foreach(
                                VehicleState.vehicle_expense_categories,
                                lambda c: rx.el.option(c, value=c),
                            ),
                            name="expense_type",
                            value=VehicleState.expense_form_type,
                            on_change=VehicleState.set_expense_form_type,
                            class_name="w-full bg-[#1a1a2e] border border-white/10 rounded-lg p-2 text-white focus:outline-none focus:border-[#5865F2]",
                        ),
                        class_name="mb-4",
                    ),
                    rx.el.div(
                        rx.el.label(
                            "Data",
                            class_name="block text-sm font-medium text-gray-400 mb-1",
                        ),
                        rx.el.input(
                            type="date",
                            name="date",
                            default_value=VehicleState.expense_form_date,
                            class_name="w-full bg-[#1a1a2e] border border-white/10 rounded-lg p-2 text-white focus:outline-none focus:border-[#5865F2]",
                        ),
                        class_name="mb-4",
                    ),
                    class_name="grid grid-cols-2 gap-4",
                ),
                rx.el.div(
                    rx.el.div(
                        rx.el.label(
                            "Valor (R$)",
                            class_name="block text-sm font-medium text-gray-400 mb-1",
                        ),
                        rx.el.input(
                            type="number",
                            step="0.01",
                            name="amount",
                            default_value=VehicleState.expense_form_amount,
                            placeholder="0.00",
                            class_name="w-full bg-[#1a1a2e] border border-white/10 rounded-lg p-2 text-white focus:outline-none focus:border-[#5865F2]",
                        ),
                        class_name="mb-4",
                    ),
                    rx.el.div(
                        rx.el.label(
                            "Odômetro (km)",
                            class_name="block text-sm font-medium text-gray-400 mb-1",
                        ),
                        rx.el.input(
                            type="number",
                            step="0.1",
                            name="odometer",
                            default_value=VehicleState.expense_form_odometer,
                            placeholder="0.0",
                            class_name="w-full bg-[#1a1a2e] border border-white/10 rounded-lg p-2 text-white focus:outline-none focus:border-[#5865F2]",
                        ),
                        class_name="mb-4",
                    ),
                    class_name="grid grid-cols-2 gap-4",
                ),
                rx.cond(
                    VehicleState.expense_form_type == "Combustível",
                    rx.el.div(
                        rx.el.label(
                            "Litros (opcional)",
                            class_name="block text-sm font-medium text-gray-400 mb-1",
                        ),
                        rx.el.input(
                            type="number",
                            step="0.01",
                            name="liters",
                            default_value=VehicleState.expense_form_liters,
                            placeholder="0.00",
                            class_name="w-full bg-[#1a1a2e] border border-white/10 rounded-lg p-2 text-white focus:outline-none focus:border-[#5865F2]",
                        ),
                        class_name="mb-4 animate-in fade-in slide-in-from-top-1",
                    ),
                ),
                rx.el.div(
                    rx.el.label(
                        "Descrição",
                        class_name="block text-sm font-medium text-gray-400 mb-1",
                    ),
                    rx.el.input(
                        name="description",
                        default_value=VehicleState.expense_form_description,
                        placeholder="Ex: Abastecimento Posto X",
                        class_name="w-full bg-[#1a1a2e] border border-white/10 rounded-lg p-2 text-white focus:outline-none focus:border-[#5865F2]",
                    ),
                    class_name="mb-4",
                ),
                rx.el.div(
                    rx.el.button(
                        "Cancelar",
                        type="button",
                        on_click=VehicleState.close_expense_modal,
                        class_name="px-4 py-2 text-gray-400 hover:text-white transition-colors",
                    ),
                    rx.el.button(
                        "Salvar",
                        type="submit",
                        class_name="px-4 py-2 bg-[#5865F2] hover:bg-[#4752c4] text-white rounded-lg transition-colors",
                    ),
                    class_name="flex justify-end gap-2 mt-6",
                ),
                on_submit=VehicleState.handle_expense_submit,
                reset_on_submit=False,
            ),
            class_name="bg-[#16213e] border border-white/10 p-6 rounded-xl max-w-md w-full fixed top-1/2 left-1/2 transform -translate-x-1/2 -translate-y-1/2 z-50",
        ),
        open=VehicleState.is_expense_form_open,
        on_open_change=VehicleState.set_is_expense_form_open,
    )


def delete_expense_alert() -> rx.Component:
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
                        on_click=VehicleState.confirm_delete_expense,
                        class_name="px-4 py-2 bg-red-500 hover:bg-red-600 text-white rounded-lg transition-colors ml-2",
                    )
                ),
                class_name="flex justify-end",
            ),
            class_name="bg-[#16213e] border border-white/10 p-6 rounded-xl max-w-sm w-full fixed top-1/2 left-1/2 transform -translate-x-1/2 -translate-y-1/2 z-50",
        ),
        open=VehicleState.is_expense_delete_alert_open,
    )