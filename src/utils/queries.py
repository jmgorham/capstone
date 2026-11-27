"""Query data from the database."""


from src.utils.database_utils import get_db_connection


def get_districts_list():
    query = """
    SELECT DISTINCT d.name_full
    FROM graduation_rates g
    INNER JOIN districts d
    ON g.aggregation_code = d.district_id
    WHERE g.aggregation_type = 'District'
    ORDER BY d.name_full;
    """

    with get_db_connection() as conn:
        rows = conn.execute(query).fetchall()
        districts = [row[0] for row in rows]

    return districts


def get_metrics_list():
    query = """
    SELECT DISTINCT membership_desc
    FROM graduation_rates
    WHERE membership_desc IS NOT NULL
    ORDER BY membership_desc;
    """

    with get_db_connection() as conn:
        rows = conn.execute(query).fetchall()
        metrics = [row[0] for row in rows]

    return metrics


def get_years_list():
    query = """
    SELECT DISTINCT graduation_year
    FROM graduation_rates
    ORDER BY graduation_year;
    """

    with get_db_connection() as conn:
        rows = conn.execute(query).fetchall()
        years = [row[0] for row in rows]

    return years


def get_subgroups_list():
    query = """
    SELECT DISTINCT subgroup_name
    FROM graduation_rates
    WHERE subgroup_name <> 'All Students'
    ORDER BY subgroup_name;
    """

    with get_db_connection() as conn:
        rows = conn.execute(query).fetchall()
        subgroups = [row[0] for row in rows]

    return subgroups


def get_statewide_grad_rate(metric, year):
    query = """
    SELECT grad_pct_numeric
    FROM graduation_rates
    WHERE subgroup_name = 'All Students'
    AND aggregation_type = 'Statewide'
    AND membership_desc = %s
    AND graduation_year = %s
    """

    with get_db_connection() as conn:
        rows = conn.execute(query, (metric, year)).fetchall()
        kpi_val = rows[0][0]

    return kpi_val
