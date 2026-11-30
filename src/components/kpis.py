"""App component for defining KPI calculations.

This module contains functions for calculating KPIs displayed on the app
dashboard including filtering by school district, graduation rate metric,
years of focus, and demographic subgroups of focus.
"""


import pandas as pd

from src.utils import data_utils
from src.utils import queries


def get_statewide_grad_rate(metric, year):
    """Calculate the statewide baseline graduation rate.

    This metric is not impacted by selections of district or subgroup. It is
    a state-level aggregate and uses the subgroup 'All Students' as a baseline
    value.

    Args:
        metric (string): metric used to measure graduation rates
        year (int): year of focus for graduation rate analysis

    Returns:
        string: overall statewide graduation rate, formatted for visualization
    """
    # Query database for overall graduation rate
    overall_grad_rate = queries.get_statewide_grad_rate(metric, year)

    # Format for visualization
    overall_grad_rate_kpi_string = f'{overall_grad_rate:.1f}%'

    return overall_grad_rate_kpi_string


def get_median_grad_rate_disparity(metric, year, subgroups):
    """Calculate the district-level median of graduation rate disparities.

    This metric is not impacted by selections of district. It is a state-level
    aggregate.

    Args:
        metric (string): metric used to measure graduation rates
        year (int): year of focus for graduation rate analysis
        subgroups (list<string>): demographic subgroups of focus for analysis

    Returns:
        string: overall statewide graduation rate, formatted for visualization
    """
    # Query database for median graduation rate disparity
    median_grad_rate_disparity = \
        queries.get_median_grad_rate_disparity(metric, year, subgroups)

    # Format for visualization
    median_grad_rate_disparity_kpi_string = \
        f'{median_grad_rate_disparity:.1f}pp'

    return median_grad_rate_disparity_kpi_string


def get_pct_districts_improving_disparity(metric, start_year,
                                          stop_year, subgroups):
    """Calculate the percentage of districts reducing grad rate disparities.

    This metric is not impacted by selections of district. It is a state-level
    aggregate.

    Args:
        metric (string): metric used to measure graduation rates
        start_year (int): minimum year of focus for graduation rate analysis
        stop_year (int): maximum year of focus for graduation rate analysis
        subgroups (list<string>): demographic subgroups of focus for analysis

    Returns:
        string: percentage of school districts improving disparities,
            formatted for visualization
    """
    # Query database for percent districts improving disparity
    pct_improving = queries.get_pct_districts_improving_disparity(
        metric, start_year, stop_year, subgroups
    )

    # Format for visualization
    pct_improving_kpi_string = f'{pct_improving:.1f}%'

    return pct_improving_kpi_string


def get_statewide_grad_rate_kpi_title(year):
    """Format a text title for the KPI statewide graduation rate.

    Args:
        year (int): year of focus for analysis

    Returns:
        string: formatted title
    """
    return f'Overall Statewide Graduation Rate ({year})'


def get_median_grad_rate_disparity_kpi_title(year):
    """Format a text title for the KPI median graduation rate disparity.

    Args:
        year (int): year of focus for analysis

    Returns:
        string: formatted title
    """
    return f'Median Graduation Rate Disparity ({year})'


def get_pct_improving_kpi_title(start_year, stop_year):
    """Format a text title for the KPI percent districts improving disparity.

    Args:
        start_year (int): beginning of year range for analysis
        stop_year (int): end of year range for analysis

    Returns:
        string: formatted title
    """
    return f'Districts which are Reducing Disparity \
        ({start_year} - {stop_year})'
