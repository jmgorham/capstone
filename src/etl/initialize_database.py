"""Complete ETL pipelines to initialize a database.

This module contains the top-level function execute_pipeline() which
initializes all database tables, extracts all required data from several
sources, transforms data including creating intermediate data files as needed,
and loads all relevant data into the target database.

To initialize the database, run the following in the terminal:
    python src\etl\initialize_database.py

The database only needs to be initialized once. After the database has been
initialized, the application can access the data needed for execution.
"""


import os
import time

import psycopg
from dotenv import load_dotenv
from extract import (
    extract_access_table,
    extract_from_csv,
    extract_single_access_table
)
from load import batch_load_dataframe, load_as_intermediate_csv
from psycopg import sql
from transform import (
    transform_district_characteristics_data,
    transform_district_data,
    transform_enrollment_data,
    transform_expenditures_data,
    transform_grad_rate_data,
    transform_nrc_data,
    transform_staffing_data,
    transform_student_data,
)
from validate import (
    validate_district_characteristics_data,
    validate_district_data,
    validate_enrollment_data,
    validate_expenditures_data,
    validate_grad_rate_data,
    validate_nrc_data,
    validate_staffing_data,
    validate_student_data,
)

# Constants for connecting to database tables
DATABASE_NAME = 'educational_equity'
GRAD_RATES_TABLE_NAME = 'graduation_rates'
DISTRICTS_TABLE_NAME = 'districts'

# Constants for intermediate data files
DISTRICT_ID_INTERMEDIATE_FILE_NAME = \
    r'data\intermediate_files\district_ids.csv'
NRC_INTERMEDIATE_FILE_NAME = r'data\intermediate_files\nrc_groupings.csv'
ENROLLMENT_INTERMEDIATE_FILE_NAME = r'data\intermediate_files\enrollment.csv'
STUDENT_LUNCH_INTERMEDIATE_FILE_NAME = \
    r'data\intermediate_files\students_lunch.csv'
EXPENDITURES_INTERMEDIATE_FILE_NAME = \
    r'data\intermediate_files\expenditures.csv'
STAFFING_INTERMEDIATE_FILE_NAME = r'data\intermediate_files\staffing.csv'


def execute_pipeline():
    """Execute the complete ETL pipleine.

    This function creates database tablues for graduation rates data and
    school districts data. It then executes ETL pipelines for both graduation
    rates data and school districts data.
    """
    # Print ETL information
    print('Executing ETL pipeline')
    print()

    # Time execution of full pipeline
    start_time = time.perf_counter()

    # Get database credentials from environment variables
    load_dotenv()

    # Save database credentials as local variables
    db_host = os.getenv('DB_HOST')
    db_port = os.getenv('DB_PORT')
    db_user = os.getenv('DB_USER')
    db_password = os.getenv('DB_PASSWORD')

    # Format info for connecting to database
    conn_info = f"dbname={DATABASE_NAME} user={db_user} password={db_password}"
    f" host={db_host} port={db_port}"

    # Connect to database
    print('Connecting to database...')
    with psycopg.connect(conn_info) as conn:

        # Create all tables
        create_graduation_rates_table(conn)
        create_school_districts_table(conn)

        # ETL for graduation rate data
        execute_pipeline_graduation_rates_data(conn)

        # ETL for school district data
        execute_pipeline_school_districts_data(conn)

    # Calculate elapsed time
    end_time = time.perf_counter()
    elapsed_time = end_time - start_time
    time_formatted = time.strftime('%H:%M:%S', time.gmtime(elapsed_time))

    # Print ETL information
    print('ETL pipeline complete')
    print(f'Total exuction time: {time_formatted}')


