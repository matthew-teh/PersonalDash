import reflex as rx

from .FDstates import *
from . import FDcomponents

def crypto_widget(widget) -> rx.Component: 
    return rx.box(
        rx.vstack(
            rx.vstack(
                rx.hstack(
                    rx.image(
                        src=f"/crypto_icons/{widget["data01"].replace("USDT", "").lower()}.png",
                        alt="",
                        width="1.4cqw" # 24PX = 1.2 cqw
                    ),
                    rx.box(width="0.4cqw", height="1px"),
                    rx.heading(f"{widget["name"].split(" ")[0]}", font_size="1.2cqw"),
                    rx.box(width="0.4cqw", height="1px"),
                    rx.text(f"{widget["name"].split(" ")[1]}", font_size="0.6cqw", opacity=0.6),
                    rx.box(width="0.4cqw", height="1px"),
                    rx.spacer(),
                    rx.hover_card.root(
                        rx.hover_card.trigger(
                            rx.icon("pencil-line", width="0.8cqw", height="auto", color=Setting.color["texts"],opacity=0.5,
                            background_color="transparent",
                            padding="0",
                            cursor="pointer",
                            _hover={"opacity": 1}),
                        ),
                        rx.hover_card.content( # TODO SET TO CLICK . 
                            rx.vstack(
                                rx.hstack(
                                    rx.text("EDIT WIDGET", weight="bold", font_size="16px"),
                                    rx.button(rx.text("SAVE", color=Setting.color["texts"]), background_color=Setting.color["buttons"], opacity=0.6, _hover={"opacity": 1.0}, on_click=WidgetsV2.apply_c(widget["id"])),
                                    justify="between",
                                    align="center",
                                    width="100%"
                                ),
                                rx.vstack(
                                    rx.text("Widget Name: "),
                                    rx.input(
                                        value=WidgetsV2.wn,
                                        placeholder=widget["name"],
                                        on_change=lambda: WidgetsV2.set_wn,
                                    ),
                                    rx.text("Cryptocurrency: "),
                                    rx.input(
                                        value=WidgetsV2.currency,
                                        placeholder=widget["data01"],
                                        on_change=lambda: WidgetsV2.set_currency,
                                    ),
                                ),
                                width="100%",
                            ),
                        ),
                        direction="right",
                    ),
                    rx.box(width="0.4cqw", height="1px"),
                    rx.icon("rotate-cw", width="0.8cqw", height="auto", color=Setting.color["texts"], opacity=0.6, _hover={"opacity": 1.0}, on_click=lambda: WidgetsV2.update_widget(widget["id"])),
                    rx.box(width="0.4cqw", height="1px"),
                    rx.icon("trash", width="0.8cqw", height="auto", color=Setting.color["texts"], opacity=0.6, _hover={"opacity": 1.0}, on_click=lambda: Dashboard.delete_widget(widget["id"])),
                    height="1.6cqw",
                    spacing="0", # 0.4 cqw
                    align="center",
                    padding_bottom="0.1cqw",
                    width="100%",
                ),
                rx.text(f"Current price, interval {widget["data02"]}", font_size="0.6cqw", opacity=0.6),
                rx.hstack(
                    rx.heading(
                        f"${widget["data00"][-1]["price"]}", 
                        font_size="1.8cqw", 
                        color=rx.cond(widget["data00"][-1]["price"] >= widget["data00"][0]["price"],"#40F698","#F64740",),
                    ),
                    rx.image(src=rx.cond(widget["data03"] > 0, "/matthew_icons/arrow_up.svg", "/matthew_icons/arrow_down.svg"), height="2.4cqw", width="2.4cqw"),
                    rx.heading(f"{widget["data03"]}%", font_size="18px", color=rx.cond(widget["data00"][-1]["price"] >= widget["data00"][0]["price"],"#40F698","#F64740",)),
                    spacing="1",
                    align="center",
                ),
                padding="0.4cqw",
                spacing="0",
                width="100%",
            ),
            rx.recharts.area_chart(
                rx.el.svg.defs(
                    rx.el.svg.linear_gradient(
                        rx.el.svg.stop(
                            offset="5%", stop_color=rx.cond(widget["data00"][-1]["price"] >= widget["data00"][0]["price"],"#40F698","#F64740",), stop_opacity=0.8,
                        ),
                        rx.el.svg.stop(
                            offset="95%", stop_color=rx.cond(widget["data00"][-1]["price"] >= widget["data00"][0]["price"],"#40F698","#F64740",), stop_opacity=0.2,
                        ),
                        id="area_gradient",
                        x1=0,
                        x2=0,
                        y1=0,
                        y2=1,
                    ),
                ),
                rx.recharts.area(
                    data_key="price",
                    stroke=rx.cond(widget["data00"][-1]["price"] >= widget["data00"][0]["price"],"#40F698","#F64740",),
                    fill="url(#area_gradient)",
                    type_="natural",
                ),
                rx.recharts.y_axis(domain=["auto","auto"], hide=True),
                rx.recharts.graphing_tooltip(),
                data=widget["data00"],
                wrapper_style={"backgroundColor": rx.cond(widget["data00"][-1]["price"] >= widget["data00"][0]["price"],"#40F698","#F64740",)},
                margin={ "top": 10, "right": 0, "bottom": 0, "left": 0 },
                height="100%"
            ),
            spacing="0",
            width="100%",
            height="100%",  
            overflow="hidden",
            aspect_ratio=" 1/1",
            style={"background_color": Setting.color["widgets"]},
            border_radius=Setting.smoothness,
        ),  
        margin= "0.2cqw"        
    )   

