import reflex as rx
from app.states.dashboard_state import DashboardState


def sparkline(data: list, color: str, area_color: str) -> rx.Component:
    return rx.recharts.area_chart(
        rx.recharts.area(
            data_key="value",
            stroke=color,
            fill=area_color,
            stroke_width=2,
            type_="monotone",
            fill_opacity=0.2,
        ),
        data=data,
        width="100%",
        height=60,
        margin={"top": 5, "right": 0, "left": 0, "bottom": 0},
    )


def pie_chart_legend_item(item: dict) -> rx.Component:
    return rx.el.div(
        rx.el.div(
            class_name="w-2 h-2 rounded-full mr-2",
            style={"backgroundColor": item["fill"]},
        ),
        rx.el.span(
            item["name"], class_name="text-xs text-gray-400 truncate max-w-[80px]"
        ),
        class_name="flex items-center mb-1",
    )


def pie_chart_card(title: str, data: list, center_text: str = "") -> rx.Component:
    return rx.el.div(
        rx.el.h3(title, class_name="text-gray-400 text-sm font-medium mb-4"),
        rx.el.div(
            rx.recharts.pie_chart(
                rx.recharts.graphing_tooltip(
                    content_style={
                        "backgroundColor": "#1a1a2e",
                        "borderColor": "#333",
                        "color": "white",
                    },
                    item_style={"color": "white"},
                ),
                rx.recharts.pie(
                    data=data,
                    data_key="value",
                    name_key="name",
                    cx="50%",
                    cy="50%",
                    inner_radius=45,
                    outer_radius=65,
                    padding_angle=2,
                    stroke="none",
                    stroke_width=0,
                ),
                width="100%",
                height=160,
            ),
            rx.cond(
                center_text != "",
                rx.el.div(
                    rx.el.span(center_text, class_name="text-xl font-bold text-white"),
                    class_name="absolute top-1/2 left-1/2 transform -translate-x-1/2 -translate-y-1/2 text-center",
                ),
            ),
            class_name="relative h-[160px] w-[160px] shrink-0",
        ),
        rx.el.div(
            rx.foreach(data, pie_chart_legend_item),
            class_name="flex flex-col justify-center ml-4 flex-1 overflow-hidden",
        ),
        class_name="bg-[#16213e] p-5 rounded-2xl border border-white/5 flex flex-row items-center h-full",
    )


def monthly_analysis_chart() -> rx.Component:
    return rx.el.div(
        rx.el.h3("Análise Mensal", class_name="text-lg font-semibold text-white mb-6"),
        rx.el.div(
            rx.recharts.bar_chart(
                rx.recharts.cartesian_grid(
                    stroke_dasharray="3 3", vertical=False, stroke="#333"
                ),
                rx.recharts.graphing_tooltip(
                    content_style={
                        "backgroundColor": "#1a1a2e",
                        "borderColor": "#333",
                        "color": "white",
                    },
                    cursor={"fill": "#ffffff10"},
                ),
                rx.recharts.x_axis(
                    data_key="name",
                    stroke="#666",
                    tick_size=0,
                    dy=10,
                    custom_attrs={"fontSize": "12px"},
                ),
                rx.recharts.y_axis(
                    stroke="#666", tick_size=0, custom_attrs={"fontSize": "12px"}
                ),
                rx.recharts.bar(
                    data_key="Salário", fill="#5865F2", radius=[4, 4, 0, 0], bar_size=12
                ),
                rx.recharts.bar(
                    data_key="Outras Receitas",
                    fill="#DA70D6",
                    radius=[4, 4, 0, 0],
                    bar_size=12,
                ),
                data=DashboardState.monthly_analysis_data,
                width="100%",
                height=250,
                margin={"top": 10, "right": 0, "left": -20, "bottom": 0},
            ),
            class_name="h-[250px] w-full",
        ),
        class_name="bg-[#16213e] p-6 rounded-2xl border border-white/5",
    )