def create_graduation_rates_table(conn):
    """Create a database table for graduation rates data.

    Args:
        conn (Conn): database connection using psycopg
    """
    # Define schema
    schema = {
        'graduation_year': 'INTEGER NOT NULL',
        'aggregation_code': 'VARCHAR(50) NOT NULL',
        'membership_desc': 'VARCHAR(255) NOT NULL',
        'subgroup_name': 'VARCHAR(255) NOT NULL',
        'report_school_year': 'VARCHAR(50) NOT NULL',
        'aggregation_type': 'VARCHAR(50) NOT NULL',
        'nrc_code': 'VARCHAR(50)',
        'nrc_desc': 'VARCHAR(255)',
        'enroll_cnt': 'INTEGER',
        'grad_cnt': 'INTEGER',
        'grad_pct_text': 'VARCHAR(50)',
        'grad_pct_numeric': 'NUMERIC(10, 4)',
        'suppression_flag': 'SMALLINT'
    }

    # Format query to create table
    query = sql.SQL("""
        CREATE TABLE IF NOT EXISTS {} ({},
        PRIMARY KEY (graduation_year, aggregation_code, 
        membership_desc, subgroup_name))
    """).format(
        sql.Identifier(GRAD_RATES_TABLE_NAME),
        sql.SQL(', ').join(
            sql.SQL("{} {}").format(
                sql.Identifier(column), sql.SQL(data_type))
            for column, data_type in schema.items())
    )

    # Execute query against database connection
    with conn.cursor() as cur:
        cur.execute(query)


def create_school_districts_table(conn):
    """Create a database table for school districts data.

    Args:
        conn (Conn): database connection using psycopg
    """
    # Define schema
    schema = {
        'district_id': 'VARCHAR(50) NOT NULL',
        'year': 'INTEGER NOT NULL',
        'name_short': 'VARCHAR(255)',
        'name_full': 'VARCHAR(255)',
        'nrc_code': 'VARCHAR(1)',
        'nrc_desc': 'VARCHAR(255)',
        'tot_enrollment': 'INTEGER',
        'pct_poc': 'NUMERIC(10, 4)',
        'num_free_lunch': 'INTEGER',
        'pct_free_lunch': 'INTEGER',
        'num_reduced_lunch': 'INTEGER',
        'pct_reduced_lunch': 'INTEGER',
        'federal_per_pupil_exp': 'NUMERIC(10, 4)',
        'state_local_per_pupil_exp': 'NUMERIC(10, 4)',
        'tot_per_pupil_exp': 'NUMERIC(10, 4)',
        'num_teach': 'INTEGER'
    }

    # Format query to create table
    query = sql.SQL("""
        CREATE TABLE IF NOT EXISTS {} ({},
        PRIMARY KEY (district_id, year))
    """).format(
        sql.Identifier(DISTRICTS_TABLE_NAME),
        sql.SQL(', ').join(
            sql.SQL("{} {}").format(
                sql.Identifier(column), sql.SQL(data_type))
            for column, data_type in schema.items())
    )

    # Execute query against database connection
    with conn.cursor() as cur:
        cur.execute(query)


def execute_pipeline_graduation_rates_data(conn):
    """Execute the ETL pipeline for graduation rates data.

    Args:
        conn (Conn): database connection using psycopg
    """
    # Print ETL intialization info
    print('Initializing ETL pipeline for graduation rate data...')
    print()

    # Paths to files to read grad rate data from
    raw_data_files = [
        r'data\grad_rates\2025 High School Graduation Rate Researcher File.mdb',
        r'data\grad_rates\2024_GRADUATION_RATE.mdb',
        r'data\grad_rates\GRAD_RATE_AND_OUTCOMES_2023.mdb',
        r'data\grad_rates\GRAD_RATE_AND_OUTCOMES_2022.mdb',
        r'data\grad_rates\GRAD_RATE_AND_OUTCOMES_2021.mdb',
        r'data\grad_rates\GRAD_RATE_AND_OUTCOMES_2020.mdb',
        r'data\grad_rates\GRAD_RATE_AND_OUTCOMES_2019.mdb'
    ]

    # Perform ETL on each raw data file
    for raw_data_file in raw_data_files:

        # Extract
        print(f'Extracting data from file: {raw_data_file}')
        grad_rate_df_raw, extract_success = \
            extract_single_access_table(raw_data_file)
        print(f'Extraction successful: {str(extract_success).upper()}')

        # Transform
        print('Tranforming data...')
        grad_rate_df_transformed = \
            transform_grad_rate_data(grad_rate_df_raw)
        rows, cols = grad_rate_df_transformed.shape
        print(f'Returned {rows} rows, {cols} cols')

        # Validate
        validation_results, validation_success = \
            validate_grad_rate_data(grad_rate_df_transformed)
        print('Data validation checks passed: '
              f'{str(validation_success).upper()}')
        if not validation_success:
            for test, result in validation_results.items():
                if not result:
                    print(f'VALIDATION CHECK FAILED: {test}')

        # Load
        print('Loading data into database...')
        batch_load_dataframe(
            conn, grad_rate_df_transformed, GRAD_RATES_TABLE_NAME
        )
        print('SUCCESS')

        print()

    # Print ETL conclusion data
    print('ETL pipeline for graduation rate data complete')
    print()