def render_tasks(item):
    return rx.box(
        rx.hstack(
            rx.text(item["tasks"], font_size="0.8cqw", text_decoration=rx.cond(item["status"] == "completed", "line-through", "")),
            rx.spacer(),
            rx.icon(rx.cond(item["status"]=='completed', 'x', 'check'), width="0.8cqw", height="auto", opacity=0.5, _hover={"opacity": 1}, on_click=lambda: WidgetsV2.mark_tasks(item["uid"], item["wid"])),
            rx.box(width="0.4cqw", height="1px"),
            rx.icon('trash', size=16, opacity=0.5, _hover={"opacity": 1}, width="0.8cqw", height="auto", on_click=lambda :WidgetsV2.delete_tasks(item["uid"], item["wid"])),
            align="center",
            width="100%",
            opacity=0.5,    
            _hover={"opacity": 1},
            transition="all ease-in-out 0.2s",
            spacing="0"
        ),
        padding = "0.4cqw",
        border_radius=Setting.smoothness,
        margin="0.1cqw",
        width="99%",
        background_color = Setting.color["buttons"],
    )

def checklist_widget(widget) -> rx.Component:
    return rx.box(
        rx.vstack(
            rx.hstack(
                rx.image(src=f"/lucide_icons/list_checks_{Setting.appearance}.svg", width="1.45cqw"),
                rx.box(width="0.4cqw", height="1px"),
                rx.heading("CHECKLIST", weight="bold", font_size="1.2cqw"),
                rx.spacer(),
                rx.icon('trash', width="0.8cqw", height="auto", color=Setting.color["texts"], opacity=0.5, _hover={"opacity": 1.0}, on_click=lambda:Dashboard.delete_widget(widget["id"])),
                align="center",
                width="100%",
                height="32px",
                spacing="0"
            ),
            rx.box(width="0.4cqw", height="0.4cqw"),
            rx.hstack(
                rx.input(
                    placeholder='Add tasks',
                    value=WidgetsV2.task,  # TODO MERGEABLE WIDGETS
                    on_change=lambda : WidgetsV2.set_task, 
                    on_key_down= lambda key: rx.cond(
                        key == "Enter",
                        WidgetsV2.add_tasks(widget["id"]),
                        None,
                    ),  
                    flex = "1",
                    height='1.8cqw'
                ),
                rx.box(width="0.4cqw", height="0.4cqw"),
                rx.icon('plus', opacity=0.5, width="1.2cqw", height="auto", _hover={"opacity": 1}, on_click=lambda: WidgetsV2.add_tasks(widget["id"])),
                align="center",
                width="100%",
                spacing="0"
            ),
            rx.box(width="1px", height="0.4cqw"),
            rx.scroll_area(
                rx.foreach(
                    widget["data00"], 
                    lambda item: render_tasks(item)
                ),
                min_height="0",
                flex="1",
                width="100%"
            ),
            height="100%",
            spacing="0",
                 padding="0.4cqw",
            overflow="hidden",
            width="100%",
            aspect_ratio="1/1",
            background_color= Setting.color["widgets"],
            border_radius=Setting.smoothness
        ),
        margin="0.2cqw"
    )


