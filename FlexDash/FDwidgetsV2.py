import reflex as rx
from reflex.style import STYLE_PROP_SHORTHAND_MAPPING

from .FDstates import *
from . import FDcomponents

b = rx.cond(Setting.appearance == "dark", "1px solid rgba(255, 255, 255, 0.1)", "1px solid rgba(0, 0, 0, 0.1)")

props = {
    "overflow" : "hidden",
    "background_color" : Setting.color["widgets"],
    "border_radius" : Setting.smoothness,
    "height" : "100%",
    "width" : "100%",
}

sprops = {
    "border": b,
    "border_radius": Setting.smoothness,
    "padding": "8px",
    "width": "100%",
    "spacing": "1"
}


def space() -> rx.Component: # most uselful component ever.
    return rx.box(width="0.4cqw")

def crypto_widget(widget) -> rx.Component:
    return rx.box(
        rx.vstack(
            rx.vstack(
                rx.hstack(
                    rx.image(
                        src=f"/crypto_icons/{widget["data01"].replace("USDT", "").lower()}.png",
                        alt="",
                        width="1.45cqw" # 24PX = 1.2 cqw
                    ),
                    space(),
                    rx.heading(f"{widget["name"].split(" ")[0]}", font_size="1.2cqw"),
                    space(),
                    rx.text(f"{widget["name"].split(" ")[1]}", font_size="0.6cqw", opacity=0.6),
                    space(),
                    rx.spacer(),
                    rx.icon("rotate-cw", width="0.8cqw", height="auto", color=Setting.color["texts"], opacity=0.6, _hover={"opacity": 1.0}, on_click=lambda: WidgetsV2.update_widget(widget["id"])),
                    space(),
                    rx.dialog.root(
                        rx.dialog.trigger(
                            rx.icon("settings", width="0.8cqw", height="auto", color=Setting.color["texts"],opacity=0.5,
                            background_color="transparent",
                            padding="0",
                            cursor="pointer",
                            _hover={"opacity": 1}),
                        ),
                        rx.dialog.content(
                            rx.vstack(
                                rx.hstack(
                                    rx.text("Edit Widget: Crypto", weight="bold"),
                                    rx.dialog.close(
                                        rx.hstack(
                                            rx.icon("save", color=Setting.color["texts"], height="16px", width="auto", opacity=0.6, _hover={"opacity" : 1.0}, on_click=WidgetsV2.apply_c(widget["id"])),
                                            rx.icon('x', color=Setting.color["texts"], height="16px", width="auto", opacity=0.6, _hover={"opacity" : 1.0}),
                                        ),
                                    ),
                                    justify="between",
                                    align="center",
                                    width="100%"
                                ),
                                rx.vstack(
                                    rx.vstack(
                                        rx.text("Name"),
                                        rx.input(
                                            value=WidgetsV2.wn,
                                            placeholder=widget["name"],
                                            on_change=lambda: WidgetsV2.set_wn,
                                            width="100%",
                                        ),
                                       **sprops 
                                    ),
                                    rx.vstack(
                                        rx.text("Cryptocurrency USDT"),
                                        rx.input(
                                            value=WidgetsV2.currency,
                                            placeholder=widget["data01"],
                                            on_change=lambda: WidgetsV2.set_currency,
                                            width="100%",
                                        ),
                                        **sprops
                                    ),
                                    rx.vstack(
                                        rx.text("Interval"),
                                        rx.segmented_control.root(
                                            rx.segmented_control.item('1s', value="1s"),
                                            rx.segmented_control.item('15m', value="15m"),
                                            rx.segmented_control.item('1H', value="1h"),
                                            rx.segmented_control.item('4H', value="4h"),
                                            rx.segmented_control.item('1D', value="1d"),
                                            width="100%",
                                            on_change=lambda val: WidgetsV2.set_cinterval(widget["id"], val),
                                            value = widget["data02"]
                                        ),
                                        **sprops
                                    ),
                                    rx.vstack(
                                        rx.text("Widget Length"),
                                        rx.segmented_control.root(
                                            rx.foreach(
                                                Setting.wprx,
                                                lambda x: rx.segmented_control.item(x, value=x.to(str)),
                                            ),
                                            on_change= lambda val: WidgetsV2.set_length(widget["id"], val),
                                            value = widget["length"].to(str),
                                            width="100%",
                                        ),
                                        **sprops
                                    ),
                                    width="100%",
                                    spacing = "2"
                                ),
                                width="100%",
                                height="100%",
                            ),
                            width="80vw",
                            height="50vh",
                        ),
                        on_open_change= lambda: WidgetsV2.clear_wn,
                    ),
                    space(),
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
            **props,
            aspect_ratio=f"{widget["length"]} / 1",
        ),
        overflow="hidden",
        grid_column=f"span {widget["length"]}",
    )

def checklist_widget(widget) -> rx.Component:
    def render_tasks(item) -> rx.Component:
        return rx.box(
            rx.hstack(
                rx.text(item["tasks"], font_size="0.8cqw", text_decoration=rx.cond(item["status"] == "completed", "line-through", "")),
                rx.spacer(),
                rx.icon(rx.cond(item["status"]=='completed', 'x', 'check'), width="0.8cqw", height="auto", opacity=0.5, _hover={"opacity": 1}, on_click=lambda: WidgetsV2.mark_tasks(item["uid"], item["wid"])),
                space(),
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
            margin_bottom="0.1cqw",
            width="100%",
            background_color = Setting.color["widgets"],
            border="1px solid rgba(255, 255, 255, 0.15)"
        )
    return rx.box(
        rx.vstack(
            rx.hstack(
                rx.image(src=f"/lucide_icons/list_checks_{Setting.appearance}.svg", width="1.45cqw"),
                space(),
                rx.heading(widget["name"], weight="bold", font_size="1.2cqw"),
                rx.spacer(),
                rx.dialog.root(
                    rx.dialog.trigger(
                        rx.icon(
                            "settings",
                            width="0.8cqw",
                            height="auto",
                            color=Setting.color["texts"],
                            opacity=0.5,
                            _hover={"opacity" : 1},
                            cursor="pointer"
                        ),
                    ),
                    rx.dialog.content(
                        rx.vstack(
                            rx.hstack(
                                rx.text("Edit Widget: Checklist", weight="bold"),
                                rx.dialog.close(
                                    rx.icon(
                                        'save',
                                        color=Setting.color["texts"],
                                        height="16px",
                                        width="auto",
                                        opacity=0.6,
                                        _hover={"opacity": 1},
                                        on_click=WidgetsV2.apply_wn(widget["id"])
                                    ),
                                    space(),
                                    rx.icon(
                                        'x',
                                        color=Setting.color["texts"],
                                        height="16px",
                                        width="auto",
                                        opacity=0.6,
                                        _hover={"opacity" : 1},
                                    ),

                                ),
                                align="center",
                                justify="between",
                                width="100%",
                            ),
                            rx.vstack(
                                rx.text("Name"),
                                rx.input(
                                    placeholder = widget["name"],
                                    value = WidgetsV2.wn,
                                    on_change = lambda: WidgetsV2.set_wn,
                                    width="100%",
                                ),
                                **sprops
                            ),
                            rx.vstack(
                                rx.text("Widget Length"),
                                rx.segmented_control.root(
                                    rx.foreach(
                                        Setting.wprx,
                                        lambda x: rx.segmented_control.item(x, value=x.to(str)),
                                    ),
                                    on_change= lambda val: WidgetsV2.set_length(widget["id"], val),
                                    value= widget["length"].to(str),
                                    width="100%",
                                ),
                                **sprops
                            ),
                            width="100%",
                        ),
                        width="80vw",
                        height="50vh",
                    ),
                    on_open_change= lambda: WidgetsV2.clear_wn,
                ),
                space(),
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
                    value=WidgetsV2.task,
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
            **props,
            spacing="0",
            aspect_ratio=f"{widget["length"]} / 1",
            padding="0.4cqh",
        ),
        overflow="hidden",
        grid_column= f"span {widget["length"]}",
    )


def terracd_widget(widget) -> rx.Component:
    size = 150
    time = widget["data00"][0]["diff"].split("|")

    return rx.box(
        rx.vstack(
            rx.hstack(
                rx.image(src=f"/lucide_icons/clock_fading_{Setting.appearance}.svg", width="1.45cqw"),
                space(),
                rx.heading(widget["name"], weight="bold", font_size="1.2cqw"),
                rx.spacer(),
                rx.dialog.root(
                    rx.dialog.trigger(
                        rx.icon(
                            "settings",
                            width="0.8cqw",
                            height="auto",
                            color=Setting.color["texts"],
                            opacity=0.5,
                            _hover={"opacity" : 1},
                            cursor="pointer"
                        ),
                    ),
                    rx.dialog.content(
                        rx.vstack(
                            rx.hstack(
                                rx.text("Edit Widget: Terra Countdown", weight="bold"),
                                rx.dialog.close(
                                    rx.icon(
                                        'save',
                                        color=Setting.color["texts"],
                                        height="16px",
                                        width="auto",
                                        opacity=0.6,
                                        _hover={"opacity": 1},
                                        on_click=WidgetsV2.apply_wn(widget["id"])
                                    ),
                                    space(),
                                    rx.icon(
                                        'x',
                                        color=Setting.color["texts"],
                                        height="16px",
                                        width="auto",
                                        opacity=0.6,
                                        _hover={"opacity" : 1},
                                    ),

                                ),
                                align="center",
                                justify="between",
                                width="100%",
                            ),
                            rx.vstack(
                                rx.text("Name"),
                                rx.input(
                                    placeholder = widget["name"],
                                    value = WidgetsV2.wn,
                                    on_change = lambda: WidgetsV2.set_wn,
                                    width="100%",
                                ),
                                **sprops
                            ),
                            rx.vstack(
                                rx.text("Widget Length"),
                                rx.segmented_control.root(
                                    rx.foreach(
                                        Setting.wprx,
                                        lambda x: rx.segmented_control.item(x, value=x.to(str)),
                                    ),
                                    on_change= lambda val: WidgetsV2.set_length(widget["id"], val),
                                    value= widget["length"].to(str),
                                    width="100%",
                                ),
                                **sprops
                            ),
                            spacing="2",
                            width="100%"
                        ),
                        width="80vw",
                        height="50vh",
                    ),
                    on_open_change= lambda: WidgetsV2.clear_wn
                ),
                space(),
                rx.icon('trash', width="0.8cqw", height="auto", color=Setting.color["texts"], opacity=0.5, _hover={"opacity": 1}, on_click=Dashboard.delete_widget(widget["id"])),
                spacing="0",
                align="center",
                width="100%",
                height="1.6cqw",
            ),
            rx.box(width="0.4cqw", height="0.4cqw"),
            rx.center(
                rx.grid(
                    rx.vstack(
                        FDcomponents.circle_progress(time[0].to(float)/6, size, time[0]),
                        rx.box(height="0.15cqw"),
                        rx.text("Days", font_size="0.8cqw"),
                        align="center",
                        spacing="0",
                    ),
                    rx.vstack(
                        FDcomponents.circle_progress(time[1].to(float)/24, size, time[1]),
                        rx.box(height="0.15cqw"),
                        rx.text("Hours", font_size="0.8cqw"),
                        align="center",
                        spacing="0",
                    ),
                     rx.vstack(
                        FDcomponents.circle_progress(time[2].to(float)/60, size, time[2]),
                        rx.box(height="0.15cqw"),
                        rx.text("Minutes", font_size="0.8cqw"),
                        align="center",
                        spacing="0",
                    ),
                    rx.vstack(
                        FDcomponents.circle_progress(time[3].to(float)/60, size, time[3]),
                        rx.box(height="0.15cqw"),
                        rx.text("Seconds", font_size="0.8cqw"),
                        align="center",
                        spacing="0",
                    ),
                    columns=rx.cond(
                        widget["length"] == 1,
                        "2",
                        "4"
                    ),
                    gap=f"{1.8*widget["length"]}cqw",
                ),
                min_height = 0,
                width="100%",
                flex="1",
            ),
            **props,
            spacing="0",
            aspect_ratio=f"{widget["length"]} / 1",
            padding= "0.4cqh",
        ),
        overflow="hidden",
        grid_column= f"span {widget["length"]}"
    )

def kanban_widget(widget) -> rx.Component:
    return rx.box( # rx.scoll_area tasks
        rx.vstack(
            rx.hstack(
                rx.heading(widget["name"]),
                rx.spacer(),
                rx.dialog.root(
                    rx.dialog.trigger(
                        rx.icon("settings", width="0.8cqw", height="auto", color=Setting.color["texts"],opacity=0.5,
                        background_color="transparent",
                        padding="0",
                        cursor="pointer",
                        _hover={"opacity": 1}),
                    ),
                    rx.dialog.content(
                        rx.vstack(
                            rx.hstack(
                                rx.text("Edit widget: Kanban Widget", weight="bold"),
                                rx.dialog.close(
                                    rx.icon(
                                        'save',
                                        color=Setting.color["texts"],
                                        height="16px",
                                        width="auto",
                                        opacity=0.6,
                                        _hover={"opacity": 1},
                                        on_click=WidgetsV2.apply_wn(widget["id"])
                                    ),
                                    space(),
                                    rx.icon(
                                        'x',
                                        color=Setting.color["texts"],
                                        height="16px",
                                        width="auto",
                                        opacity=0.6,
                                        _hover={"opacity" : 1},
                                    ),

                                ),
                                align="center",
                                justify="between",
                                width="100%",
                            ),
                            rx.vstack(
                                rx.text("Name"),
                                rx.input(
                                    placeholder = widget["name"],
                                    value = WidgetsV2.wn,
                                    on_change = lambda: WidgetsV2.set_wn,
                                    width="100%",
                                ),
                                **sprops
                            ),
                            rx.vstack(
                                rx.text("Widget Length"),
                                rx.segmented_control.root(
                                    rx.foreach(
                                        Setting.wprx,
                                        lambda x: rx.segmented_control.item(x, value=x.to(str)),
                                    ),
                                    on_change= lambda val: WidgetsV2.set_length(widget["id"], val),
                                    value= widget["length"].to(str),
                                    width="100%",
                                ),
                                **sprops
                            ),
                            width="100%",
                        ),
                        width="80vw",
                        height="50vh",
                    ),
                    on_open_change= lambda: WidgetsV2.clear_wn,
                ),
                space(),
                rx.icon("trash", width="0.8cqw", height="auto", color=Setting.color["texts"], opacity=0.6, _hover={"opacity": 1}, on_click=lambda: Dashboard.delete_widget(widget["id"])),
                width="100%",
                spacing="0",
                align="center",
            ),
            rx.hstack(
                rx.vstack(
                    rx.text("To Do"),
                    rx.scroll_area(
                        rx.foreach(
                            widget["data00"],
                            lambda item: rx.cond(
                                item["section"] == "todo",
                                rx.hstack(
                                    rx.vstack(
                                        rx.text(
                                            item["task"],
                                            color= Setting.color["texts"],
                                            font_size="16px",
                                        ),
                                        width="100%",
                                        flex="1",
                                        min_width="0",
                                        align="stretch",
                                    ),
                                    rx.hstack(
                                        rx.icon('arrow_right', height=20, opacity=0.5, _hover={"opacity": 1}, transition="all 0.3s ease", cursor="pointer", on_click= lambda: WidgetsV2.move_ktask("doing", item["uuid"], item["id"])),
                                        align="center",
                                        justify="center",
                                        width=rx.cond(item["uuid"] == WidgetsV2.k_hover, "22px", "0px"),
                                        opacity=rx.cond(item["uuid"] == WidgetsV2.k_hover, 1, 0),
                                        height="100%",
                                        transition="all 0.3s ease",
                                        spacing="0",
                                    ),
                                    padding="8px",
                                    width="100%",
                                    border="1px solid rgba(255, 255, 255, 0.1)",
                                    border_radius="8px",
                                    margin="0px 0px 4px 0px",
                                    on_mouse_over=WidgetsV2.s_hover(item["uuid"]),
                                    on_mouse_out= WidgetsV2.s_hover(),
                                    spacing="1",

                                ),
                                rx.fragment(),
                            ),
                        ),
                    ),
                    rx.spacer(),
                    rx.popover.root(
                        rx.popover.trigger(
                            rx.icon('plus', width="100%", justify="center", opacity=0.5, _hover={"opacity": 1}),
                        ),
                        rx.popover.content(
                            rx.vstack(
                                rx.hstack(
                                    rx.text("Add tasks"),
                                    rx.popover.close(
                                        rx.hstack(
                                            rx.icon(
                                               'x',
                                                size=20,
                                                opacity=0.5,
                                                _hover={"opacity": 1},
                                                on_click = lambda: WidgetsV2.c_ktask
                                            ),
                                            rx.icon(
                                                'check',
                                                size=20,
                                                opacity=0.5,
                                                _hover={"opacity": 1},
                                                on_click= WidgetsV2.a_ktask("todo", widget["id"]),
                                            ),
                                            spacing="1",
                                            align="center"
                                        ),
                                    ),

                                    width="100%",
                                    justify="between",
                                    align="center",
                                ),
                                rx.input(
                                    placeholder="Housechores",
                                    value = WidgetsV2.ktask,
                                    on_change = lambda: WidgetsV2.e_ktask,
                                    width="100%",
                                    on_key_down= lambda key: rx.cond(
                                        key == "Enter",
                                        WidgetsV2.a_ktask("todo", widget["id"]),
                                        None,
                                    ),
                                ),
                            ),
                            on_interact_outside= lambda: WidgetsV2.c_ktask
                        ),
                    ),
                    width="32.2%",
                    height="100%",
                    align="center",
                    justify="center",
                    spacing="0",
                ),
                rx.hstack(
                    rx.separator(height="95%", orientation="vertical"),
                    align="center",
                    justify="center",
                    height="100%",
                    width="1%",
                ),
                rx.vstack(
                    rx.text("Doing"),
                    rx.scroll_area(
                        rx.foreach(
                            widget["data00"],
                            lambda item: rx.cond(
                                item["section"] == "doing",
                                rx.hstack( # Copied
                                    rx.hstack(
                                        rx.icon('arrow_left', height=20, opacity= 0.5, _hover={"opacity": 1}, transition="all 0.3s ease", cursor="pointer", on_click=lambda: WidgetsV2.move_ktask("todo",item["uuid"], item["id"])),
                                        align="center",
                                        justify="center",
                                        width=rx.cond(item["uuid"] == WidgetsV2.k_hover, "22px", "0px"),
                                        opacity= rx.cond(item["uuid"] == WidgetsV2.k_hover, 1, 0),
                                        height="100%",
                                        transition = "all 0.3s ease",
                                        spacing="0",
                                    ),
                                    rx.vstack(
                                        rx.text(
                                            item["task"],
                                            color= Setting.color["texts"],
                                            font_size="16px",
                                        ),
                                        width="100%",
                                        flex="1",
                                        min_width="0",
                                        align="stretch",
                                    ),
                                    rx.hstack(
                                        rx.icon('arrow_right', height=20, opacity=0.5, _hover={"opacity": 1}, transition="all 0.3s ease", cursor="pointer", on_click= lambda: WidgetsV2.move_ktask("completed", item["uuid"], item["id"])),
                                        align="center",
                                        justify="center",
                                        width=rx.cond(item["uuid"] == WidgetsV2.k_hover, "22px", "0px"),
                                        opacity=rx.cond(item["uuid"] == WidgetsV2.k_hover, 1, 0),
                                        height="100%",
                                        transition="all 0.3s ease",
                                        spacing="0",
                                    ),
                                    padding="8px",
                                    width="100%",
                                    border="1px solid rgba(255, 255, 255, 0.1)",
                                    border_radius="8px",
                                    margin="0px 0px 4px 0px",
                                    on_mouse_over=WidgetsV2.s_hover(item["uuid"]),
                                    on_mouse_out=WidgetsV2.s_hover(),
                                    spacing="1",
                                ),
                                rx.fragment(),
                            ),
                        ),
                    ),
                    rx.spacer(),
                    rx.popover.root(
                        rx.popover.trigger(
                            rx.icon('plus', width="100%", justify="center", opacity=0.5, _hover={"opacity": 1}),
                        ),
                        rx.popover.content(
                            rx.vstack(
                                rx.hstack(
                                    rx.text("Add tasks"),
                                    rx.popover.close(
                                        rx.hstack(
                                            rx.icon(
                                                'x',
                                                opacity=0.5,
                                                size=20,
                                                _hover={"opacity": 1},
                                                on_click = lambda: WidgetsV2.c_ktask,
                                            ),
                                            rx.icon(
                                                'check',
                                                size=20,
                                                opacity=0.5,
                                                _hover={"opacity": 1},
                                                on_click = WidgetsV2.a_ktask("doing", widget["id"]),
                                            ),
                                            spacing="1",
                                            align="center",
                                        ),
                                    ),
                                    width="100%",
                                    justify="between",
                                    align="center",
                                ),
                                rx.input(
                                    placeholder="Terraing",
                                    value = WidgetsV2.ktask,
                                    on_change = lambda: WidgetsV2.e_ktask,
                                    width="100%",
                                    on_key_down = lambda key: rx.cond(
                                        key == "Enter",
                                        WidgetsV2.a_ktask("doing", widget["id"]),
                                        None,
                                    ),
                                ),
                            ),
                        ),
                    ),
                    width="32.2%",
                    height="100%",
                    align="center",
                    justify="center",
                    spacing="0",
                ),
                rx.hstack(
                    rx.separator(height="95%", orientation="vertical"),
                    align="center",
                    justify="center",
                    height="100%",
                    width="1%",
                ),
                rx.vstack(
                    rx.hstack(
                        rx.text("Completed"),
                    ),
                    rx.scroll_area(
                        rx.foreach(
                            widget["data00"],
                            lambda item : rx.cond(
                                item["section"] == "completed",
                                rx.hstack(
                                    rx.hstack(
                                        rx.icon('arrow_left', height=20, opacity= 0.5, _hover={"opacity": 1}, transition="all 0.3s ease", cursor="pointer", on_click=lambda: WidgetsV2.move_ktask("doing",item["uuid"], item["id"])),
                                        align="center",
                                        justify="center",
                                        width=rx.cond(item["uuid"] == WidgetsV2.k_hover, "22px", "0px"),
                                        opacity= rx.cond(item["uuid"] == WidgetsV2.k_hover, 1, 0),
                                        height="100%",
                                        transition = "all 0.3s ease",
                                        spacing="0",
                                    ),
                                    rx.vstack(
                                        rx.text(
                                            item["task"],
                                            color= Setting.color["texts"],
                                            font_size="16px",
                                        ),
                                        width="100%",
                                        flex="1",
                                        min_width="0",
                                        align="stretch",
                                    ),
                                    rx.hstack(
                                        rx.icon('trash', height=18, opacity=0.5, _hover={"opacity": 1}, transition="all 0.3s ease", cursor="pointer", on_click= lambda: WidgetsV2.delete_ktask(item["uuid"], item["id"])),
                                        align="center",
                                        justify="center",
                                        width=rx.cond(item["uuid"] == WidgetsV2.k_hover, "22px", "0px"),
                                        opacity=rx.cond(item["uuid"] == WidgetsV2.k_hover, 1, 0),
                                        height="100%",
                                        transition="all 0.3s ease",
                                        spacing="0",
                                    ),
                                    padding="8px",
                                    width="100%",
                                    border="1px solid rgba(255, 255, 255, 0.1)",
                                    border_radius="8px",
                                    margin="0px 0px 4px 0px",
                                    on_mouse_over=WidgetsV2.s_hover(item["uuid"]),
                                    on_mouse_out=WidgetsV2.s_hover(),
                                    spacing="1",

                                ),
                                rx.fragment(),
                            ),
                        ),
                    ),
                    rx.spacer(),
                    rx.popover.root(
                        rx.popover.trigger(
                            rx.icon('plus', width="100%", justify="center", opacity=0.5, _hover={"opacity": 1}),
                        ),
                        rx.popover.content(
                            rx.vstack(
                                rx.hstack(
                                    rx.text("Add tasks"),
                                    rx.popover.close(
                                        rx.hstack(
                                            rx.icon(
                                                'x',
                                                opacity=0.5,
                                                size=20,
                                                _hover={"opacity": 1},
                                                on_click = lambda: WidgetsV2.c_ktask,
                                            ),
                                            rx.icon(
                                                'check',
                                                size=20,
                                                opacity=0.5,
                                                _hover={"opacity": 1},
                                                on_click= WidgetsV2.a_ktask("completed", widget["id"])
                                            ),
                                            spacing="1",
                                            align="center",
                                        ),
                                    ),
                                    width="100%",
                                    justify="between",
                                    align="center",
                                ),
                                rx.input(
                                    placeholder="Sleeping",
                                    value = WidgetsV2.ktask,
                                    on_change = lambda: WidgetsV2.e_ktask,
                                    width="100%",
                                    on_key_down = lambda key: rx.cond(
                                        key == "Enter",
                                        WidgetsV2.a_ktask("completed", widget["id"]),
                                        None
                                    ),
                                ),
                            ),
                            on_interact_outside = lambda: WidgetsV2.c_ktask
                        ),
                    ),
                    width="32.2%",
                    height="100%",
                    justify="center",
                    align="center",
                    spacing="0"
                ),
                min_height=0,
                flex="1",
                width="100%",
                spacing="1",
            ),
            **props,
            aspect_ratio=f"{widget["length"]} / 1",
            padding="0.4cqh",
        ),
        overflow="hidden",
        grid_column=f"span {widget["length"]}"
    )

    
def suggestion_box(item, id, function) -> rx.Component:
    itemx = item.split("/")[0]
    return rx.box(
        rx.text(item, white_space="nowrap"),
        border_radius=Setting.smoothness,
        background_color=Setting.color["buttons"],
        padding_left="4px",
        padding_right="4px",
        opacity=0.8,
        _hover={"opacity": 1},
        transition="all 0.3s ease",
        cursor = "pointer",
        width="fit-content",
        margin_bottom="8px",
        on_click = lambda: function(item, id)
    )

def weather_widget(widget) -> rx.Component:
    data = widget["data00"]
    current = widget["data00"][1]["info"].split("_")
    suggestions = widget["data00"][0]["suggested_location"].split("_")
    location = data[0]["location"].split("/")
    def weather_widget_component(item) -> rx.Component:
        data = item.split("_")
        return rx.vstack(
            rx.text(data[3], weight="bold"),
            rx.image(f"/weather_icons/{data[4]}", height="36px", width="auto", padding_right="4px"),
            rx.text(f"{data[0]}°", weight="bold", font_size="24px"),
            rx.hstack(rx.icon("thermometer", size=16), rx.text(f"{data[1]}°", weight="medium", trim="both"), spacing="1", align="center", height="16px", width="95%",),
            rx.hstack(rx.icon("droplet", size=16), rx.text(f"{data[2]}%", weight="medium", trim="both"), spacing="1", align="center", height="16px", width="95%",),
            height="100%",
            width="100%",
            border_radius="4px",
            border = "1px solid rgba(255, 255, 255, 0.1)",
            align="center",
            spacing="1",
            opacity=0.98,
        )
    return rx.box(
        rx.vstack(
            rx.hstack(
                rx.image(
                    src=f"/weather_icons/{current[6]}",
                    width="auto",
                    opacity=1,
                ),
                rx.text(
                    rx.cond(
                        widget["data00"][0]["show_country"] == "False", location[0], f"{location[0]} / {location[1]}"
                    ), 
                    font_size="20px", 
                    weight="bold", 
                    trim="both"
                ),
                rx.spacer(),
                rx.icon('rotate-cw', size=16, opacity=0.5, _hover={"opacity": 1}, on_click=WidgetsV2.update_widget(widget["id"]), transition="all 0.3s ease"),
                rx.dialog.root(
                    rx.dialog.trigger(rx.icon('settings', size=16, opacity=0.5, _hover={"opacity": 1}, transition="all 0.3s ease")), # TODO HERE
                    rx.dialog.content(
                        rx.vstack(
                            rx.hstack(
                                rx.text("Edit Widget: Weather", weight="bold"),
                                rx.spacer(),
                                rx.dialog.close(
                                    rx.hstack(
                                        rx.icon('save', size=16, opacity=0.5, _hover={"opacity": 1}, transition= "all 0.3s ease", on_click=WidgetsV2.save_weather(widget["id"])),
                                        rx.icon('x', size=16, opacity=0.5, _hover={"opacity": 1}, transition="all 0.3s ease", on_click=lambda: WidgetsV2.clear_suggestions),

                                    ),
                                ),
                                width="100%",
                            ),
                            rx.vstack(
                                rx.hstack(
                                    rx.text("Location: ", font_size="16px"),
                                    rx.input(placeholder="Any favorites?", size="2", flex="1", value= WidgetsV2.weather_suggestion, on_change= lambda val: WidgetsV2.query_suggestions_weather(val, widget["id"])),
                                    align="center",
                                    width="100%",
                                ),
                                
                                rx.scroll_area(
                                    rx.hstack(
                                        rx.foreach(
                                            suggestions,
                                            lambda suggestion: suggestion_box(suggestion, widget["id"], WidgetsV2.query_suggestions_weather)
                                        ),
                                        width="100%",
                                    ),
                                    type="auto",
                                    scrollbars="horizontal",
                                    padding="4px",
                                    width="100%",
                                    border_radius=Setting.smoothness,
                                ),
                                **sprops
                            ),
                            rx.hstack(
                                rx.text(f"Timezone: {data[0]["timezone"]}", font_size="16px"),
                                rx.spacer(),
                                rx.button("Detect automatically", on_click= WidgetsV2.detect_timezone(widget["id"])),
                                align="center",
                                **sprops
                            ),
                            rx.hstack(
                                rx.text("Show country: ", font_size="16px"),
                                rx.checkbox(
                                    default_checked = rx.cond(widget["data00"][0]["show_country"] == "False", False, True),
                                    on_change = lambda val: WidgetsV2.toggle_weather(val, widget["id"]),
                                ),
                                align="center",
                                **sprops
                            ),
                            width="100%",
                            height="100%"
                        ),
                        height="50vh",
                        width="80vw",
                    ),
                ),
                rx.icon('trash', size=16, opacity=0.5, _hover={"opacity": 1}, on_click=Dashboard.delete_widget(widget["id"]), transition="all 0.3s ease"),
                align="center",
                width="100%",
                height="32px",
            ),
            rx.hstack(
                rx.hstack(
                    rx.text(current[0], font_size="120px", padding_left="16px", trim="both", weight="bold"),
                    rx.text("°", font_size="36px"),
                    spacing="1",
                    width="45%"
                ),
                rx.vstack(
                    rx.text(current[5]),
                    rx.vstack(
                        rx.hstack(
                            rx.icon("chevron-up"),
                            rx.text(f"{current[1]}°"),
                            rx.separator(height="100%", orientation="vertical"),
                            rx.icon("chevron-down"),
                            rx.text(f"{current[2]}°"),
                            spacing="2"
                        ),
                        rx.separator(width="100%"),
                        rx.hstack(
                            rx.icon("thermometer"),
                            rx.text(f"{current[3]}°"),
                            rx.separator(height="100%", orientation="vertical"),
                            rx.icon("droplet"),
                            rx.text(f"{current[4]}%"),
                            spacing="2"
                        ),
                    ),

                    spacing="1",
                    height="100%",
                    justify="center",
                    padding_right="16px",
                ),
                width="100%",
                spacing="2",
                align="center",
                height="35%",
            ),
            rx.separator(),
            rx.vstack(
                rx.text("Weather forecast for next 6 days", padding_left="8px"),
                rx.grid(
                    weather_widget_component(data[2]["forecast01"]),
                    weather_widget_component(data[3]["forecast02"]),
                    weather_widget_component(data[4]["forecast03"]),
                    weather_widget_component(data[5]["forecast04"]),
                    weather_widget_component(data[6]["forecast05"]),
                    weather_widget_component(data[7]["forecast06"]),
                    height="100%",
                    columns="6",
                    width="100%",
                    gap="4px",
                ),
                align="center",
                flex="1",
                width="100%",
                border_radius=Setting.smoothness
            ),
            spacing="2",
            **props,
            aspect_ratio=f"{widget["length"]} / 1",
            padding = "8px",
        ),
        overflow="hidden",
        grid_column=f"span {widget["length"]}",
    )

def worldclock_widget(widget) -> rx.Component:
    h = widget["data00"][1]["h"].to(float)
    m = widget["data00"][1]["m"].to(float)
    s = widget["data00"][1]["s"].to(float)
    suggestions = widget["data00"][0]["suggested_timezones"].split("_")
    location = widget["data00"][0]["timezone"].split("/")
    return rx.box(
        rx.vstack(
            rx.hstack(
                rx.icon("clock", size=26),
                rx.text(
                    rx.cond(
                        widget["data00"][0]["show_continents"] == "False", location[0], f"{location[0]} / {location[1]}"
                    ), 
                    font_size="20px", 
                    weight="bold", 
                    trim="both"
                ),
                rx.spacer(),
                rx.dialog.root(
                    rx.dialog.trigger(rx.icon('settings', size=16, opacity=0.5, _hover={"opacity": 1.0}, transtion = "0.3s all ease")),
                    rx.dialog.content(
                        rx.vstack(
                            rx.hstack(
                                rx.text("Edit Widget: World Clock", weight="bold"),
                                rx.spacer(),
                                rx.dialog.close(
                                    rx.hstack(
                                        rx.icon('save', size=16, opacity=0.5, _hover={"opacity": 1}, on_click= WidgetsV2.save_clock(widget["id"])),
                                        rx.icon('x', size=16, opacity=0.5, _hover={"opacity": 1}, on_click=WidgetsV2.clear_clock_sugg)
                                    ),
                                ),
                                width="100%",
                            ),
                            rx.vstack(
                                rx.hstack(
                                    rx.text("Location: ", font_size="16px"),
                                    rx.input(placeholder = "Any favorites?", size="2", flex="1", value = WidgetsV2.clock_suggestion, on_change= lambda val: WidgetsV2.query_suggestions_clock(val, widget["id"])),
                                    align="center",
                                    width="100%",
                                ),
                                rx.scroll_area(
                                    rx.hstack(
                                        rx.foreach(
                                            suggestions,
                                            lambda suggestion: suggestion_box(suggestion, widget["id"], WidgetsV2.query_suggestions_clock)
                                        ),
                                    ),
                                    type = "auto",
                                    scrollbars ="horizontal",
                                    padding="4px",
                                    width="100%",
                                    border_radius="Setting.smoothness"
                                ),
                                width="100%",
                                border=  b,
                                padding="8px",
                                border_radius=Setting.smoothness,
                            ),
                            rx.hstack(
                                rx.text("Show continents: ", font_size="16px"),
                                rx.checkbox(
                                    default_checked = rx.cond(widget["data00"][0]["show_continents"] == "False", False, True),
                                    on_change = lambda val: WidgetsV2.toggle_clock(val, widget["id"]),
                                ),
                                align="center",
                                width="100%",
                                border = b,
                                padding = "8px",
                                border_Radius=Setting.smoothness
                            ),
                            height="100%", width="100%",
                        ),
                        height="50vh",
                        width="80vw",
                    ),
                ),
                rx.icon('trash', size=16, opacity=0.5, _hover={"opacity": 1}, on_click=Dashboard.delete_widget(widget["id"])),
                height="32px",
                width="100%",
                align="center"
            ),
            rx.vstack(
                rx.el.svg(
                    rx.el.svg.circle(
                        cx = 175,
                        cy = 175,
                        r = 165,
                        fill = "var(--gray-4)",
                    ),
                    rx.el.svg.g( # Hours
                        rx.el.svg.line(
                            x1 = 175,
                            y1 = 175,
                            x2 = 175,
                            y2 = 70 ,
                            stroke = "var(--gray-9)",
                            stroke_width= "20",
                            stroke_linecap = "round",
                        ),
                        style = {
                            "transform": f"rotate({h}deg)",
                            "transformOrigin": "175px 175px",
                            "transition": "transform 0.3s ease"
                        }
                    ),
                    rx.el.svg.g( # Minutes
                        rx.el.svg.line(
                            x1 = 175,
                            y1 = 175,
                            x2 = 175,
                            y2 = 40 ,
                            stroke = "var(--gray-7)",
                            stroke_width= "20",
                            stroke_linecap = "round",
                        ),
                        style = {
                            "transform": f"rotate({m}deg)",
                            "transformOrigin": "175px 175px",
                            "transition": "transform 0.3s ease",
                        }
                    ),
                    rx.el.svg.g( # Seconds
                        rx.el.svg.line(
                            x1 = 175, x2 = 175, y1 = 175, y2 = 25,
                            stroke = "transparent",
                            stroke_width = "2"
                        ),
                        rx.el.svg.circle(
                            cx = 175, cy = 25,
                            r = 10,
                            fill = "var(--gray-11)"
                        ),
                        style = {
                            "transform": f"rotate({s}deg)",
                            "transformOrigin": "175px 175px",
                            "transition": "transform 0.3s ease",
                        }
                    ),
                    rx.el.svg.text(
                      widget["data00"][1]["info_time"],
                      x = 175,
                      y = 300,
                      fill = Setting.color["texts"],
                      font_weight = "bold",
                      text_anchor = "middle",
                      dominant_baseline = "central",
                    ),
                    rx.el.svg.text(
                      widget["data00"][1]["info_date"],
                      x = 175,
                      y = 325,
                      fill = Setting.color["texts"],
                      font_weight = "bold",
                      text_anchor = "middle",
                      dominant_baseline = "central",
                    ),
                    view_box = "0 0 350 350",
                    height="350px",
                    width="350px",
                ),
                width="100%",
                flex = "1",
                align="center",
                justify="center"
            ),
            **props,
            aspect_ratio=f"{widget["length"]} / 1",
            padding = "8px",
        ),
        overflow="hidden",
        grid_column=f"span {widget["length"]}",
    )

def bookmarks_widget(widget) -> rx.Component:
    def edit(item) -> rx.Component:
        return rx.hstack(
            rx.text("Edit link: "),
            rx.input(placeholder=item["link"], flex="1", surface="soft", value = item["link"], on_change = lambda val: WidgetsV2.edit_link(val, item["uuid"])),
            align="center",
            width="100%"
    )
    coll = widget["data00"][0]["nog"].to(str)
    return rx.box(
        rx.vstack(
            rx.hstack(
                rx.icon('bookmark', size=26),
                rx.text("Bookmarks", weight="bold", font_size="20px", trim="both"),
                
                rx.spacer(),
                rx.dialog.root(
                    rx.dialog.trigger(
                        rx.icon('settings', size=16, opacity=0.5, _hover={"opacity":1}, transition = "all 0.3s ease"),
                    ),
                    rx.dialog.content(
                        rx.vstack(
                            rx.hstack(
                                rx.text("Edit Widget: Bookmark", weight="bold"),
                                rx.spacer(),
                                rx.dialog.close(
                                    rx.hstack(
                                        rx.icon('save', size=16, opacity=0.5, _hover={"opacity": 1})
                                    ),
                                ),
                                width="100%",
                                align="center",
                            ),
                            rx.vstack(
                                rx.text("Widget Length"),
                                rx.segmented_control.root(
                                    rx.foreach(
                                        Setting.wprx,
                                        lambda x: rx.segmented_control.item(x, value = x.to(str)),
                                    ),
                                    value = widget["length"].to(str),
                                    on_change = WidgetsV2.set_length(widget["id"]),
                                    width="100%"
                                ),
                                width="100%",
                                border = b,
                                padding="8px",
                                border_radius = Setting.smoothness
                            ),
                            rx.vstack(
                                rx.text(f"Number of links slot: {widget["data00"][0]["nols"]}"),
                                rx.segmented_control.root(
                                    rx.foreach(
                                        ["4", "8", "12", "16", "24", "32", "40", "48", "56", "64", "68"],
                                        lambda item: rx.segmented_control.item(item, value=item),
                                    ),
                                    value = widget["data00"][0]["nols"],
                                    on_change = lambda val: WidgetsV2.change_nols(val, widget["id"])
                                ),
                                rx.text("* Links will automatically deleted if slot are reduced.", opacity=0.5, font_size="12px"),
                                width="100%",
                                border= b,
                                padding = "8px",
                                border_radius=Setting.smoothness,
                            ),
                            rx.scroll_area(
                                rx.vstack(
                                    rx.foreach(
                                        widget["data00"][1:],
                                        lambda item: edit(item),
                                    ),
                                ),
                                border= b,
                                padding="8px",
                                border_radius = Setting.smoothness,
                                flex="1",
                                width="100%",
                            ),
                            width="100%",
                            height="100%",
                        ),
                        height="80vh",
                        width="80vw",
                    ),
                ),
                
                rx.icon('trash', size=16, opacity=0.5, _hover={"opacity": 1}, transition = "all 0.3s ease", on_click=Dashboard.delete_widget(widget["id"])),
        
                width="100%",
                align="center"
            ),
            rx.scroll_area(
                rx.grid(
                    rx.foreach(
                        widget["data00"][1:],
                        lambda item: rx.hover_card.root(
                            rx.hover_card.trigger(
                                rx.hstack(
                                    rx.icon('link', on_click=rx.redirect(item["link"], is_external=True), cursor = "pointer", opacity=0.5, _hover={"opacity": 1}, transition = "0.3s all ease"),
                                    align="center",
                                    justify="center",
                                    border=b,
                                    border_radius=Setting.smoothness,
                                    width="100%", 
                                    height="100%",
                                ),
                            ),
                            rx.hover_card.content(
                                rx.text(f"Preview Link: {item["link"]}"),
                            ),
                        ),
                    ),
                    grid_template_columns=f"repeat({coll}, minmax(0, 1fr))",
                    gap = "8px",
                    height="100%",
                    width="100%",
                ),
                flex="1",
                width="100%",
            ),
            **props,
            aspect_ratio=f"{widget["length"]} / 1",
            padding="8px",
        ),
        overflow="hidden",
        grid_column=f"span {widget["length"]}"
    )

def countdown_widget(widget) -> rx.Component:

    def countdown_box(value, desc) -> rx.Component:
        return rx.box(
            rx.vstack(
                rx.text(value, font_size="72px", weight="bold"),
                rx.text(desc, position = "absolute", padding_top="100px"),
                align="center", justify="center",
                height="100%", width="100%"
            ),
            border = b, border_radius= Setting.smoothness,
            align="center", justify="center",
            width="100%", 
            height="100%",
            position = "relative"
        )

    return rx.box(
        rx.vstack(
            rx.hstack(
                rx.icon('hourglass', size=26),
                rx.vstack(
                    rx.text(widget["data00"][0]["name"], font_size="20px", weight="bold", trim="both"),
                    rx.text(widget["data00"][0]["target"], font_size="12px", opacity=0.5, trim="both"),
                ),
                rx.spacer(),
                rx.dialog.root( 
                    rx.dialog.trigger(rx.icon('settings', size=16, opacity=0.5, _hover={"opacity": 1}, transition = "0.3s all ease")),
                    rx.dialog.content(
                        rx.vstack(
                            rx.hstack(
                                rx.text("Edit Widget: Countdown", weight="bold"),
                                rx.spacer(),
                                rx.icon('save', size=16, opacity=0.5, _hover={"opacity": 1}, on_click=WidgetsV2.save_countdown(widget["id"])),
                                rx.dialog.close(rx.icon('x', size=16, opacity=0.5, _hover = {"opacity": 1}, on_click=WidgetsV2.clear_cd_field()),),
                                align="center",
                                width="100%"
                            ),
                            rx.vstack(
                                rx.vstack(
                                    rx.hstack(
                                        rx.text("Countdown Name"),
                                        rx.spacer(),
                                        rx.text("Texts", opacity=0.5),
                                        width="100%",
                                        align="center"
                                    ),
                                    rx.input(placeholder = "2027 Countdown", width="100%", value = WidgetsV2.cd_name, on_change = WidgetsV2.edit_name_cd),
                                    width="100%",
                                    spacing="1",
                                ),
                                rx.hstack(
                                    rx.vstack(
                                        rx.hstack(
                                            rx.text("Date"),
                                            rx.spacer(),
                                            rx.text("YYYY-MM-DD", opacity=0.5),
                                            width="100%",
                                            align="center"
                                        ),
                                        rx.input(placeholder = "2027-01-01", width="100%", value = WidgetsV2.cd_field[0], on_change= lambda val: WidgetsV2.edit_field_cd(0, val)),
                                        width="49%",
                                        spacing="0",
                                    ),
                                    rx.spacer(),
                                    rx.vstack(
                                        rx.hstack(
                                            rx.text("Time"),
                                            rx.spacer(),
                                            rx.text("HH:MM:SS", opacity=0.5),
                                            width="100%",
                                            align="center"
                                        ),
                                        rx.input(placeholder = "00:00:00", width="100%", value = WidgetsV2.cd_field[1], on_change= lambda val: WidgetsV2.edit_field_cd(1, val)),
                                        width="49%",
                                        spacing="0"
                                    ),
                                    width="100%",
                                    spacing="0"
                                ),
                                rx.hstack(
                                    rx.vstack(
                                        rx.hstack(
                                            rx.text("Timezone"),
                                            rx.spacer(),
                                            rx.text("+0000", opacity=0.5),
                                            width="100%",
                                            align="center"
                                        ),
                                        rx.input(placeholder = "+0800", width="100%", value = WidgetsV2.cd_field[2], on_change= lambda val: WidgetsV2.edit_field_cd(2, val)),
                                        width="49%",
                                        spacing="1"
                                    ),
                                    rx.spacer(),
                                    rx.vstack(
                                        rx.text("Widget Length"),
                                        rx.segmented_control.root(
                                            rx.foreach(
                                                Setting.wprx,
                                                lambda x: rx.segmented_control.item(x, value = x.to(str)),
                                            ),
                                            value = widget["length"].to(str),
                                            on_change = lambda val: WidgetsV2.set_length(widget["id"], val),
                                            width="100%",
                                        ),
                                        spacing="1",
                                        width="49%"
                                    ),
                                    width="100%",
                                    spacing="0"
                                ),
                                **sprops
                            ),
                            
                            width="100%", height="100%",
                        ),
                        height="50vh",
                        width="80vw",
                    ),
                ),
                rx.icon('trash', size=16, opacity=0.5, _hover={"opacity": 1}, transition = "0.3s ease all", on_click=Dashboard.delete_widget(widget["id"])),
                align="center",
                width="100%",
                height="32px",
            ),
            rx.cond(
                widget["data00"][1]["passed"] == "False",
                rx.vstack(
                    rx.grid(
                        countdown_box(widget["data00"][1]["days"], "Days"),
                        countdown_box(widget["data00"][1]["hours"], "Hours"),
                        countdown_box(widget["data00"][1]["minutes"], "Minutes"),
                        countdown_box(widget["data00"][1]["seconds"], "Seconds"),
                        columns = "2",
                        gap = "8px",
                        height="100%",
                        width="100%"
                    ),
                    flex="1",
                    width="100%",
                ),
                rx.center(
                    rx.vstack(
                        rx.text("Time is passed.", weight="bold", trim="both", font_size="40px", padding = "8px", border =b , border_radius = Setting.smoothness),
                    ),
                    height="100%", width="100%"
                ),
            ),
            
            **props,
            aspect_ratio=f"{widget["length"]} / 1",
            padding="8px",
        ),
        overflow="hidden",
        grid_column=f"span {widget["length"]}"
    )

def quote_widget(widget) -> rx.Component:
    data = widget["data00"][0]
    return rx.box(
        rx.vstack(
            rx.hstack(
                rx.icon('quote', style={"transform": "scaleX(-1)"}, size=26),
                rx.text("Quote of the day", weight="bold", trim="both", font_size="20px"),
                rx.spacer(),
                rx.dialog.root(
                    rx.dialog.trigger(rx.icon('settings', size=16, opacity=0.5, _hover={"opacity": 1}, transition = "0.3s all ease")),
                
                    rx.dialog.content(
                        rx.vstack(
                            rx.hstack(
                                rx.text("Edit Widget: Today Quote", weight="bold",),
                                rx.spacer(),
                                rx.dialog.close(
                                    rx.hstack(
                                        rx.icon('x', size=16, opacity=0.5, _hover={"opacity": 1}, transition = "0.3s all ease")
                                    ),
                                ),
                                width="100%"
                            ),
                            rx.vstack(
                                rx.text("Widget Length"),
                                rx.segmented_control.root(
                                    rx.foreach(
                                        Setting.wprx,
                                        lambda x: rx.segmented_control.item(x, value = x.to(str)),
                                    ),
                                    on_change= lambda val: WidgetsV2.set_length(widget["id"], val),
                                    value = widget["length"].to(str),
                                    width="100%",
                                ),  
                                **sprops
                            ),
                            spacing="2",
                            width="100%"
                        ),
                        height="50vh",
                        width="80vw",
                    ),
                ),
                rx.icon('trash', size=16, opacity=0.5, _hover={"opacity": 1}, transition = "0.3s all ease", on_click=Dashboard.delete_widget(widget["id"])),
                align="center",
                width="100%",
            ),
            rx.vstack(
                rx.spacer(),
                rx.vstack(
                    rx.hstack(
                        rx.text("❝", weight="bold", font_size="32px", trim="both"),
                        rx.text(data["quote"], weight="bold"),
                        spacing="2",
                        align="start",
                    ),
                    rx.hstack(
                        rx.text(f"— {data["author"]}", opacity = 0.5),
                        align="center",
                        justify="end",
                        width="100%",
                    ),
                    border = b, border_radius = Setting.smoothness,
                    padding = "20px",
                    spacing = "1",
                ),
                rx.spacer(),

                rx.hstack(
                    rx.text(data["date"], opacity = 0.5),
                    rx.hstack(rx.spacer(), rx.link("ZenQuotes", opacity = 0.5, href="https://zenquotes.io/", is_external= True), position = "absolute", width="100%", spacing="0"),
                    width="100%",
                    align="center",
                    justify="center",
                    position = "relative"
                ),
                flex="1",
                width="100%",
            ),
            **props,
            aspect_ratio=f"{widget["length"]} / 1",
            padding="8px",
        ),
        overflow="hidden",
        grid_column=f"span {widget["length"]}"
    )