def execute_pipeline_school_districts_data(conn):
    """Execute the complete ETL pipeline for school district data.

    This function executes several sub-pipelines which load transformed data
    to intermediate files. This complete pieline loads the data from the
    intermediate files, transforms it into a single school district dataset,
    and loads it to the database.

    Args:
        conn (Conn): database connection using psycopg
    """
    # Print ETL initialization info
    print('Initializing ETL pipeline for school districts '
          'characteristcs data...')
    print()

    # Perform intermediate ETL steps with source data
    execute_pipeline_district_id_data(conn)
    execute_pipeline_enrollment_data(conn)
    execute_pipeline_student_lunch_data(conn)
    execute_pipeline_expenditures_data(conn)
    execute_pipeline_staffing_data(conn)
    execute_pipeline_nrc_data(conn)

    # Extract data from all intermediate data files as sources

    # District ID data
    print(f'Extracting data from file: {DISTRICT_ID_INTERMEDIATE_FILE_NAME}')
    district_id_df = extract_from_csv(DISTRICT_ID_INTERMEDIATE_FILE_NAME)
    print(f'Extraction successful: {str(True).upper()}')
    print()

    # NRC data
    print(f'Extracting data from file: {NRC_INTERMEDIATE_FILE_NAME}')
    nrc_df = extract_from_csv(NRC_INTERMEDIATE_FILE_NAME)
    print(f'Extraction successful: {str(True).upper()}')
    print()

    # Enrollment data
    print(f'Extracting data from file: {ENROLLMENT_INTERMEDIATE_FILE_NAME}')
    enrollment_df = extract_from_csv(ENROLLMENT_INTERMEDIATE_FILE_NAME)
    print(f'Extraction successful: {str(True).upper()}')
    print()

    # Student lunch data
    print(f'Extracting data from file: {STUDENT_LUNCH_INTERMEDIATE_FILE_NAME}')
    student_lunch_df = extract_from_csv(STUDENT_LUNCH_INTERMEDIATE_FILE_NAME)
    print(f'Extraction successful: {str(True).upper()}')
    print()

    # Expenditures data
    print(f'Extracting data from file: {EXPENDITURES_INTERMEDIATE_FILE_NAME}')
    expenditures_df = extract_from_csv(EXPENDITURES_INTERMEDIATE_FILE_NAME)
    print(f'Extraction successful: {str(True).upper()}')
    print()

    # Staffing data
    print(f'Extracting data from file: {STAFFING_INTERMEDIATE_FILE_NAME}')
    staffing_df = extract_from_csv(STAFFING_INTERMEDIATE_FILE_NAME)
    print(f'Extraction successful: {str(True).upper()}')
    print()

    # Transform
    print('Tranforming data...')
    districts_df_transformed = transform_district_characteristics_data(
        district_id_df, nrc_df, enrollment_df, student_lunch_df,
        expenditures_df, staffing_df
    )
    rows, cols = districts_df_transformed.shape
    print(f'Returned {rows} rows, {cols} cols')

    # Validate
    validation_results, validation_success = \
        validate_district_characteristics_data(districts_df_transformed)
    print('Data validation checks passed: '
          f'{str(validation_success).upper()}')
    if not validation_success:
        for test, result in validation_results.items():
            if not result:
                print(f'VALIDATION CHECK FAILED: {test}')

    # Load
    print('Loading data into database...')
    batch_load_dataframe(
        conn, districts_df_transformed, DISTRICTS_TABLE_NAME
    )
    print('SUCCESS')
    print()

    # Print ETL conclusion info
    print('ETL pipeline for school district characteristics data complete')
    print()


