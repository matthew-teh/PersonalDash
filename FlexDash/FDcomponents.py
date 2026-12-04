import reflex as rx

from .FDstates import *
from .FDauth import Auth
from . import FDwidgetsV1
from . import FDwidgetsV2

# ---- SIDEBAR START
def sidebar_items(name: str, image: str, link: str, redirect: bool) -> rx.Component:
    return rx.hstack(
        rx.hstack(
            rx.image(src=f"{image}_{Setting.appearance}.svg", width="1.25cqw", height="auto"),
            rx.cond(Setting.expanded, rx.text(name, font_size="0.8cqw", color=Setting.color["texts"], white_space="nowrap"), rx.fragment()),
            width="100%",
            height="100%",
            align="center",
            justify=rx.cond(Setting.expanded, "start", "center"),
        ),
        opacity = rx.cond(Dashboard.page == link.lower(), 1 , 0.5),
        _hover={"opacity": 1.0},
        transition="all 0.2s ease-in-out",
        width="100%",
        variant="ghost",
        height="4.2cqh",
        on_click= Dashboard.set_page(link, redirect),
        border_radius=Setting.smoothness,
        
        border = rx.cond(
            Dashboard.page == link.lower(), 
            rx.cond(
                Setting.appearance=="dark",
                "0.1cqh solid rgba(255, 255, 255, 0.2)",
                "0.1cqh solid rgba(0, 0, 0, 0.2)"
            ),
            "0.1cqh solid transparent"
            ),
        
        cursor = "pointer",
        padding = "0.8cqh"
    )
def sidebar_items_functional(name: str, image: str, function) -> rx.Component:
    return rx.hstack(
        rx.hstack(
            rx.image(src=f"{image}_{Setting.appearance}.svg", width="1.25cqw", height="auto"),
            rx.cond(Setting.expanded, rx.text(name, font_size="0.8cqw", color=Setting.color["texts"], white_space="nowrap"), ""),
            width="100%",
            height="100%",
            align_items="center",
            justify=rx.cond(Setting.expanded, "start", "center"),
        ),
        opacity = 0.5,
        _hover={"opacity": 1.0},
        transition="opacity 0.2s ease-in-out",
        width="100%",
        variant="ghost",
        border_radius=Setting.smoothness,
        height="4.2cqh",
        on_click=function,
        padding = "0.8cqh",
        cursor = "pointer"
    )

def sidebar_separator(text) -> rx.Component:
    return rx.cond(
        Setting.expanded,
        rx.hstack(
            rx.separator(flex_grow="1"),
            rx.box(width="2cqw"),
            rx.text(text, font_size="0.6cqw", opacity=0.8, white_space="nowrap"),
            rx.box(width="2cqw"),
            rx.separator(flex_grow="1"),
            spacing="0",
            align="center",
            width="100%",
            height="4cqh",
        ),
        rx.hstack(rx.separator(flex_grow="1"), width="100%", spacing="4", align="center", height="2.5cqh"),
    )
