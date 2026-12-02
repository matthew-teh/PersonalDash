import reflex as rx
from . import FDpages

style = {
    "font_family" : "Google Sans Flex"
}

app = rx.App(
    style=style, # type: ignore
    stylesheets=[
        "https://fonts.googleapis.com/css2?family=Google+Sans+Flex:opsz,wght@1..144,1..1000&display=swap"
    ]
)