def execute_pipeline_nrc_data(conn):
    """Execute the ETL pipeline for NRC (needs-resources categories) data.

    Instead of loading data directly to the database, transformed data is
    saved to an intermediate data file as a CSV.

    Args:
        conn (Conn): database connection using psycopg
    """
    # Print ETL initialization data
    print('Initializing ETL pipeline for NRC (needs/resources) data...')
    print()

    # Raw data files to extract source data from
    raw_data_files = [
        r'data\grad_rates\2025 High School Graduation ' +
        'Rate Researcher File.mdb',
        r'data\grad_rates\2024_GRADUATION_RATE.mdb',
        r'data\grad_rates\GRAD_RATE_AND_OUTCOMES_2023.mdb',
        r'data\grad_rates\GRAD_RATE_AND_OUTCOMES_2022.mdb',
        r'data\grad_rates\GRAD_RATE_AND_OUTCOMES_2021.mdb',
        r'data\grad_rates\GRAD_RATE_AND_OUTCOMES_2020.mdb',
        r'data\grad_rates\GRAD_RATE_AND_OUTCOMES_2019.mdb'
    ]

    # Perform ETL on each source data file
    for raw_data_file in raw_data_files:

        # Extract
        print(f'Extracting data from file: {raw_data_file}')
        nrc_df_raw, extract_success = \
            extract_single_access_table(raw_data_file)
        print(f'Extraction successful: {str(extract_success).upper()}')

        # Transform
        print('Tranforming data...')
        nrc_df_transformed = transform_nrc_data(nrc_df_raw)
        rows, cols = nrc_df_transformed.shape
        print(f'Returned {rows} rows, {cols} cols')

        # Validate
        validation_results, validation_success = \
            validate_nrc_data(nrc_df_transformed)
        print('Data validation checks passed: '
              f'{str(validation_success).upper()}')
        if not validation_success:
            for test, result in validation_results.items():
                if not result:
                    print(f'VALIDATION CHECK FAILED: {test}')

        # Load
        print('Loading data into intermediate file...')
        load_as_intermediate_csv(nrc_df_transformed,
                                 NRC_INTERMEDIATE_FILE_NAME)
        print('SUCCESS')
        print()

    # Print ETL conclusion data
    print('ETL pipeline for NRC (needs/resources) data complete')
    print()


def execute_pipeline_district_id_data(conn):
    """Execute the ETL pipeline for district identification data.

    Instead of loading data directly to the database, transformed data is
    saved to an intermediate data file as a CSV.

    Args:
        conn (Conn): database connection using psycopg
    """
    # Print ETL initialization info
    print('Initializing ETL pipeline for district identification data...')
    print()

    # Paths to raw data files for source data to extract
    raw_data_files = [
        r'data\enrollment\ENROLL2025_20251217.mdb',
        r'data\enrollment\ENROLL2024_20241105..mdb',
        r'data\enrollment\ENROLL2023_20231207.mdb',
        r'data\enrollment\ENROLL2022_20221114.mdb',
        r'data\enrollment\ENROLL2021_20211115.mdb',
        r'data\enrollment\ENROLL2020.mdb',
        r'data\enrollment\ENROLL2019_20200228.mdb'
    ]

    # Perform one ETL process on all raw data files, processing all exports
    # into a single data table

    # Extract
    district_tables_raw = []
    for raw_data_file in raw_data_files:
        print(f'Extracting data from file: {raw_data_file}')
        districts_df_raw, extract_success = \
            extract_access_table(raw_data_file, 'Institution Grouping')
        district_tables_raw.append(districts_df_raw)
        print(f'Extraction successful: {str(extract_success).upper()}')
        print()

    # Transform
    print('Tranforming data...')
    districts_df_transformed = transform_district_data(district_tables_raw)
    rows, cols = districts_df_transformed.shape
    print(f'Returned {rows} rows, {cols} cols')

    # Validate
    validation_results, validation_success = \
        validate_district_data(districts_df_transformed)
    print('Data validation checks passed: '
          f'{str(validation_success).upper()}')
    if not validation_success:
        for test, result in validation_results.items():
            if not result:
                print(f'VALIDATION CHECK FAILED: {test}')

    # Load
    print('Loading data into intermediate file...')
    load_as_intermediate_csv(districts_df_transformed,
                             DISTRICT_ID_INTERMEDIATE_FILE_NAME)
    print('SUCCESS')
    print()

    # Print ETL conclusion info
    print('ETL pipeline for district identification data complete')
    print()


