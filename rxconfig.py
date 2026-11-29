import reflex as rx
from FlexDashV6.FDstates import Setting

config = rx.Config(
    app_name="FlexDashV6",
    plugins=[
        rx.plugins.SitemapPlugin(),
        rx.plugins.TailwindV4Plugin(),
        rx.plugins.RadixThemesPlugin(
            theme=rx.theme(
                scaling="100%",
                appearance=Setting.appearance,
                accent_color=Setting.color_name, # type: ignore
            )
        ),
    ]
)