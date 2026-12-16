import reflex as rx
from reflex.plugins import SitemapPlugin


config = rx.Config(
    app_name="admin_expenses",
    backend_host="127.0.0.1",
    telemetry_enabled=False,
    show_built_with_reflex=False,
    disable_plugins=[SitemapPlugin],
)
