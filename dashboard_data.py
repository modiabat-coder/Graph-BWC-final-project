"""Data preparation, summary metrics, and shared dashboard styling."""

from types import SimpleNamespace

import pandas as pd
from IPython.display import display


FONT_FAMILY = "Segoe UI, Inter, Source Sans Pro, Arial, sans-serif"
DARK_NAVY = "#0B1F33"
TEAL = "#0F766E"
TEXT_COLOR = "#1F2937"
GRID_COLOR = "#E5E7EB"
CARD_BACKGROUND = "#FFFFFF"

TB_SCALE = [
    "#FFF7EC",
    "#FEE8C8",
    "#FDBB84",
    "#FC8D59",
    "#E34A33",
    "#B30000",
]

HEALTH_SCALE = [
    "#EFF6FF",
    "#BFDBFE",
    "#60A5FA",
    "#2563EB",
    "#1E40AF",
    "#0B1F33",
]

RELATIONSHIP_SCALE = [
    "#E0F2FE",
    "#7DD3FC",
    "#38BDF8",
    "#0F766E",
    "#0B1F33",
]


def apply_bi_chart_style(fig, height, grid=True):
    """Apply a consistent Power BI/Tableau-inspired Plotly style."""
    fig.update_layout(
        template="plotly_white",
        height=height,
        paper_bgcolor=CARD_BACKGROUND,
        plot_bgcolor=CARD_BACKGROUND,
        font=dict(
            family=FONT_FAMILY,
            size=12,
            color=TEXT_COLOR,
        ),
        title=dict(
            font=dict(size=16, color=DARK_NAVY),
            x=0.01,
        ),
        hoverlabel=dict(
            bgcolor=CARD_BACKGROUND,
            bordercolor=GRID_COLOR,
            font_size=12,
            font_family=FONT_FAMILY,
            font_color=TEXT_COLOR,
        ),
    )
    fig.update_xaxes(
        showgrid=grid,
        gridcolor=GRID_COLOR,
        zeroline=False,
        linecolor=GRID_COLOR,
        tickfont=dict(size=11, color=TEXT_COLOR),
        title_font=dict(size=12, color=DARK_NAVY),
    )
    fig.update_yaxes(
        showgrid=False,
        zeroline=False,
        linecolor=GRID_COLOR,
        tickfont=dict(size=11, color=TEXT_COLOR),
        title_font=dict(size=12, color=DARK_NAVY),
    )
    return fig


def load_indicator(path, value_column):
    """Load, reshape, and clean one wide-format country indicator."""
    data = pd.read_csv(path).melt(
        id_vars=["geo", "name"],
        var_name="year",
        value_name=value_column,
    )
    data["year"] = pd.to_numeric(data["year"], errors="coerce")
    data[value_column] = pd.to_numeric(data[value_column], errors="coerce")
    data["geo"] = data["geo"].astype("string").str.strip().str.upper()
    data["name"] = data["name"].astype("string").str.strip()
    data = data.dropna(subset=["geo", "name", "year"]).copy()
    data["year"] = data["year"].astype(int)
    return data.drop_duplicates(
        subset=["geo", "name", "year"]
    ).reset_index(drop=True)


def select_analysis_year(data, value_column, coverage_fraction=0.80):
    """Return the latest year with adequate reporting coverage."""
    coverage = (
        data.dropna(subset=[value_column])
        .groupby("year")["geo"]
        .nunique()
        .sort_index()
    )
    if coverage.empty:
        raise ValueError(f"No valid observations were found for {value_column}.")

    minimum_coverage = coverage.max() * coverage_fraction
    return int(coverage[coverage >= minimum_coverage].index.max())


