"""Reusable Plotly and narrative components for the dashboard."""

import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from IPython.display import HTML
from plotly.subplots import make_subplots

from dashboard_data import (
    DARK_NAVY,
    FONT_FAMILY,
    RELATIONSHIP_SCALE,
    TEAL,
    TEXT_COLOR,
    apply_bi_chart_style,
)


def _chart_title(text, size):
    return dict(text=text, font=dict(size=size, color=DARK_NAVY), x=0.01)


def _chart_font():
    return dict(family=FONT_FAMILY, size=16, color=TEXT_COLOR)


def _chart_hoverlabel():
    return dict(font_size=16, font_family=FONT_FAMILY)


def _axis_title(text):
    return dict(text=text, font=dict(size=15, color=DARK_NAVY))


def make_indicator_map(
    data,
    value_column,
    color_scale,
    value_label,
    hover_format,
    title,
):
    """Build a consistently styled global indicator map."""
    fig = px.choropleth(
        data,
        locations="geo",
        locationmode="ISO-3",
        color=value_column,
        hover_name="name",
        hover_data={
            "geo": False,
            value_column: hover_format,
        },
        color_continuous_scale=color_scale,
        labels={value_column: value_label},
    )

    fig.update_geos(
        showframe=False,
        showcoastlines=True,
        coastlinecolor="#94A3B8",
        showcountries=True,
        countrycolor="#CBD5E1",
        projection_type="natural earth",
        projection_scale=1.18,
    )

    fig.update_layout(
        title=_chart_title(title, 22),
        height=420,
        margin=dict(l=0, r=0, t=34, b=0),
        font=_chart_font(),
        hoverlabel=_chart_hoverlabel(),
        coloraxis_showscale=False,
    )

    return apply_bi_chart_style(fig, height=420, grid=False)


def make_ranking_bar(
    data,
    value_column,
    color_scale,
    value_label,
    text_format,
    hover_template,
    title,
):
    """Build a consistently styled horizontal country ranking."""
    fig = px.bar(
        data,
        x=value_column,
        y="name",
        orientation="h",
        text_auto=text_format,
        color=value_column,
        color_continuous_scale=color_scale,
        labels={
            "name": "Country",
            value_column: value_label,
        },
    )

    fig.update_traces(
        hovertemplate=hover_template,
        textposition="outside",
        textfont=dict(size=11),
        cliponaxis=False,
    )

    fig.update_layout(
        title=_chart_title(title, 21),
        height=285,
        showlegend=False,
        coloraxis_showscale=False,
        margin=dict(l=0, r=45, t=34, b=10),
        font=_chart_font(),
        hoverlabel=_chart_hoverlabel(),
        xaxis=dict(
            title=_axis_title(value_label),
            tickfont=dict(size=11),
        ),
        yaxis=dict(
            title=None,
            tickfont=dict(size=11),
            automargin=True,
        ),
    )

    return apply_bi_chart_style(fig, height=285)


def make_relationship_plot(data, analysis_year, country_count):
    """Build the scatter, trend line, and TB-distribution subplot."""
    fig = make_subplots(
        rows=1,
        cols=2,
        shared_yaxes=True,
        horizontal_spacing=0.035,
        column_widths=[0.82, 0.18],
        subplot_titles=[
            "Country observations",
            "TB distribution",
        ],
    )

    fig.add_trace(
        go.Scatter(
            x=data["health_expenditure"],
            y=data["tb_incidence"],
            mode="markers",
            name="Countries",
            text=data["name"],
            customdata=data[
                [
                    "geo",
                    "analysis_year",
                ]
            ],
            hovertemplate=(
                "<b>%{text}</b><br>"
                "Health expenditure: %{x:.2f}% of GDP<br>"
                "TB incidence: %{y:,.1f} per 100,000<br>"
                "ISO3: %{customdata[0]}<br>"
                "Year: %{customdata[1]}<extra></extra>"
            ),
            marker=dict(
                size=9,
                opacity=0.76,
                color=data["tb_incidence"],
                coloraxis="coloraxis",
                line=dict(
                    width=0.6,
                    color="#FFFFFF",
                ),
            ),
        ),
        row=1,
        col=1,
    )

    if country_count >= 2 and data["health_expenditure"].nunique() > 1:
        x_values = data["health_expenditure"].to_numpy()
        y_values = data["tb_incidence"].to_numpy()
        slope, intercept = np.polyfit(x_values, y_values, 1)
        regression_x = np.linspace(x_values.min(), x_values.max(), 100)
        regression_y = slope * regression_x + intercept

        fig.add_trace(
            go.Scatter(
                x=regression_x,
                y=regression_y,
                mode="lines",
                name="Linear trend",
                hoverinfo="skip",
                line=dict(
                    width=2.5,
                    dash="dash",
                    color=DARK_NAVY,
                ),
            ),
            row=1,
            col=1,
        )

    fig.add_trace(
        go.Box(
            y=data["tb_incidence"],
            name="TB distribution",
            boxpoints="outliers",
            marker=dict(
                color=TEAL,
                size=5,
                opacity=0.55,
            ),
            line=dict(
                color=TEAL,
                width=2,
            ),
            fillcolor="rgba(15,118,110,0.16)",
            hovertemplate=(
                "TB incidence distribution<br>"
                "%{y:,.1f} per 100,000<extra></extra>"
            ),
            showlegend=False,
        ),
        row=1,
        col=2,
    )

    fig.update_layout(
        title=_chart_title(
            (
                "Relationship Between Current Health Expenditure and "
                f"TB Incidence ({analysis_year})"
            ),
            22,
        ),
        height=480,
        margin=dict(l=30, r=24, t=44, b=30),
        font=_chart_font(),
        hoverlabel=_chart_hoverlabel(),
        coloraxis_colorbar=dict(
            title=_axis_title("TB incidence"),
            tickfont=dict(size=11, color=TEXT_COLOR),
            thickness=14,
            len=0.72,
            x=0.985,
        ),
        coloraxis=dict(colorscale=RELATIONSHIP_SCALE),
        xaxis=dict(
            title=_axis_title("Health expenditure (% of GDP)"),
            tickfont=dict(size=11),
        ),
        yaxis=dict(
            title=_axis_title("TB incidence per 100,000"),
            tickfont=dict(size=11),
        ),
        xaxis2=dict(
            title=dict(text=""),
            showticklabels=False,
            showgrid=False,
            zeroline=False,
        ),
        yaxis2=dict(
            showticklabels=False,
            showgrid=False,
            zeroline=False,
        ),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            font=dict(size=14, color=TEXT_COLOR),
        ),
    )

    return apply_bi_chart_style(fig, height=480)


def make_text_panel(title, paragraphs):
    """Return the shared narrative panel used below dashboard charts."""
    paragraph_html = "\n\n".join(
        (
            '<p style="font-size:15px !important; '
            'line-height:1.45 !important; '
            f'margin-bottom:{"0" if index == len(paragraphs) - 1 else "6px"};">'
            f"{paragraph}"
            "</p>"
        )
        for index, paragraph in enumerate(paragraphs)
    )

    return HTML(
        f"""
<div style="line-height:1.9; color:#222;">

<h3 style="font-size:20px !important; margin-bottom:8px;">{title}</h3>

{paragraph_html}

</div>
"""
    )