def sidebar() -> rx.Component:
    return rx.box(
        rx.vstack(
            rx.hstack(
                rx.image( # 1cqw = px / 2 * 0.1
                    src= rx.cond(
                        Dashboard.hovering,
                        rx.cond(
                            Setting.expanded,
                            f"/lucide_icons/panel_left_close_{Setting.appearance}.svg",
                            f"/lucide_icons/panel_left_open_{Setting.appearance}.svg",
                        ),
                        "/logo_dark.svg", 
                    ),
                    on_mouse_enter=Dashboard.flip_hover,
                    on_mouse_leave=Dashboard.flip_hover,
                    border_radius="4px", 
                    width=rx.cond(Setting.expanded, "19%", "2.8cqh"),
                    height="auto",
                    on_click=Setting.flip_expanded,
                    border="1px solid rgba(255, 255, 255, 0.15)"
                ),
                rx.box(width="0.4cqw"),
                rx.cond(
                    Setting.expanded,                
                    rx.vstack(
                        rx.text("FlexDash V7", weight="bold", font_size="2.8cqh", white_space="nowrap"),
                        rx.text(Auth.logged_username, font_size="1.8cqh", opacity=0.5),
                        spacing="0",    
                        width="100%",
                    ),
                    rx.fragment(),
                ),
                align_items="center",
                height="5cqh",
                spacing="0"
            ),  
            rx.box(height="1.5cqh"),
            rx.vstack(
                sidebar_separator("Widgets Home"),
                rx.box(height="1cqh"),
                sidebar_items("Dashboard", "/lucide_icons/house", "/home", True),
                rx.box(height="1cqh"),
                sidebar_items("Add widgets", "/lucide_icons/shopping_bag", "/widgets", True),
                rx.box(height="1cqh"),
                sidebar_separator("Widgets control"),
                rx.box(height="1cqh"),
                sidebar_items_functional("Refresh all", "/lucide_icons/refresh_cw", Dashboard.update_all_widget),
                rx.box(height="1cqh"),
                sidebar_items_functional("Delete all", "/lucide_icons/trash", Dashboard.delete_all_widget),
                rx.box(height="1cqh"),
                sidebar_separator("Cloud Status"),
                rx.box(height="1cqh"),
                sidebar_items_functional("Sync now", "/lucide_icons/cloud_sync", Dashboard.sync_up_cloud),
                rx.box(height="1cqh"),
                rx.hstack(
                    rx.image(src=f"/lucide_icons/cloud_check_{Setting.appearance}.svg", width="1.25cqw", height="auto"),
                    rx.cond(Setting.expanded,rx.text(Dashboard.sync_status, white_space="nowrap", font_size="0.8cqw"), rx.fragment()),
                    opacity = 0.5,
                    _hover={"opacity": 1.0},
                    transition="opacity 0.2s ease-in-out",
                    variant="ghost",
                    border_radius=Setting.smoothness,
                    width="100%",
                    height="3.8cqh",
                    padding="0.5cqh",
                    justify=rx.cond(Setting.expanded, "start", "center"),
                ),
                rx.box(height="1cqh"),
                rx.flex(
                    rx.vstack(
                        rx.image(src=f"lucide_icons/square_dashed_mouse_pointer_{Setting.appearance}.svg", opacity=rx.cond(Dashboard.parking, 1.0, 0.5), width="1.5cqw", height="auto"),
                        rx.cond(
                            Setting.expanded,
                            rx.cond(
                                Dashboard.parking,
                                rx.text("CURSOR PARKED HERE", opacity=1.0, white_space="nowrap", font_size="1cqw"),
                                rx.text("CURSOR PARKING AREA", opacity=0.5, white_space="nowrap", font_size="1cqw"),
                            ),
                            rx.fragment(),
                        ),
                        align="center",
                        justify="center",
                        height="100%",
                        width="100%",
                        
                    ),
                    height="100%",
                    width="100%",
                    border_radius= Setting.smoothness,
                    background_color = Setting.color["widgets"],
                    cursor="none",
                    on_mouse_enter=Dashboard.sidebar_parking(True),
                    on_mouse_leave=Dashboard.sidebar_parking(False),
                ),

                rx.box(height="1cqh"),
                sidebar_separator("Preferences"),
                rx.box(height="1cqh"),
                sidebar_items("Account", "/lucide_icons/user_round", "/account", True),
                rx.box(height="1cqh"),
                sidebar_items("Settings", "/lucide_icons/settings", "/settings", True),

                width="100%",
                flex = "1",
                justify="center",
                align="center",
                spacing="0"
            ),
            height="100%",
            align="center",
            spacing = "0"
        ),
        width=rx.cond(Setting.expanded, "13%", "2.5%"),
        height="100%",
        padding="0.4cqw",
        border="1px solid rgba(255, 255, 255, 0.1)",
        border_width="0px 1px 0px 0px",
        color=Setting.color["texts"],
        overflow="hidden",
        style={
            "transition" : "width 0.2s ease-in-out",
        },
    )
        


# ---- SIDEBAR ENDS

# ---- WIDGETS STARTS
def widget(name: str, type:str, image:str="", desc: str="", available: bool=False):
    is_active = Dashboard.widget_store_name == type
    return rx.card(
        rx.vstack(
            rx.text(name, weight="bold"),
            rx.cond(
                image,
                rx.image(
                    src=f"{image}_{Setting.appearance}.svg",
                    width="260px",
                    height="260px",
                    border_radius=Setting.smoothness,
                ),

                rx.text("Widget placeholder")
            ),
            rx.box(
                rx.text(desc),
                rx.flex(
                    rx.button(rx.text("Add to dashboard", color=Setting.color["texts"]), border_radius=Setting.smoothness, width="100%", background_color=Setting.color["buttons"], on_click=Dashboard.add_widget(type)),
                    width="100%",
                    opacity=rx.cond(is_active, 1, 0),   
                    transition="all 0.3s ease-in-out",
                    overflow="hidden",
                    max_height=rx.cond(is_active, "60px", "0px",),
                ),
                padding="0px",
                width="100%",
            ),
            overflow="hidden",
            width="100%",
            aspect_ratio="1 / 1",
            align = "center",
            justify="between",
        ),
        on_mouse_enter=Dashboard.set_widget_store_name(type),
        on_mouse_leave=Dashboard.set_widget_store_name(value=""),
        border_radius=Setting.smoothness,
        color=Setting.color["texts"]
    )

