import dash_bootstrap_components as dbc
from dash import Dash, html
from src.components.layout import create_layout
import src.components.callbacks
import pandas as pd
from src.utils.database_utils import init_db


# Initialize application
app = Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP])

# Initialize database connection
init_db()

# Build dashboard
app.layout = create_layout()

if __name__ == '__main__':
    app.run(debug=True)