def execute_pipeline_enrollment_data(conn):
    """Execute the ETL pipeline for enrollment and demographics data.

    Instead of loading data directly to the database, transformed data is
    saved to an intermediate data file as a CSV.

    Args:
        conn (Conn): database connection using psycopg
    """
    # Print ETL initialization info
    print('Initializing ETL pipeline for enrollment data...')
    print()

    # Paths to raw data files used as sources to extract data from
    raw_data_files = [
        r'data\enrollment\ENROLL2025_20251217.mdb',
        r'data\enrollment\ENROLL2024_20241105..mdb',
        r'data\enrollment\ENROLL2023_20231207.mdb',
        r'data\enrollment\ENROLL2022_20221114.mdb',
        r'data\enrollment\ENROLL2021_20211115.mdb',
        r'data\enrollment\ENROLL2020.mdb',
        r'data\enrollment\ENROLL2019_20200228.mdb'
    ]

    # Perform ETL on each source data file
    for raw_data_file in raw_data_files:

        # Extract
        print(f'Extracting data from file: {raw_data_file}')
        enrollment_df_raw, extract_success_1 = \
            extract_access_table(raw_data_file, 'BEDS Day Enrollment')
        demographics_df_raw, extract_success_2 = \
            extract_access_table(raw_data_file, 'Demographic Factors')
        extract_success = extract_success_1 and extract_success_2
        print(f'Extraction successful: {str(extract_success).upper()}')

        # Transform
        print('Tranforming data...')
        enrollment_df_transformed = \
            transform_enrollment_data(enrollment_df_raw, demographics_df_raw)
        rows, cols = enrollment_df_transformed.shape
        print(f'Returned {rows} rows, {cols} cols')

        # Validate
        validation_results, validation_success = \
            validate_enrollment_data(enrollment_df_transformed)
        print('Data validation checks passed: '
              f'{str(validation_success).upper()}')
        if not validation_success:
            for test, result in validation_results.items():
                if not result:
                    print(f'VALIDATION CHECK FAILED: {test}')

        # Load
        print('Loading data into intermediate file...')
        load_as_intermediate_csv(enrollment_df_transformed,
                                 ENROLLMENT_INTERMEDIATE_FILE_NAME)
        print('SUCCESS')

        print()

    # Print ETL conclusion info
    print('ETL pipeline for enrollment data complete')
    print()


def execute_pipeline_student_lunch_data(conn):
    """Execute the ETL pipeline for student free/reduced lunches data.

    Instead of loading data directly to the database, transformed data is
    saved to an intermediate data file as a CSV.

    Args:
        conn (Conn): database connection using psycopg
    """
    # Print ETL initialization data
    print('Initializing ETL pipeline for student data...')
    print()

    # Paths to raw data files to use as sources to extract data from
    raw_data_files = [
        r'data\students_educators\STUDED_2025_20260429.mdb',
        r'data\students_educators\STUDED_2024.mdb',
        r'data\students_educators\STUDED_2023.mdb',
        r'data\students_educators\STUDED2021-2022_20230824.mdb',
        r'data\students_educators\STUDED2020-2021_20220830.mdb',
        r'data\students_educators\STUDED2019-2020.mdb',
        r'data\students_educators\STUDED2019.mdb'
    ]

    # Perform ETL for each raw data source
    for raw_data_file in raw_data_files:

        # Extract
        print(f'Extracting data from file: {raw_data_file}')
        students_df_raw, extract_success = \
            extract_access_table(raw_data_file, 'Free Reduced Price Lunch')
        print(f'Extraction successful: {str(extract_success).upper()}')

        # Transform
        print('Tranforming data...')
        students_df_transformed = \
            transform_student_data(students_df_raw)
        rows, cols = students_df_transformed.shape
        print(f'Returned {rows} rows, {cols} cols')

        # Validate
        validation_results, validation_success = \
            validate_student_data(students_df_transformed)
        print('Data validation checks passed: '
              f'{str(validation_success).upper()}')
        if not validation_success:
            for test, result in validation_results.items():
                if not result:
                    print(f'VALIDATION CHECK FAILED: {test}')

        # Load
        print('Loading data into intermediate file...')
        load_as_intermediate_csv(students_df_transformed,
                                 STUDENT_LUNCH_INTERMEDIATE_FILE_NAME)
        print('SUCCESS')

        print()

    # Print ETL conclusion info
    print('ETL pipeline for student data complete')
    print()