def prepare_indicator(data, value_column):
    """Prepare latest-year metrics and top/bottom country rankings."""
    year = select_analysis_year(data, value_column)
    latest = (
        data.query("year == @year")
        .dropna(subset=[value_column])
        .sort_values("name")
        .reset_index(drop=True)
    )
    positive = latest.query(f"{value_column} > 0").copy()
    highest_row = latest.loc[latest[value_column].idxmax()]

    if positive.empty:
        lowest_country = "Not available"
        lowest_value = float("nan")
    else:
        lowest_row = positive.loc[positive[value_column].idxmin()]
        lowest_country = lowest_row["name"]
        lowest_value = lowest_row[value_column]

    return SimpleNamespace(
        year=year,
        latest=latest,
        average=latest[value_column].mean(),
        median=latest[value_column].median(),
        country_count=latest["name"].nunique(),
        highest_country=highest_row["name"],
        highest_value=highest_row[value_column],
        lowest_country=lowest_country,
        lowest_value=lowest_value,
        top=(
            latest.nlargest(10, value_column)
            .sort_values(value_column)
            .reset_index(drop=True)
        ),
        bottom=(
            positive.nsmallest(10, value_column)
            .sort_values(value_column, ascending=False)
            .reset_index(drop=True)
        ),
    )


def describe_tb_skew(average, median):
    """Describe the mean/median relationship using the original wording."""
    if average > median:
        return (
            "The distribution appears right-skewed because the mean is "
            "higher than the median."
        )
    if average < median:
        return (
            "The distribution does not appear right-skewed because the mean "
            "is lower than the median."
        )
    return (
        "The distribution appears approximately balanced because the "
        "mean and median are very similar."
    )


def interpret_correlation(value):
    """Return the formatted coefficient and its original interpretation."""
    if pd.isna(value):
        return (
            "Not available",
            "the correlation could not be calculated from the available observations",
        )

    if value <= -0.70:
        interpretation = "a strong negative linear relationship"
    elif value <= -0.40:
        interpretation = "a moderate negative linear relationship"
    elif value <= -0.20:
        interpretation = "a weak negative linear relationship"
    elif value < 0.20:
        interpretation = "little or no linear relationship"
    elif value < 0.40:
        interpretation = "a weak positive linear relationship"
    elif value < 0.70:
        interpretation = "a moderate positive linear relationship"
    else:
        interpretation = "a strong positive linear relationship"
    return f"{value:.3f}", interpretation


tb_long = load_indicator("data/tb_incidence.csv", "tb_incidence")
health_long = load_indicator(
    "data/health_expenditure.csv",
    "health_expenditure",
)

df = pd.merge(
    tb_long,
    health_long,
    on=["geo", "name", "year"],
    how="inner",
).dropna(
    subset=["tb_incidence", "health_expenditure"]
).reset_index(drop=True)

tb = prepare_indicator(tb_long, "tb_incidence")
tb.skew_summary = describe_tb_skew(tb.average, tb.median)
health = prepare_indicator(health_long, "health_expenditure")

relationship_year = select_analysis_year(df, "health_expenditure")
relationship_data = (
    df.query("year == @relationship_year")
    .dropna(subset=["tb_incidence", "health_expenditure"])
    .reset_index(drop=True)
    .assign(analysis_year=relationship_year)
)
relationship_count = relationship_data["name"].nunique()

if (
    len(relationship_data) >= 2
    and relationship_data["tb_incidence"].nunique() > 1
    and relationship_data["health_expenditure"].nunique() > 1
):
    correlation = relationship_data[
        ["tb_incidence", "health_expenditure"]
    ].corr(method="pearson").iloc[0, 1]
else:
    correlation = float("nan")

correlation_text, correlation_interpretation = interpret_correlation(correlation)
relationship = SimpleNamespace(
    year=relationship_year,
    data=relationship_data,
    country_count=relationship_count,
    correlation=correlation,
    correlation_text=correlation_text,
    interpretation=correlation_interpretation,
    label=(
        correlation_interpretation
        .replace("a ", "")
        .replace(" linear relationship", "")
        .title()
    ),
)