def render_widget(item: dict) -> rx.Component:
    return rx.match(
            item["type"].lower(),
            ("crypto_v1", FDwidgetsV1.crypto_widget(item)),
            ("weather_v1", FDwidgetsV1.weather_widget(item)),
            ("worldclock_v1", FDwidgetsV1.worldclock_widget(item)),
            ("pomodoro_v1", FDwidgetsV1.pomodoro_widget(item)),
            ("quicknotes_v1", FDwidgetsV1.quicknotes_widget(item)),
            ("terracd_v1", FDwidgetsV1.terracd_widget(item)),
            ("crypto_v2", FDwidgetsV2.crypto_widget(item)),
            ("checklist_v2", FDwidgetsV2.checklist_widget(item)),
            ("terracd_v2", FDwidgetsV2.terracd_widget(item)),
            ("kanban_v2", FDwidgetsV2.kanban_widget(item)),
            rx.box(),   
    ) #type:ignore
# ---- WIDGETS ENDS

def show_devices(device: list):
    return rx.table.row(
        rx.table.cell(
            rx.cond(
                device[0].contains("|"),
                rx.vstack(
                    rx.text(f"* {device[0].split("|")[1]}"),
                    rx.text(device[0].split("|")[0]),
                    spacing="0"
                ),
                rx.text(device[0])
            ),
        ),
        rx.table.cell(device[1]),
        rx.table.cell(device[2]),
        rx.table.cell(device[3]),
        rx.table.cell(
            rx.dialog.root(
                rx.dialog.trigger(rx.button("Logout", variant='ghost', border_radius=Setting.smoothness, border=f"1px solid {Setting.color["buttons"]}", on_click=Auth.clear)),
                rx.dialog.content(
                    rx.vstack(
                        rx.hstack(
                            rx.text(f"Enter password to continue"),
                            rx.dialog.close(rx.icon('x'), opacity=0.5, _hover={"opacity": 1}),
                            justify="between",
                            width="100%",
                        ),
                        
                        rx.input(
                            placeholder="OvercookChicken", 
                            width="100%", 
                            value=Auth.password_field, 
                            on_change=Auth.set_password,
                            on_key_down=lambda key: rx.cond(
                                key == "Enter",
                                Auth.handle_logout_device(device[4]),
                                None,
                            ),
                            type="password"
                        ),
                        rx.button(rx.text("Continue"), width="100%", on_click=Auth.handle_logout_device(device[4])),
                        width="100%",
                    )
                )
            )
        )
    )

def circle_progress(progress, size, label) -> rx.Component:
    circumference = 251.2
    progress_val = progress
    stroke_dashoffset = circumference - (progress_val * circumference)
    return rx.el.svg(
        rx.el.circle(
            cx="50",
            cy="50",
            r="40",
            fill="none",
            stroke=Setting.color["pages"],
            stroke_width=3,
        ),
        rx.el.circle(
            cx="50",
            cy="50",
            r="40",
            fill="none",
            stroke=Setting.color["texts"],
            stroke_width=3,
            stroke_dasharray=str(circumference),
            stroke_dashoffset=stroke_dashoffset,
            stroke_linecap="round",
            style={
                "transform": "rotate(-90deg)",
                "transform-origin": "50px 50px",
                "transition": "stroke-dashoffset 0.5s ease-in-out",
            },
        ),
        rx.el.text(
            label,
            x="50",
            y="50",
            text_anchor="middle",
            dominant_baseline="central",
            fill=Setting.color["texts"], # Adjusted for your dark background
            font_size="32px",
            font_weight="500",
            opacity=0.8
        ),  #
        view_box="0 0 100 100",
        width=f"7.5cqw",
        height=f"7.5cqw",
        overflow="hidden"
    ) # TODO CURRENCY SYSTEM FOR LIMITING 

