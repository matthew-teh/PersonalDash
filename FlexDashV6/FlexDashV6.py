import reflex as rx
from . import FDpages

style = {
    "font_family" : "Inter"
}

app = rx.App(
    style=style, # type: ignore
    stylesheets=[
        "https://fonts.googleapis.com/css2?family=Inter:ital,opsz@0,14..32;1,14..32&display=swap"
    ]
)

