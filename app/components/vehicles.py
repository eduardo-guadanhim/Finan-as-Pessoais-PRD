import reflex as rx
from app.states.vehicle_state import VehicleState
from app.models import Vehicle
from app.components.vehicle_expenses import (
    vehicle_stats_cards,
    vehicle_charts,
    vehicle_expenses_list,
)


def vehicle_icon(type_val: str) -> rx.Component:
    """Return an icon based on vehicle type."""
    return rx.match(
        type_val,
        ("Moto", rx.icon("bike", class_name="w-8 h-8 text-white/80")),
        ("Caminhão", rx.icon("truck", class_name="w-8 h-8 text-white/80")),
        ("Van", rx.icon("truck", class_name="w-8 h-8 text-white/80")),
        rx.icon("car-front", class_name="w-8 h-8 text-white/80"),
    )


def vehicle_card(vehicle: Vehicle) -> rx.Component:
    """Visual card for a vehicle."""
    return rx.el.div(
        rx.el.div(
            rx.el.div(
                vehicle_icon(vehicle.vehicle_type),
                class_name="w-14 h-14 rounded-xl flex items-center justify-center shadow-lg mb-4",
                style={"backgroundColor": vehicle.color},
            ),
            rx.el.div(
                rx.el.button(
                    rx.icon("pencil", class_name="w-5 h-5"),
                    on_click=VehicleState.open_edit_modal(vehicle),
                    class_name="p-2 bg-white/10 hover:bg-white/20 rounded-full text-white transition-colors",
                ),
                rx.el.button(
                    rx.icon("trash-2", class_name="w-5 h-5"),
                    on_click=VehicleState.open_delete_alert(vehicle.id),
                    class_name="p-2 bg-white/10 hover:bg-red-500/50 rounded-full text-white transition-colors ml-2",
                ),
                class_name="flex opacity-0 group-hover:opacity-100 transition-opacity absolute top-4 right-4",
            ),
            class_name="flex justify-between items-start relative",
        ),
        rx.el.div(
            rx.el.h3(vehicle.name, class_name="text-xl font-bold text-white mb-1"),
            rx.el.p(
                f"{vehicle.brand} {vehicle.model}",
                class_name="text-sm text-gray-400 mb-4",
            ),
            rx.el.div(
                rx.el.div(
                    rx.el.span(
                        "Ano",
                        class_name="text-[10px] text-gray-500 uppercase font-bold",
                    ),
                    rx.el.p(vehicle.year, class_name="text-sm text-white font-medium"),
                    class_name="flex flex-col",
                ),
                rx.el.div(
                    rx.el.span(
                        "Placa",
                        class_name="text-[10px] text-gray-500 uppercase font-bold",
                    ),
                    rx.el.p(
                        vehicle.license_plate,
                        class_name="text-sm text-white font-medium font-mono",
                    ),
                    class_name="flex flex-col",
                ),
                rx.el.div(
                    rx.el.span(
                        "Odômetro",
                        class_name="text-[10px] text-gray-500 uppercase font-bold",
                    ),
                    rx.el.p(
                        f"{vehicle.current_odometer:,.0f} km".replace(",", "."),
                        class_name="text-sm text-white font-medium",
                    ),
                    class_name="flex flex-col items-end",
                ),
                class_name="grid grid-cols-3 gap-2 border-t border-white/10 pt-4",
            ),
        ),
        rx.el.div(
            rx.el.button(
                rx.icon("plus", class_name="w-4 h-4 mr-2"),
                "Adicionar Despesa",
                on_click=VehicleState.open_expense_modal(vehicle.id),
                class_name="flex-1 bg-[#5865F2]/10 hover:bg-[#5865F2]/20 text-[#5865F2] text-sm font-bold py-2 rounded-lg transition-colors flex items-center justify-center",
            ),
            rx.el.button(
                rx.cond(
                    VehicleState.expanded_vehicle_id == vehicle.id,
                    "Ocultar Detalhes",
                    "Ver Detalhes",
                ),
                on_click=VehicleState.toggle_vehicle_details(vehicle.id),
                class_name="flex-1 bg-white/5 hover:bg-white/10 text-gray-300 text-sm font-medium py-2 rounded-lg transition-colors ml-2",
            ),
            class_name="flex mt-4 mb-2",
        ),
        rx.cond(
            VehicleState.expanded_vehicle_id == vehicle.id,
            rx.el.div(
                rx.el.div(class_name="h-px bg-white/5 w-full my-4"),
                vehicle_stats_cards(vehicle.id),
                vehicle_charts(vehicle.id),
                vehicle_expenses_list(vehicle.id),
            ),
        ),
        class_name="bg-[#16213e] p-6 rounded-2xl border border-white/5 relative group hover:border-[#5865F2]/50 transition-colors",
    )