def execute_pipeline_expenditures_data(conn):
    """Execute the ETL pipeline for district funding expenditures data.

    Instead of loading data directly to the database, transformed data is
    saved to an intermediate data file as a CSV.

    Args:
        conn (Conn): database connection using psycopg
    """
    # Print ETL initialization data
    print('Initializing ETL pipeline for expenditures data...')
    print()

    # Paths to raw data files to use as sources and extract data from
    raw_data_files = [
        r'data\report_card\SRC2025_Group4.mdb',
        r'data\report_card\SRC2024_Group5.mdb',
        r'data\report_card\SRC2023_Group5.mdb',
        r'data\report_card\SRC2022_GroupIV.mdb',
        r'data\report_card\SRC2021_Group II.mdb',
        r'data\report_card\SRC2020_Post-GroupIII.mdb',
        r'data\report_card\SRC2019_Post-GroupIV.mdb'
    ]

    # Perform ETL for each data source
    for raw_data_file in raw_data_files:

        # Extract
        print(f'Extracting data from file: {raw_data_file}')
        expenditures_df_raw, extract_success = \
            extract_access_table(raw_data_file, 'Expenditures per Pupil')
        print(f'Extraction successful: {str(extract_success).upper()}')

        # Transform
        print('Tranforming data...')
        expenditures_df_transformed = \
            transform_expenditures_data(expenditures_df_raw)
        rows, cols = expenditures_df_transformed.shape
        print(f'Returned {rows} rows, {cols} cols')

        # Validate
        validation_results, validation_success = \
            validate_expenditures_data(expenditures_df_transformed)
        print('Data validation checks passed: '
              f'{str(validation_success).upper()}')
        if not validation_success:
            for test, result in validation_results.items():
                if not result:
                    print(f'VALIDATION CHECK FAILED: {test}')

        # Load
        print('Loading data into intermediate file...')
        load_as_intermediate_csv(expenditures_df_transformed,
                                 EXPENDITURES_INTERMEDIATE_FILE_NAME)
        print('SUCCESS')
        print()

    # Print ETL conclusion info
    print('ETL pipeline for expenditures data complete')
    print()


def execute_pipeline_staffing_data(conn):
    """Execute the ETL pipeline for school and district staffing data.

    Instead of loading data directly to the database, transformed data is
    saved to an intermediate data file as a CSV.

    Args:
        conn (Conn): database connection using psycopg
    """
    # Print ETL initialization info
    print('Initializing ETL pipeline for staffing data...')
    print()

    # Paths to files used as sources to extract data from
    raw_data_files = [
        r'data\students_educators\STUDED_2025_20260429.mdb',
        r'data\students_educators\STUDED_2024.mdb',
        r'data\students_educators\STUDED_2023.mdb',
        r'data\students_educators\STUDED2021-2022_20230824.mdb',
        r'data\students_educators\STUDED2020-2021_20220830.mdb',
        r'data\students_educators\STUDED2019-2020.mdb',
        r'data\students_educators\STUDED2019.mdb'
    ]

    # Perform ETL on each raw data source
    for raw_data_file in raw_data_files:

        # Extract
        print(f'Extracting data from file: {raw_data_file}')
        staffing_df_raw, extract_success = \
            extract_access_table(raw_data_file, 'Staff')
        print(f'Extraction successful: {str(extract_success).upper()}')

        # Transform
        print('Tranforming data...')
        staffing_df_transformed = \
            transform_staffing_data(staffing_df_raw)
        rows, cols = staffing_df_transformed.shape
        print(f'Returned {rows} rows, {cols} cols')

        # Validate
        validation_results, validation_success = \
            validate_staffing_data(staffing_df_transformed)
        print('Data validation checks passed: '
              f'{str(validation_success).upper()}')
        if not validation_success:
            for test, result in validation_results.items():
                if not result:
                    print(f'VALIDATION CHECK FAILED: {test}')

        # Load
        print('Loading data into intermediate file...')
        load_as_intermediate_csv(staffing_df_transformed,
                                 STAFFING_INTERMEDIATE_FILE_NAME)
        print('SUCCESS')
        print()

    # Print ETL conclusion info
    print('ETL pipeline for staffing data complete')
    print()


if __name__ == "__main__":
    # Execute full pipeline when script is called through the command line
    execute_pipeline()