def create_link(text, link, external=False, paddin=False) -> rx.Component:
    return rx.el.a(
        text,
        font_size="16px",
        padding= rx.cond(
            paddin,
            "0px 12px 0px 12px",
            "0px"
        ),
        border_radius="4px",
        _hover={"opacity": 2},
        cursor="pointer",
        opacity= rx.cond(Landing.on_page.lower() == link.lower(), 1, 0.8),
        href=link,
        is_external=external
    )
    
def landing_header() -> rx.Component:
    return rx.hstack(
        rx.box(width="15%"),
        rx.image(src="/logo_light.svg", height="100%", width="auto", border_radius="8px",  border="1px solid rgba(255, 255, 255, 0.25)"),
        rx.text("FlexDash", weight="bold", font_size="20px"),
        rx.spacer(),
        rx.hstack(
            create_link("Home", "home", False, True),
            create_link("Explore widgets", "#explore_widgets", False, True),
            create_link("Try it out", "#try", False, True),
            create_link("How it works", "#how_it_works", False, True),
            align="center",
            height="100%"
        ),
        rx.spacer(),
        rx.button(rx.text("Sign In", color="#FFFFFF"), variant="outline", color_scheme="mint", on_click=rx.redirect("/signin"), cursor="pointer"),
        rx.button(rx.text("Sign Up", color="#000000"), background_color="var(--gray-12)", opacity=1, _hover={"opacity": 0.8}, on_click=rx.redirect("/signup"), cursor="pointer"),
        rx.box(width="15%"),
        background_color="var(--gray-2)",
        height="5vh",
        width="100%",
        padding="8px",
        align="center",
        border_bottom="1px solid rgba(255, 255, 255, 0.15)"
    )

def landing_footer() -> rx.Component:
    return rx.hstack(
        rx.box(width="15%"),
        rx.hstack(
            rx.image(src="/logo_light.svg", height="40px", width="auto", border_radius="8px", border="1px solid rgba(255, 255, 255, 0.25)"),
            rx.vstack(
                rx.text("FlexDash", weight="bold", font_size="20px"),
                rx.text("V6.7, 2026", opacity=0.6),
                spacing="0",
                height="100%"
            ),
            align="center",
        ),
        rx.spacer(),
        rx.vstack(
            rx.text("Links", weight="bold"),
            create_link("Home", "#home"),
            create_link("Explore widgets", "#explore_widgets"),
            create_link("Try", "#try"),
            create_link("How it works", "#how_it_works"),
            spacing="2"
        ),
        rx.spacer(),
        rx.vstack(
            rx.text("Social", weight="bold"),
            create_link("Slack", "https://hackclub.enterprise.slack.com/team/U0A9CFG6519", True),
            create_link("GitHub", "https://github.com/matthew-teh", True),
            create_link("Hackatime", "https://hackatime.hackclub.com/@Matthew-Teh", True),
            create_link("Instagram", "https://www.instagram.com/matthew._.teh?avpt=amUyZ2Y0ejR0MjZ5", True),
            spacing="2"
        ),
        rx.spacer(),
        rx.vstack(
            rx.text("Tech Stack", weight="bold"),
            create_link("Python", "https://www.python.org/", True),
            create_link("Reflex", "https://reflex.dev/", True),
            create_link("DragonflyDB", "https://www.dragonflydb.io/", True),
            create_link("Cloudflare Tunnel", "https://developers.cloudflare.com/tunnel/", True),
            create_link("Typesense", "https://typesense.org/", True)
        ),
        rx.spacer(),
        rx.vstack(
            rx.vstack(
                rx.text("Open Source", weight="bold"),
                rx.hstack(
                    rx.box(
                        rx.hstack(
                            rx.text("Available on"),
                            rx.image(src="/lockup-github-16.svg", filter="invert(100%)"), 
                            align="center"
                        ),
                        on_click= rx.redirect("https://github.com/matthew-teh/PersonalDash", is_external=True),
                        hover="none",
                        cursor="pointer",
                    ),
                    align="center",
                    opacity=0.8,
                    _hover={"opacity": 1}
                ),
            ),
            rx.vstack(
                rx.text("Status", weight="bold"),
                create_link("All System Normal", "https://status.flexdasboard.xyz", True),
                spacing="1"
            ),
            spacing="3"
        ),
        rx.box(width="15%"),
        background_color="var(--gray-2)",
        height="22%",
        width="100%",
        padding="32px 8px 8px 8px",
        border_top="1px solid rgba(255, 255, 255, 0.15)"
    )