def add_vehicle_button() -> rx.Component:
    return rx.el.button(
        rx.el.div(
            rx.icon("plus", class_name="w-8 h-8 text-gray-400 mb-2"),
            rx.el.span(
                "Adicionar Novo Veículo", class_name="text-gray-400 font-medium"
            ),
            class_name="flex flex-col items-center",
        ),
        on_click=VehicleState.open_add_modal,
        class_name="w-full h-full min-h-[200px] rounded-2xl border-2 border-dashed border-white/10 hover:border-[#5865F2]/50 hover:bg-[#5865F2]/5 flex items-center justify-center transition-all cursor-pointer group",
    )


def vehicle_form_field(label: str, component: rx.Component) -> rx.Component:
    return rx.el.div(
        rx.el.label(label, class_name="block text-sm font-medium text-gray-400 mb-1"),
        component,
        class_name="mb-4",
    )


def vehicle_form_modal() -> rx.Component:
    return rx.dialog.root(
        rx.dialog.content(
            rx.dialog.title(
                rx.cond(
                    VehicleState.form_mode == "add", "Novo Veículo", "Editar Veículo"
                ),
                class_name="text-xl font-bold text-white mb-4",
            ),
            rx.el.form(
                vehicle_form_field(
                    "Apelido do Veículo",
                    rx.el.input(
                        name="name",
                        default_value=VehicleState.form_name,
                        placeholder="Ex: Meu Carro",
                        class_name="w-full bg-[#1a1a2e] border border-white/10 rounded-lg p-2 text-white focus:outline-none focus:border-[#5865F2]",
                    ),
                ),
                rx.el.div(
                    vehicle_form_field(
                        "Marca",
                        rx.el.input(
                            name="brand",
                            default_value=VehicleState.form_brand,
                            placeholder="Ex: Honda",
                            class_name="w-full bg-[#1a1a2e] border border-white/10 rounded-lg p-2 text-white focus:outline-none focus:border-[#5865F2]",
                        ),
                    ),
                    vehicle_form_field(
                        "Modelo",
                        rx.el.input(
                            name="model",
                            default_value=VehicleState.form_model,
                            placeholder="Ex: Civic",
                            class_name="w-full bg-[#1a1a2e] border border-white/10 rounded-lg p-2 text-white focus:outline-none focus:border-[#5865F2]",
                        ),
                    ),
                    class_name="grid grid-cols-2 gap-4",
                ),
                rx.el.div(
                    vehicle_form_field(
                        "Ano",
                        rx.el.input(
                            name="year",
                            type="number",
                            default_value=VehicleState.form_year,
                            placeholder="2024",
                            class_name="w-full bg-[#1a1a2e] border border-white/10 rounded-lg p-2 text-white focus:outline-none focus:border-[#5865F2]",
                        ),
                    ),
                    vehicle_form_field(
                        "Placa",
                        rx.el.input(
                            name="license_plate",
                            default_value=VehicleState.form_license_plate,
                            placeholder="ABC-1234",
                            class_name="w-full bg-[#1a1a2e] border border-white/10 rounded-lg p-2 text-white focus:outline-none focus:border-[#5865F2] uppercase",
                        ),
                    ),
                    class_name="grid grid-cols-2 gap-4",
                ),
                rx.el.div(
                    vehicle_form_field(
                        "Tipo",
                        rx.el.select(
                            rx.el.option("Carro", value="Carro"),
                            rx.el.option("Moto", value="Moto"),
                            rx.el.option("Caminhão", value="Caminhão"),
                            rx.el.option("Van", value="Van"),
                            name="vehicle_type",
                            value=VehicleState.form_vehicle_type,
                            on_change=VehicleState.set_form_vehicle_type,
                            class_name="w-full bg-[#1a1a2e] border border-white/10 rounded-lg p-2 text-white focus:outline-none focus:border-[#5865F2]",
                        ),
                    ),
                    vehicle_form_field(
                        "Cor Identificação",
                        rx.el.div(
                            rx.foreach(
                                [
                                    "#E74C3C",
                                    "#3498DB",
                                    "#2ECC71",
                                    "#F1C40F",
                                    "#9B59B6",
                                    "#34495E",
                                    "#95A5A6",
                                    "#ECF0F1",
                                ],
                                lambda c: rx.el.div(
                                    on_click=lambda: VehicleState.set_form_color(c),
                                    class_name=rx.cond(
                                        VehicleState.form_color == c,
                                        "w-8 h-8 rounded-full cursor-pointer ring-2 ring-white ring-offset-2 ring-offset-[#1a1a2e]",
                                        "w-8 h-8 rounded-full cursor-pointer hover:scale-110 transition-transform",
                                    ),
                                    style={"backgroundColor": c},
                                ),
                            ),
                            class_name="flex flex-wrap gap-3 mt-2",
                        ),
                    ),
                    class_name="grid grid-cols-2 gap-4",
                ),
                rx.el.div(
                    vehicle_form_field(
                        "Data Compra",
                        rx.el.input(
                            name="purchase_date",
                            type="date",
                            default_value=VehicleState.form_purchase_date,
                            class_name="w-full bg-[#1a1a2e] border border-white/10 rounded-lg p-2 text-white focus:outline-none focus:border-[#5865F2]",
                        ),
                    ),
                    vehicle_form_field(
                        "Valor Compra (R$)",
                        rx.el.input(
                            name="purchase_price",
                            type="number",
                            step="0.01",
                            default_value=VehicleState.form_purchase_price,
                            placeholder="0.00",
                            class_name="w-full bg-[#1a1a2e] border border-white/10 rounded-lg p-2 text-white focus:outline-none focus:border-[#5865F2]",
                        ),
                    ),
                    class_name="grid grid-cols-2 gap-4",
                ),
                vehicle_form_field(
                    "Odômetro Atual (km)",
                    rx.el.input(
                        name="current_odometer",
                        type="number",
                        step="0.1",
                        default_value=VehicleState.form_current_odometer,
                        placeholder="0.0",
                        class_name="w-full bg-[#1a1a2e] border border-white/10 rounded-lg p-2 text-white focus:outline-none focus:border-[#5865F2]",
                    ),
                ),
                rx.el.div(
                    rx.el.button(
                        "Cancelar",
                        type="button",
                        on_click=VehicleState.close_modal,
                        class_name="px-4 py-2 text-gray-400 hover:text-white transition-colors",
                    ),
                    rx.el.button(
                        "Salvar",
                        type="submit",
                        class_name="px-4 py-2 bg-[#5865F2] hover:bg-[#4752c4] text-white rounded-lg transition-colors",
                    ),
                    class_name="flex justify-end gap-2 mt-6",
                ),
                on_submit=VehicleState.handle_submit,
                reset_on_submit=False,
            ),
            class_name="bg-[#16213e] border border-white/10 p-6 rounded-xl max-w-2xl w-full fixed top-1/2 left-1/2 transform -translate-x-1/2 -translate-y-1/2 z-50 max-h-[90vh] overflow-y-auto",
        ),
        open=VehicleState.is_form_open,
        on_open_change=VehicleState.set_is_form_open,
    )