def terracd_widget(widget) -> rx.Component:
    size = 150
    time = widget["data00"][0]["diff"].split("|")
    linked = rx.cond(
        widget["mergeable"][0]["merged"] == "true",
        True, False   
    )
    position = rx.cond(widget["mergeable"][0]["pos"] == "left", True, False)
    mg = rx.cond(
        linked,
        f"0.2cqw {rx.cond(position, "0.2cqw", "0px")} 0.2cqw {rx.cond(position, "0px", "0.2cqw")}",
        "0.2cqw",
    )
    rd = rx.cond(
        linked,
        f"{rx.cond(position, "0px", Setting.smoothness)} {rx.cond(position, Setting.smoothness, "0px")} {rx.cond(position, Setting.smoothness, "0px")} {rx.cond(position, "0px", Setting.smoothness)}",
        Setting.smoothness
    ),
    return rx.box(
        rx.cond(
            linked, # SEPARATED for Easier reading, but less efficient, more identical code
            rx.vstack(
                rx.cond(
                    position,
                    rx.hstack(
                        rx.image(
                            src = rx.cond(
                                linked,
                                f"/lucide_icons/link_broken_{Setting.appearance}.svg",
                                f"/lucide_icons/link_{Setting.appearance}.svg"
                            ), 
                            width="0.8cqw", 
                            height="auto", 
                            color=Setting.color["texts"], 
                            opacity=0.5, 
                            _hover={"opacity": 1},
                            on_click=lambda: WidgetsV2.merge(widget["id"])
                        ),
                        align="center",
                        justify="end",
                        width="100%",
                        height="1.6cqw"
                    ),
                    rx.hstack(
                        rx.image(src=f"/lucide_icons/clock_fading_{Setting.appearance}.svg", width="1.45cqw"),
                        rx.heading("TERRA COUNTDOWN", weight="bold", font_size="1.2cqw"),
                        height="1.6cqw"
                    ),
                ),
                rx.cond(
                    position,
                    rx.center(
                        rx.hstack(
                            rx.vstack(
                                FDcomponents.circle_progress(time[2].to(float)/60, size, time[2]), 
                                rx.box(width="0.2cqw", height="0.2cqw"),
                                rx.text("Minutes", font_size="0.8cqw"), 
                                align="center", 
                                spacing="0",
                            ),
                            rx.box(width="2.5cqw", height="1px"),
                            rx.vstack(
                                FDcomponents.circle_progress(time[3].to(float)/60, size, time[3]), 
                                rx.box(width="0.4cqw", height="0.2cqw"),
                                rx.text("Seconds", font_size="0.8cqw"), 
                                align="center", 
                                spacing="0",
                            ),
                            width="100%",
                            spacing="0",
                            height="100%",
                            align="center",
                            justify_content="center",
                        ),
                        
                        min_height="0",
                        flex="1",
                        width="100%"
                    ),
                    rx.center(
                        rx.hstack(
                            rx.vstack(
                                FDcomponents.circle_progress(time[0].to(float)/6, size, time[0]), 
                                rx.box(width="0.4cqw", height="0.2cqw"),
                                rx.text("Days", font_size="0.8cqw"), 
                                align="center", 
                                spacing="0",
                            ),
                            rx.box(width="2.5cqw", height="1px"),
                            rx.vstack(
                                FDcomponents.circle_progress(time[1].to(float)/24, size, time[1]), 
                                rx.box(width="0.4cqw", height="0.2cqw"),
                                rx.text("Hours", font_size="0.8cqw"), 
                                align="center", 
                                spacing="0",
                            ),
                            width="100%",
                            spacing="0",
                            height="100%",
                            align="center",
                            justify_content="center",
                        ),
                        min_height="0",
                        width="100%",
                        flex="1",
                    ),
                ),
                height="21.2cqw",
                spacing="0",
                padding="0.4cqw",
                width="100%",
                background_color=Setting.color["widgets"],
                border_radius=rd,
            ),
            rx.vstack(
                rx.hstack(
                    rx.image(src=f"/lucide_icons/clock_fading_{Setting.appearance}.svg", width="1.45cqw"),
                    rx.heading("TERRA COUNTDOWN", weight="bold", font_size="1.2cqw"),
                    rx.spacer(),
                    
                    rx.image(
                        src = rx.cond(
                            linked,
                            f"/lucide_icons/link_broken_{Setting.appearance}.svg",
                            f"/lucide_icons/link_{Setting.appearance}.svg"
                        ), 
                        width="0.8cqw", 
                        height="auto", 
                        color=Setting.color["texts"], 
                        opacity=0.5, 
                        _hover={"opacity": 1},
                        on_click=lambda: WidgetsV2.merge(widget["id"])
                    ),
                    rx.icon('trash', width="0.8cqw", height="auto", color=Setting.color["texts"], opacity=0.5, _hover={"opacity": 1}, on_click=Dashboard.delete_widget(widget["id"])),
                    spacing="2",
                    align="center",
                    width="100%",
                    height="1.6cqw",
                ),
                rx.box(width="0.4cqw", height="0.4cqw"),
                rx.center(
                    rx.vstack(
                        rx.hstack(
                            rx.vstack(
                                FDcomponents.circle_progress(time[0].to(float)/6, size, time[0]), 
                                rx.box(width="0.4cqw", height="0.2cqw"),
                                rx.text("Days", font_size="0.8cqw"), 
                                align="center", 
                                spacing="0",
                            ),
                            rx.box(width="0.4cqw", height="1px"),
                            rx.vstack(
                                FDcomponents.circle_progress(time[1].to(float)/24, size, time[1]), 
                                rx.box(width="0.4cqw", height="0.2cqw"),
                                rx.text("Hours", font_size="0.8cqw"), 
                                align="center", 
                                spacing="0",
                            ),
                            width="100%",
                            spacing="0"
                        ),
                        rx.box(width="0.4cqw", height="0.2cqw"),
                        rx.hstack(
                            rx.vstack(
                                FDcomponents.circle_progress(time[2].to(float)/60, size, time[2]), 
                                rx.box(width="0.2cqw", height="0.2cqw"),
                                rx.text("Minutes", font_size="0.8cqw"), 
                                align="center", 
                                spacing="0",
                            ),
                            rx.box(width="0.2cqw", height="1px"),
                            rx.vstack(
                                FDcomponents.circle_progress(time[3].to(float)/60, size, time[3]), 
                                rx.box(width="0.4cqw", height="0.2cqw"),
                                rx.text("Seconds", font_size="0.8cqw"), 
                                align="center", 
                                spacing="0",
                            ),
                            width="100%",
                            spacing="0"
                        ),
                        justify_content="center",
                        align_items="center",
                        spacing="0"
                    ),
                    min_height = 0,
                    width="100%",
                ),
                spacing="0",
                padding="0.4cqw",
                overflow="hidden",
                width="100%",
                height="100%",
                background_color=Setting.color["widgets"],
                border_radius=rd
            ),
        ),
        margin=mg,  
    )