def expenses_detail_chart() -> rx.Component:
    return rx.el.div(
        rx.el.h3(
            "Detalhamento de Despesas",
            class_name="text-lg font-semibold text-white mb-6",
        ),
        rx.el.div(
            rx.recharts.bar_chart(
                rx.recharts.graphing_tooltip(
                    content_style={
                        "backgroundColor": "#1a1a2e",
                        "borderColor": "#333",
                        "color": "white",
                    },
                    cursor={"fill": "#ffffff10"},
                ),
                rx.recharts.x_axis(type_="number", hide=True),
                rx.recharts.y_axis(
                    data_key="name",
                    type_="category",
                    stroke="#999",
                    width=80,
                    tick_line=False,
                    axis_line=False,
                    custom_attrs={"fontSize": "12px"},
                ),
                rx.recharts.bar(
                    data_key="value",
                    fill="#5865F2",
                    radius=[0, 4, 4, 0],
                    bar_size=16,
                    label={
                        "position": "right",
                        "fill": "#fff",
                        "fontSize": 12,
                        "formatter": "(value) => value.toLocaleString('pt-BR', {style: 'currency', currency: 'BRL'})",
                    },
                ),
                layout="vertical",
                data=DashboardState.expenses_detail_data,
                width="100%",
                height=250,
                margin={"top": 0, "right": 30, "left": 0, "bottom": 0},
            ),
            class_name="h-[250px] w-full",
        ),
        class_name="bg-[#16213e] p-6 rounded-2xl border border-white/5",
    )


def gauge_item(item: dict) -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.recharts.pie_chart(
                rx.recharts.pie(
                    data=item["data"].to(list),
                    data_key="value",
                    cx="50%",
                    cy="75%",
                    start_angle=180,
                    end_angle=0,
                    inner_radius="60%",
                    outer_radius="100%",
                    stroke="none",
                    padding_angle=0,
                    stroke_width=0,
                ),
                width="100%",
                height=80,
            ),
            class_name="relative h-20 w-full flex justify-center",
        ),
        rx.el.div(
            rx.el.span(
                f"{item['percent']}%", class_name="text-xl font-bold text-white"
            ),
            rx.el.span(item["name"], class_name="text-xs text-gray-400 mt-1"),
            class_name="flex flex-col items-center -mt-4",
        ),
        class_name="flex flex-col items-center bg-[#1a1a2e]/50 p-4 rounded-xl border border-white/5",
    )


def annual_participation_gauges() -> rx.Component:
    return rx.el.div(
        rx.el.h3(
            "Participação na Base Anual",
            class_name="text-lg font-semibold text-white mb-6",
        ),
        rx.el.div(
            rx.foreach(DashboardState.annual_category_percentages, gauge_item),
            class_name="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4",
        ),
        class_name="bg-[#16213e] p-6 rounded-2xl border border-white/5",
    )


def income_expenses_area_chart() -> rx.Component:
    return rx.el.div(
        rx.el.h3(
            "Receitas e Despesas", class_name="text-lg font-semibold text-white mb-6"
        ),
        rx.el.div(
            rx.recharts.area_chart(
                rx.recharts.cartesian_grid(
                    stroke_dasharray="3 3", vertical=False, stroke="#333"
                ),
                rx.recharts.graphing_tooltip(
                    content_style={
                        "backgroundColor": "#1a1a2e",
                        "borderColor": "#333",
                        "color": "white",
                    },
                    cursor={"stroke": "#ffffff20"},
                ),
                rx.el.svg.defs(
                    rx.el.svg.linear_gradient(
                        rx.el.svg.stop(
                            offset="5%", stop_color="#DA70D6", stop_opacity=0.3
                        ),
                        rx.el.svg.stop(
                            offset="95%", stop_color="#DA70D6", stop_opacity=0
                        ),
                        id="colorIncome",
                        x1="0",
                        y1="0",
                        x2="0",
                        y2="1",
                    ),
                    rx.el.svg.linear_gradient(
                        rx.el.svg.stop(
                            offset="5%", stop_color="#5865F2", stop_opacity=0.3
                        ),
                        rx.el.svg.stop(
                            offset="95%", stop_color="#5865F2", stop_opacity=0
                        ),
                        id="colorExpense",
                        x1="0",
                        y1="0",
                        x2="0",
                        y2="1",
                    ),
                ),
                rx.recharts.x_axis(
                    data_key="name",
                    stroke="#666",
                    tick_size=0,
                    dy=10,
                    custom_attrs={"fontSize": "12px"},
                ),
                rx.recharts.y_axis(
                    stroke="#666", tick_size=0, custom_attrs={"fontSize": "12px"}
                ),
                rx.recharts.area(
                    type_="monotone",
                    data_key="Receita",
                    stroke="#DA70D6",
                    fill_opacity=1,
                    fill="url(#colorIncome)",
                    stroke_width=2,
                ),
                rx.recharts.area(
                    type_="monotone",
                    data_key="Despesa",
                    stroke="#5865F2",
                    fill_opacity=1,
                    fill="url(#colorExpense)",
                    stroke_width=2,
                ),
                data=DashboardState.income_expenses_data,
                width="100%",
                height=250,
                margin={"top": 10, "right": 0, "left": 0, "bottom": 0},
            ),
            class_name="h-[250px] w-full",
        ),
        class_name="bg-[#16213e] p-6 rounded-2xl border border-white/5",
    )