def delete_vehicle_alert() -> rx.Component:
    return rx.alert_dialog.root(
        rx.alert_dialog.content(
            rx.alert_dialog.title(
                "Excluir Veículo", class_name="text-white text-lg font-bold"
            ),
            rx.alert_dialog.description(
                "Tem certeza que deseja excluir este veículo? Todas as despesas associadas também serão removidas.",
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
                        on_click=VehicleState.confirm_delete,
                        class_name="px-4 py-2 bg-red-500 hover:bg-red-600 text-white rounded-lg transition-colors ml-2",
                    )
                ),
                class_name="flex justify-end",
            ),
            class_name="bg-[#16213e] border border-white/10 p-6 rounded-xl max-w-sm w-full fixed top-1/2 left-1/2 transform -translate-x-1/2 -translate-y-1/2 z-50",
        ),
        open=VehicleState.is_delete_alert_open,
    )


from app.components.vehicle_expenses import vehicle_expense_form, delete_expense_alert


def vehicles_list() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.h2("Meus Veículos", class_name="text-2xl font-bold text-white"),
            rx.el.div(
                rx.el.span(
                    VehicleState.vehicle_count,
                    " Veículos",
                    class_name="text-gray-400 text-sm font-medium border-r border-gray-600 pr-3 mr-3",
                ),
                rx.el.span(
                    "Patrimônio Total: ",
                    class_name="text-gray-400 text-sm font-medium mr-1",
                ),
                rx.el.span(
                    VehicleState.total_patrimony,
                    class_name="text-[#2ECC71] text-sm font-bold",
                ),
                class_name="flex items-center mt-1",
            ),
            class_name="flex flex-col mb-6",
        ),
        rx.el.div(
            rx.foreach(VehicleState.vehicles, vehicle_card),
            add_vehicle_button(),
            class_name="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6",
        ),
        vehicle_form_modal(),
        vehicle_expense_form(),
        delete_vehicle_alert(),
        delete_expense_alert(),
        class_name="w-full",
    )