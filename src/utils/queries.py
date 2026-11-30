"""Query data from the database."""


from src.utils.database_utils import get_db_connection
import pandas as pd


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
    AND graduation_year = %s;
    """

    with get_db_connection() as conn:
        rows = conn.execute(query, (metric, year)).fetchall()
        kpi_val = rows[0][0] * 100  # note: the database formats grad rates
        # as decimals; we must multiply by 100 for visualization formatting

    return kpi_val


def get_median_grad_rate_disparity(metric, year, subgroups):
    query = """
    WITH overall_grad_rates AS (
        SELECT
            gr.aggregation_code,
            gr.grad_pct_numeric AS overall_grad_rate
        FROM graduation_rates gr
        WHERE gr.aggregation_type = 'District'
            AND gr.subgroup_name = 'All Students'
            AND gr.membership_desc = %(metric)s
            AND gr.graduation_year = %(year)s
    ),
    lowest_grad_rates AS (
        SELECT
            gr.aggregation_code,
            MIN(gr.grad_pct_numeric) AS lowest_grad_rate
        FROM graduation_rates gr
        WHERE gr.aggregation_type = 'District'
            AND gr.subgroup_name = ANY(%(subgroups)s)
            AND gr.membership_desc = %(metric)s
            AND gr.graduation_year = %(year)s
        GROUP BY gr.aggregation_code
    ),
    disparity AS (
        SELECT
            o.aggregation_code,
            o.overall_grad_rate - l.lowest_grad_rate AS grad_rate_disparity
        FROM overall_grad_rates o
        INNER JOIN lowest_grad_rates l
        ON o.aggregation_code = l.aggregation_code
    )
    SELECT
        PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY grad_rate_disparity)
        AS median_disparity
    FROM disparity;
    """

    with get_db_connection() as conn:
        rows = conn.execute(
            query,
            {'metric': metric, 'year': year, 'subgroups': subgroups}
        ).fetchall()
        kpi_val = rows[0][0] * 100  # query returns exactly 1 value, which we
        # extract; multiply by 100 for formating percentages (and percentage
        # points)

    return kpi_val


def get_pct_districts_improving_disparity(metric, start_year, stop_year,
                                          subgroups):
    query = """
    WITH overall_grad_rates AS (
        SELECT
            gr.aggregation_code,
            gr.graduation_year,
            gr.grad_pct_numeric AS overall_grad_rate
        FROM graduation_rates gr
        WHERE gr.aggregation_type = 'District'
            AND gr.subgroup_name = 'All Students'
            AND gr.membership_desc = %(metric)s
            AND gr.graduation_year IN (%(start)s, %(stop)s)
    ),
    lowest_grad_rates AS (
        SELECT
            gr.aggregation_code,
            gr.graduation_year,
            MIN(gr.grad_pct_numeric) AS lowest_grad_rate
        FROM graduation_rates gr
        WHERE gr.aggregation_type = 'District'
            AND gr.subgroup_name = ANY(%(subgroups)s)
            AND gr.membership_desc = %(metric)s
            AND gr.graduation_year IN (%(start)s, %(stop)s)
        GROUP BY gr.aggregation_code, gr.graduation_year
    ),
    disparity AS (
        SELECT
            o.aggregation_code,
            o.graduation_year,
            o.overall_grad_rate - l.lowest_grad_rate AS disparity
        FROM overall_grad_rates o
        INNER JOIN lowest_grad_rates l
        ON o.aggregation_code = l.aggregation_code
        AND o.graduation_year = l.graduation_year
    ),
    disparity_over_time AS (
        SELECT
            d.aggregation_code,
            SUM(CASE WHEN d.graduation_year = %(start)s 
            THEN disparity ELSE 0 END) AS start_disparity,
            SUM(CASE WHEN d.graduation_year = %(stop)s 
            THEN disparity ELSE 0 END) AS end_disparity
        FROM disparity d
        GROUP BY d.aggregation_code
    )
    SELECT
        AVG(CASE WHEN dt.end_disparity < dt.start_disparity 
        THEN 1 END) / COUNT(*) AS pct_improving_disparity
    FROM disparity_over_time dt;
    """

    with get_db_connection() as conn:
        rows = conn.execute(
            query,
            {'metric': metric, 'start': start_year,
             'stop': stop_year, 'subgroups': subgroups}
        ).fetchall()
        kpi_val = rows[0][0] * 100  # query returns exactly 1 value, which we
        # extract; multiply by 100 for formating percentages

    return kpi_val


def get_data_for_chart_grad_rate_over_time(district, metric, start_year,
                                           stop_year, subgroups):
    query = """
    SELECT
        gr.graduation_year,
        gr.subgroup_name,
        gr.grad_pct_numeric * 100 AS grad_pct_numeric
    FROM graduation_rates gr
    INNER JOIN districts d
        ON gr.aggregation_code = d.district_id
        AND gr.graduation_year = d.year
    WHERE d.name_full = %(district)s
        AND gr.membership_desc = %(metric)s
        AND gr.graduation_year >= %(start)s
        AND gr.graduation_year <= %(stop)s
        AND gr.subgroup_name = ANY(%(subgroups)s);
    """

    with get_db_connection() as conn:
        results = conn.execute(
            query,
            {'district': district, 'metric': metric, 'start': start_year,
             'stop': stop_year, 'subgroups': subgroups}
        )

        # Convert results to pandas DataFrame
        rows = results.fetchall()
        cols = [desc[0] for desc in results.description]
        results_df = pd.DataFrame(rows, columns=cols)

    return results_df


def get_data_for_chart_gaps_over_time(district, metric, start_year,
                                      stop_year, subgroups):
    query = """
    WITH overall_grad_rates AS (
        SELECT
            gr.graduation_year,
            gr.grad_pct_numeric * 100 AS overall_grad_rate
        FROM graduation_rates gr
        INNER JOIN districts d
            ON gr.aggregation_code = d.district_id
            AND gr.graduation_year = d.year
        WHERE d.name_full = %(district)s
            AND gr.membership_desc =  %(metric)s
            AND gr.graduation_year IN (%(start)s, %(stop)s)
            AND gr.subgroup_name = 'All Students'
    ), subgroup_grad_rates AS (
        SELECT
            gr.graduation_year,
            gr.subgroup_name,
            gr.grad_pct_numeric * 100 AS subgroup_grad_rate
        FROM graduation_rates gr
        INNER JOIN districts d
            ON gr.aggregation_code = d.district_id
            AND gr.graduation_year = d.year
        WHERE d.name_full = %(district)s
            AND gr.membership_desc = %(metric)s
            AND gr.graduation_year IN (%(start)s, %(stop)s)
            AND gr.subgroup_name = ANY(%(subgroups)s)
    )
    SELECT
        sgr.subgroup_name,
        SUM(CASE WHEN sgr.graduation_year = %(start)s
        THEN (sgr.subgroup_grad_rate - ogr.overall_grad_rate) ELSE 0 END)
        AS grad_rate_gap_start,
        SUM(CASE WHEN sgr.graduation_year = %(stop)s
        THEN (sgr.subgroup_grad_rate - ogr.overall_grad_rate) ELSE 0 END)
        AS grad_rate_gap_stop
    FROM subgroup_grad_rates sgr
    INNER JOIN overall_grad_rates ogr
    ON sgr.graduation_year = ogr.graduation_year
    GROUP BY sgr.subgroup_name;
    """

    with get_db_connection() as conn:
        results = conn.execute(
            query,
            {'district': district, 'metric': metric, 'start': start_year,
             'stop': stop_year, 'subgroups': subgroups}
        )

        # Convert results to pandas DataFrame
        rows = results.fetchall()
        cols = [desc[0] for desc in results.description]
        results_df = pd.DataFrame(rows, columns=cols)

    return results_df


def get_district_characteristics_data(year):
    query = """
    SELECT
        d.district_id,
        d.name_full,
        d.nrc_code,
        CASE
            WHEN d.nrc_code = '1' THEN 'High Needs - New York City Districts'
            WHEN d.nrc_code = '2' THEN 'High Needs - Large City Districts'
            WHEN d.nrc_code = '3' THEN 'High Needs - Urban-Suburban Districts'
            WHEN d.nrc_code = '4' THEN 'High Needs - Rural Districts'
            WHEN d.nrc_code = '5' THEN 'Average Needs'
            WHEN d.nrc_code = '6' THEN 'Low Needs'
            ELSE 'Unknown'
        END AS nrc_category,
        d.tot_enrollment,
        d.pct_poc,
        d.pct_free_lunch,
        d.tot_per_pupil_exp,
        d.tot_enrollment / d.num_teach AS student_teacher_ratio
    FROM districts d
    WHERE EXISTS (
        SELECT 1
        FROM graduation_rates gr
        WHERE gr.aggregation_code = d.district_id
        AND gr.aggregation_type = 'District'
    )
    AND d.year = %(year)s;
    """

    with get_db_connection() as conn:
        results = conn.execute(
            query,
            {'year': year}
        )

        # Convert results to pandas DataFrame
        rows = results.fetchall()
        cols = [desc[0] for desc in results.description]
        results_df = pd.DataFrame(rows, columns=cols)

    return results_df


def get_disparity_data_for_network_chart(metric, start_year, stop_year,
                                         subgroups):
    query = """
    WITH overall_grad_rates AS (
        SELECT
            gr.aggregation_code,
            gr.graduation_year,
            gr.grad_pct_numeric AS overall_grad_rate
        FROM graduation_rates gr
        WHERE gr.aggregation_type = 'District'
            AND gr.subgroup_name = 'All Students'
            AND gr.membership_desc = %(metric)s
            AND gr.graduation_year IN (%(start)s, %(stop)s)
    ),
    lowest_grad_rates AS (
        SELECT
            gr.aggregation_code,
            gr.graduation_year,
            MIN(gr.grad_pct_numeric) AS lowest_grad_rate
        FROM graduation_rates gr
        WHERE gr.aggregation_type = 'District'
            AND gr.subgroup_name = ANY(%(subgroups)s)
            AND gr.membership_desc = %(metric)s
            AND gr.graduation_year IN (%(start)s, %(stop)s)
        GROUP BY gr.aggregation_code, gr.graduation_year
    ),
    disparity AS (
        SELECT
            o.aggregation_code,
            o.graduation_year,
            o.overall_grad_rate - l.lowest_grad_rate AS disparity
        FROM overall_grad_rates o
        INNER JOIN lowest_grad_rates l
        ON o.aggregation_code = l.aggregation_code
        AND o.graduation_year = l.graduation_year
    ),
    disparity_over_time AS (
        SELECT
            d.aggregation_code,
            SUM(CASE WHEN d.graduation_year = %(start)s
            THEN disparity ELSE 0 END) AS disparity_start,
            SUM(CASE WHEN d.graduation_year = %(stop)s
            THEN disparity ELSE 0 END) AS disparity_stop
        FROM disparity d
        GROUP BY d.aggregation_code
    )
    SELECT
        dt.aggregation_code,
        d.name_full,
        dt.disparity_start,
        dt.disparity_stop,
        dt.disparity_stop - dt.disparity_start AS disparity_change,
        CASE WHEN dt.disparity_stop < dt.disparity_start THEN 'TRUE'
        ELSE 'FALSE' END AS disparity_improving
    FROM disparity_over_time dt
    INNER JOIN (SELECT DISTINCT d.district_id, d.name_full FROM districts d) d
    ON dt.aggregation_code = d.district_id;
    """

    with get_db_connection() as conn:
        results = conn.execute(
            query,
            {'metric': metric, 'start': start_year,
             'stop': stop_year, 'subgroups': subgroups}
        )

        # Convert results to pandas DataFrame
        rows = results.fetchall()
        cols = [desc[0] for desc in results.description]
        results_df = pd.DataFrame(rows, columns=cols)

    return results_df


def get_disparity_data_for_no_subgroups(metric, stop_year):
    query = """
    SELECT
        gr.aggregation_code,
        d.name_full,
        NULL AS disparity_start,
        NULL AS disparity_stop,
        NULL AS disparity_change,
        'N/A<br>No Subgroups Selected' AS disparity_improving
    FROM graduation_rates gr
    INNER JOIN (SELECT DISTINCT d.district_id, d.name_full FROM districts d) d
    ON gr.aggregation_code = d.district_id
    WHERE gr.subgroup_name = 'All Students'
    AND gr.membership_desc = %(metric)s
    AND gr.graduation_year = %(year)s;
    """

    with get_db_connection() as conn:
        results = conn.execute(
            query,
            {'metric': metric, 'year': stop_year}
        )

        # Convert results to pandas DataFrame
        rows = results.fetchall()
        cols = [desc[0] for desc in results.description]
        results_df = pd.DataFrame(rows, columns=cols)

    return results_df


def get_data_for_network_chart(metric, start_year, stop_year, subgroups):
    query = """
    WITH overall_grad_rates AS (
        SELECT
            gr.aggregation_code,
            gr.graduation_year,
            gr.grad_pct_numeric AS overall_grad_rate
        FROM graduation_rates gr
        WHERE gr.aggregation_type = 'District'
            AND gr.subgroup_name = 'All Students'
            AND gr.membership_desc = %(metric)s
            AND gr.graduation_year IN (%(start)s, %(stop)s)
    ),
    lowest_grad_rates AS (
        SELECT
            gr.aggregation_code,
            gr.graduation_year,
            MIN(gr.grad_pct_numeric) AS lowest_grad_rate
        FROM graduation_rates gr
        WHERE gr.aggregation_type = 'District'
            AND gr.subgroup_name = ANY(%(subgroups)s)
            AND gr.membership_desc = %(metric)s
            AND gr.graduation_year IN (%(start)s, %(stop)s)
        GROUP BY gr.aggregation_code, gr.graduation_year
    ),
    disparity AS (
        SELECT
            o.aggregation_code,
            o.graduation_year,
            o.overall_grad_rate - l.lowest_grad_rate AS disparity
        FROM overall_grad_rates o
        INNER JOIN lowest_grad_rates l
        ON o.aggregation_code = l.aggregation_code
        AND o.graduation_year = l.graduation_year
    ),
    disparity_over_time AS (
        SELECT
            d.aggregation_code,
            SUM(CASE WHEN d.graduation_year = %(start)s
            THEN disparity ELSE 0 END) AS disparity_start,
            SUM(CASE WHEN d.graduation_year = %(stop)s
            THEN disparity ELSE 0 END) AS disparity_stop
        FROM disparity d
        GROUP BY d.aggregation_code
    )
    SELECT
        dt.aggregation_code AS district_id,
        d.name_full,
        dt.disparity_start,
        dt.disparity_stop,
        dt.disparity_stop - dt.disparity_start AS disparity_change,
        CASE WHEN dt.disparity_stop < dt.disparity_start THEN 'TRUE' ELSE 'FALSE' END AS disparity_improving,
        d.nrc_code,
        CASE
            WHEN d.nrc_code = '1' THEN 'High Needs - New York City Districts'
            WHEN d.nrc_code = '2' THEN 'High Needs - Large City Districts'
            WHEN d.nrc_code = '3' THEN 'High Needs - Urban-Suburban Districts'
            WHEN d.nrc_code = '4' THEN 'High Needs - Rural Districts'
            WHEN d.nrc_code = '5' THEN 'Average Needs'
            WHEN d.nrc_code = '6' THEN 'Low Needs'
            ELSE 'Unknown'
        END AS nrc_category,
        d.tot_enrollment,
        d.pct_poc,
        d.pct_free_lunch,
        d.tot_per_pupil_exp,
        d.tot_enrollment / d.num_teach AS student_teacher_ratio
    FROM disparity_over_time dt
    INNER JOIN districts d
    ON dt.aggregation_code = d.district_id
    WHERE d.YEAR = %(stop)s;
    """

    with get_db_connection() as conn:
        results = conn.execute(
            query,
            {'metric': metric, 'start': start_year,
             'stop': stop_year, 'subgroups': subgroups}
        )

        # Convert results to pandas DataFrame
        rows = results.fetchall()
        cols = [desc[0] for desc in results.description]
        results_df = pd.DataFrame(rows, columns=cols)

    return results_df
