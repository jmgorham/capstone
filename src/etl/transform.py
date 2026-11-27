"""Functions for the Transform portion of ETL pipelines."""


import numpy as np
import pandas as pd


def transform_district_characteristics_data(district_id_df, nrc_df,
                                            enrollment_df, student_lunch_df,
                                            expenditures_df, staffing_df):
    """Transform multiple tables into a single district characteristics table.

    This function joins, restructures, and cleans data from source DataFrames
    containing data on district IDs, NRCs, enrollment, student lunches,
    expenditures, and staffing for school districts. It returns a single
    district DataFrame containing relevant characteristics for school
    districts.

    Args:
        district_id_df (DataFrame): data identifying school districts
        nrc_df (DataFrame): data on needs-resources categories for districts
        enrollment_df (DataFrame): data on district enrollment and
            demographics
        student_lunch_df (DataFrame): data on student eligibility for free
            and reduced lunch in school districts
        expenditures_df (DataFrame): data on school district funding
        staffing_df (DataFrame): data on district staffing

    Returns:
        DataFrame: cleaned, joined, and transformed school district data
    """
    # Extract years included in analysis; add year column to district IDs
    years = nrc_df['year'].drop_duplicates()
    transformed_df = pd.merge(district_id_df, years, how='cross')

    # Join district IDs with NRC groupings
    # The district ID table contains only school districts; other tables may
    # contain other entities (e.g. schools) as well. Using left joins for all
    # merge operations ensures the final table also contains only districts
    transformed_df = pd.merge(
        transformed_df,
        nrc_df.rename(columns={'entity_cd': 'district_id'}),
        on=['district_id', 'year'],
        how='left'
    )

    # Join merged table with district enrollment data
    transformed_df = pd.merge(
        transformed_df,
        enrollment_df.rename(columns={'entity_cd': 'district_id'}),
        on=['district_id', 'year'],
        how='left'
    )

    # Join merged data with student lunch data
    transformed_df = pd.merge(
        transformed_df,
        student_lunch_df.rename(columns={'entity_cd': 'district_id'}),
        on=['district_id', 'year'],
        how='left'
    )

    # Join merged data with expenditures data
    transformed_df = pd.merge(
        transformed_df,
        expenditures_df.rename(columns={'entity_cd': 'district_id'}),
        on=['district_id', 'year'],
        how='left'
    )

    # Join merged table with staffing data
    transformed_df = pd.merge(
        transformed_df,
        staffing_df.rename(columns={'entity_cd': 'district_id'}),
        on=['district_id', 'year'],
        how='left'
    )

    # Select columns in desired order
    cols = [
        'district_id', 'year', 'name_short', 'name_full', 'nrc_code',
        'nrc_desc', 'tot_enrollment', 'pct_poc', 'num_free_lunch',
        'pct_free_lunch', 'num_reduced_lunch', 'pct_reduced_lunch',
        'federal_per_pupil_exp', 'state_local_per_pupil_exp',
        'tot_per_pupil_exp', 'num_teach'
    ]
    transformed_df = transformed_df[cols]

    # Set desired data types
    # Note: type Int64 allows for Null (missing) values; type int does not
    transformed_df['district_id'] = transformed_df['district_id'].astype('str')
    transformed_df['year'] = transformed_df['year'].astype('int')
    transformed_df['name_short'] = transformed_df['name_short'].astype('str')
    transformed_df['name_full'] = transformed_df['name_full'].astype('str')
    transformed_df['nrc_code'] = transformed_df['nrc_code'].astype('str')
    transformed_df['nrc_desc'] = transformed_df['nrc_desc'].astype('str')
    transformed_df['tot_enrollment'] = \
        transformed_df['tot_enrollment'].astype('Int64')
    transformed_df['pct_poc'] = transformed_df['pct_poc'].astype('float')
    transformed_df['num_free_lunch'] = \
        transformed_df['num_free_lunch'].astype('Int64')
    transformed_df['pct_free_lunch'] = \
        transformed_df['pct_free_lunch'].astype('Int64')
    transformed_df['num_reduced_lunch'] = \
        transformed_df['num_reduced_lunch'].astype('Int64')
    transformed_df['pct_reduced_lunch'] = \
        transformed_df['pct_reduced_lunch'].astype('Int64')
    transformed_df['federal_per_pupil_exp'] = \
        transformed_df['federal_per_pupil_exp'].astype('float')
    transformed_df['state_local_per_pupil_exp'] = \
        transformed_df['state_local_per_pupil_exp'].astype('float')
    transformed_df['tot_per_pupil_exp'] = \
        transformed_df['tot_per_pupil_exp'].astype('float')
    transformed_df['num_teach'] = transformed_df['num_teach'].astype('Int64')

    # Extract first character of string for nrc_code
    # This fixes an error where codes were formatted as '1.0' instead of '1'
    transformed_df['nrc_code'] = transformed_df['nrc_code'].str[0]

    return transformed_df


def transform_nrc_data(nrc_df):
    """Clean and transform raw NRC (needs-resources categories) data.

    This function applies appropriate data transformations and cleaning
    operations to process NRC data, including performing calculations to add
    relevant data columns.

    Args:
        nrc_df (DataFrame): data on needs-resources categories

    Returns:
        DataFrame: transformed NRC data
    """
    transformed_df = nrc_df.copy()

    # Convert all column names to lowercase
    transformed_df.columns = transformed_df.columns.str.lower()

    # Filter by district-level
    transformed_df = transformed_df[
        transformed_df['aggregation_type'] == 'District'
    ]

    # Select only relevant columns
    transformed_df = \
        transformed_df[['aggregation_code', 'report_school_year',
                        'nrc_code', 'nrc_desc']]

    # Rename aggregation_code as entity_cd
    transformed_df = \
        transformed_df.rename(columns={'aggregation_code': 'entity_cd'})

    # Add column for year formatted as int
    transformed_df['year'] = \
        transformed_df['report_school_year'].str[-2:].astype(int) + 2000

    # Convert nrc_code to string
    transformed_df['nrc_code'] = transformed_df['nrc_code'].astype(str)

    # Select final columns
    transformed_df = transformed_df[['entity_cd', 'year',
                                     'nrc_code', 'nrc_desc']]

    # Drop duplicates
    transformed_df = transformed_df.drop_duplicates()

    return transformed_df


def transform_staffing_data(staffing_df):
    """Clean and transform raw school staffing data.

    This function applies relevant data transformations and cleaning operations
    to raw school staffing data, including filtering relevant data.

    Args:
        staffing_df (DataFrame): data on school staffing

    Returns:
        DataFrame: transformed staffing data
    """
    transformed_df = staffing_df.copy()

    # Filter to include only most recent year of data
    latest_year = transformed_df['YEAR'].max()
    transformed_df = transformed_df[transformed_df['YEAR'] == latest_year]

    # Select only relevant columns
    transformed_df = transformed_df[['ENTITY_CD', 'YEAR', 'NUM_TEACH']]

    # Convert YEAR and NUM_TEACH to int
    transformed_df['YEAR'] = transformed_df['YEAR'].astype('int')
    transformed_df['NUM_TEACH'] = \
        transformed_df['NUM_TEACH'].astype('Int64')

    # Where NUM_TEACH is recorded as 0, replace 0 with NaN
    transformed_df['NUM_TEACH'] = \
        transformed_df['NUM_TEACH'].replace(0, np.nan)

    # Convert all column names to lowercase
    transformed_df.columns = transformed_df.columns.str.lower()

    return transformed_df


def transform_expenditures_data(expenditures_df):
    """Clean and transform raw expenditures data on school district funding.

    This function applies relevant data transformations and cleaning operations
    to data on school district expenditures, including calculating relevant
    data columns.

    Args:
        expenditures_df (DataFrame): data on school expenditures and funding

    Returns:
        DataFrame: transformed expenditures data
    """
    transformed_df = expenditures_df.copy()

    # Filter to include only most recent year of data
    latest_year = transformed_df['YEAR'].max()
    transformed_df = transformed_df[transformed_df['YEAR'] == latest_year]

    # Select only relevant columns
    transformed_df = transformed_df[[
        'ENTITY_CD', 'YEAR', 'PUPIL_COUNT_TOT', 'FEDERAL_EXP',
        'STATE_LOCAL_EXP', 'FED_STATE_LOCAL_EXP'
    ]]

    # Convert YEAR and PUPIL_COUNT_TOT to int
    transformed_df['YEAR'] = transformed_df['YEAR'].astype('int')
    transformed_df['PUPIL_COUNT_TOT'] = \
        transformed_df['PUPIL_COUNT_TOT'].astype('Int64')

    # Convert all other numerical columns to floats
    transformed_df['FEDERAL_EXP'] = \
        transformed_df['FEDERAL_EXP'].astype('float')
    transformed_df['STATE_LOCAL_EXP'] = \
        transformed_df['STATE_LOCAL_EXP'].astype('float')
    transformed_df['FED_STATE_LOCAL_EXP'] = \
        transformed_df['FED_STATE_LOCAL_EXP'].astype('float')

    # Where expenditures are recorded as 0, replace 0 with NaN
    transformed_df[
        ['FEDERAL_EXP', 'STATE_LOCAL_EXP', 'FED_STATE_LOCAL_EXP']
    ] = transformed_df[
        ['FEDERAL_EXP', 'STATE_LOCAL_EXP', 'FED_STATE_LOCAL_EXP']
    ].replace(0, np.nan)

    # Calculate columns for per-pupil expenditures at all levels
    transformed_df['FEDERAL_PER_PUPIL_EXP'] = \
        transformed_df['FEDERAL_EXP'] / transformed_df['PUPIL_COUNT_TOT']
    transformed_df['STATE_LOCAL_PER_PUPIL_EXP'] = \
        transformed_df['STATE_LOCAL_EXP'] / transformed_df['PUPIL_COUNT_TOT']
    transformed_df['TOT_PER_PUPIL_EXP'] = \
        transformed_df['FED_STATE_LOCAL_EXP'] / \
        transformed_df['PUPIL_COUNT_TOT']

    # Convert all column names to lowercase
    transformed_df.columns = transformed_df.columns.str.lower()

    return transformed_df


def transform_student_data(students_df):
    """Clean and transform raw student data for free and reduced lunches.

    This function applies relevant data transformation and cleaning operations
    to data on students and free/reduced lunches.

    Args:
        students_df (DataFrame) data on students and free/reduced lunches

    Returns:
        DataFrame: transformed student data for free/reduced lunches
    """
    transformed_df = students_df.copy()

    # Filter to include only most recent year of data
    latest_year = transformed_df['YEAR'].max()
    transformed_df = transformed_df[transformed_df['YEAR'] == latest_year]

    # Select only relevant columns
    transformed_df = transformed_df[
        ['ENTITY_CD', 'YEAR', 'NUM_FREE_LUNCH',
         'PER_FREE_LUNCH', 'NUM_REDUCED_LUNCH', 'PER_REDUCED_LUNCH']
    ]

    # Convert numerical columns to int
    transformed_df['YEAR'] = transformed_df['YEAR'].astype('int')
    transformed_df['NUM_FREE_LUNCH'] = \
        transformed_df['NUM_FREE_LUNCH'].astype('int')
    transformed_df['PER_FREE_LUNCH'] = \
        transformed_df['PER_FREE_LUNCH'].astype('int')
    transformed_df['NUM_REDUCED_LUNCH'] = \
        transformed_df['NUM_REDUCED_LUNCH'].astype('int')
    transformed_df['PER_REDUCED_LUNCH'] = \
        transformed_df['PER_REDUCED_LUNCH'].astype('int')

    # Rename columns with 'PER' for percent to 'PCT'
    transformed_df = transformed_df.rename(
        columns={'PER_FREE_LUNCH': 'PCT_FREE_LUNCH',
                 'PER_REDUCED_LUNCH': 'PCT_REDUCED_LUNCH'}
    )

    # Convert all column names to lowercase
    transformed_df.columns = transformed_df.columns.str.lower()

    return transformed_df


def transform_district_data(district_df_list):
    """Clean and transform raw data on school district IDs.

    This function applies relevant data transformation and cleaning operations
    to data on school districts with a focus on uniquely identifying each
    district by name and ID.

    The function processes a list of DataFrames each containing district data
    to produce a single DataFrame summarizing each district independent of
    year.

    Args:
        district_df_list (list<DataFrame>): list of DataFrames, each containing
            one year of raw school district data

    Returns:
        DataFrame: transformed school district identification data
    """
    transformed_df = pd.concat(district_df_list, ignore_index=True)

    # Filter by school districts only, exclude other entities
    transformed_df = transformed_df[
        transformed_df['GROUP_NAME'] == 'Public School District']

    # Select relevant columns
    transformed_df = transformed_df[[
        'ENTITY_CD', 'ENTITY_NAME']]

    # Remove duplicate rows
    transformed_df = transformed_df.drop_duplicates()

    # Add column for the length of entity_name
    transformed_df['NAME_LENGTH'] = transformed_df['ENTITY_NAME'].str.len()

    # Extract only rows with shortest entity name for each entity
    district_short_names_df = \
        transformed_df.loc[transformed_df.groupby('ENTITY_CD')[
            'NAME_LENGTH'].idxmin()]
    district_short_names_df = district_short_names_df[[
        'ENTITY_CD', 'ENTITY_NAME']]
    district_short_names_df = district_short_names_df.rename(
        columns={'ENTITY_NAME': 'NAME_SHORT'})

    # Extract only rows with longest entity name for each entity
    district_long_names_df = \
        transformed_df.loc[transformed_df.groupby('ENTITY_CD')[
            'NAME_LENGTH'].idxmax()]
    district_long_names_df = district_long_names_df[[
        'ENTITY_CD', 'ENTITY_NAME']]
    district_long_names_df = district_long_names_df.rename(
        columns={'ENTITY_NAME': 'NAME_FULL'})

    # Join data sets for short names and long names
    final_transformed_df = pd.merge(
        district_short_names_df,
        district_long_names_df,
        on='ENTITY_CD', how='inner'
    )

    # Change name of ENTITY_CD column
    final_transformed_df = final_transformed_df.rename(
        columns={'ENTITY_CD': 'DISTRICT_ID'})

    # Convert all column names to lowercase
    final_transformed_df.columns = final_transformed_df.columns.str.lower()

    return final_transformed_df


def transform_enrollment_data(enrollment_df, demographics_df):
    """Clean and transform data on school district enrollment and demographics.

    This function applies relevant data transformation and cleaning operations
    to process raw data on district enrollment and demographics, including
    joining two tables.

    Args:
        enrollment_df (DataFrame): data on district enrollment
        demographics_df (DataFrame): data on district demographics

    Returns:
        DataFrame: transformed data on district enrolmment and demographics
    """
    enroll_transformed_df = enrollment_df.copy()
    demo_transformed_df = demographics_df.copy()

    # Select relevant columns
    enroll_transformed_df = enroll_transformed_df[['ENTITY_CD', 'YEAR', 'K12']]
    demo_transformed_df = demo_transformed_df[[
        'ENTITY_CD', 'YEAR', 'NUM_WHITE', 'PER_WHITE']]

    # Filter to include only latest year of data
    latest_year = max(enroll_transformed_df['YEAR'].unique().tolist())
    enroll_transformed_df = \
        enroll_transformed_df[enroll_transformed_df['YEAR'] == latest_year]
    demo_transformed_df = \
        demo_transformed_df[demo_transformed_df['YEAR'] == latest_year]

    # Join enrollment and demographics tables on ENTITY_CD and YEAR
    transformed_df = pd.merge(enroll_transformed_df, demo_transformed_df, on=[
                              'ENTITY_CD', 'YEAR'], how='inner')

    # Convert counts and percentages to float dtype for calculations
    transformed_df['K12'] = transformed_df['K12'].astype('float')
    transformed_df['NUM_WHITE'] = transformed_df['NUM_WHITE'].astype('float')
    transformed_df['PER_WHITE'] = transformed_df['PER_WHITE'].astype('float')

    # Calculate precise value for percentage white from raw counts
    transformed_df['PER_WHITE_CALC'] = transformed_df['NUM_WHITE'] / \
        transformed_df['K12'] * 100

    # Calculate percentage students of color from percentage white
    transformed_df['PCT_POC'] = 100 - transformed_df['PER_WHITE_CALC']

    # Convert enrollment to integer
    transformed_df['K12'] = transformed_df['K12'].astype('int')

    # Convert year to integer
    transformed_df['YEAR'] = transformed_df['YEAR'].astype('int')

    # Select final columns
    transformed_df = transformed_df[['ENTITY_CD', 'YEAR', 'K12', 'PCT_POC']]

    # Rename column K12
    transformed_df = transformed_df.rename(columns={'K12': 'TOT_ENROLLMENT'})

    # Convert all column names to lowercase
    transformed_df.columns = transformed_df.columns.str.lower()

    return transformed_df


def transform_grad_rate_data(grad_rate_df):
    """Clean and transform raw data on school district graduation rates.

    This function applies relevant data transformation and cleaning operations
    to process raw data on school district graduation rates, including
    filtering relevant data and calculating relevant data columns to add.

    Args:
        grad_rate_df (DataFrame): data on graduation rates

    Returns:
        DataFrame: transformed graduation rate data
    """
    transformed_df = grad_rate_df.copy()

    # Convert all column names to lowercase
    transformed_df.columns = transformed_df.columns.str.lower()

    # Select relevant columns
    cols_to_include = [
        'report_school_year', 'aggregation_type', 'aggregation_code',
        'nrc_code', 'nrc_desc', 'membership_desc', 'subgroup_name',
        'enroll_cnt', 'grad_cnt', 'grad_pct'
    ]
    transformed_df = transformed_df[cols_to_include]

    # Filter by statewide and district-level aggregations
    transformed_df = transformed_df[transformed_df['aggregation_type'].isin([
        'Statewide', 'District'])]

    # Ensure subgroup values are formatted consistently
    subgroups_mapping = {
        'American Indian/Alaska Native': 'American Indian or Alaska Native',
        'Asian or Native Hawaiian/Other Pacific Islander':
        'Asian or Pacific Islander',
        'Asian/Pacific Islander': 'Asian or Pacific Islander',
        'Black': 'Black or African American',
        'Hispanic': 'Hispanic or Latino',
        'Not English Language Learner': 'Non-English Language Learner'
    }
    transformed_df['subgroup_name'] = transformed_df['subgroup_name'].replace(
        subgroups_mapping)

    # Filter to include a set list of subgroups
    subgroups = ['All Students', 'American Indian or Alaska Native',
                 'Asian or Pacific Islander', 'Black or African American',
                 'Economically Disadvantaged', 'English Language Learner',
                 'Female', 'General Education Students', 'Hispanic or Latino',
                 'Homeless', 'In Foster Care', 'Male', 'Migrant',
                 'Multiracial', 'Non-English Language Learner',
                 'Not Economically Disadvantaged', 'Not Homeless',
                 'Not Migrant', 'Not in Foster Care',
                 'Parent Not in Armed Forces', 'Parent in Armed Forces',
                 'Students with Disabilities', 'White']
    transformed_df = transformed_df[transformed_df['subgroup_name'].isin(
        subgroups)]

    # Ensure cohort membership group values are formatted consistently
    transformed_df['membership_desc'] = \
        transformed_df['membership_desc'].str[20:43]

    # Add column for year formatted as int
    transformed_df['graduation_year'] = \
        transformed_df['report_school_year'].str[-2:].astype(int) + 2000

    # Add a boolean flag column for whether or not values are suppressed
    # Suppressions are indicated by the character '-'
    transformed_df['suppression_flag'] = \
        np.where(transformed_df['grad_cnt'] == '-', 1, 0)

    # Replace suppressed values in GRAD_CNT and GRAD_PCT columns with Null to
    # allow for numeric data type
    transformed_df['grad_cnt'] = transformed_df['grad_cnt'].replace(
        '-', np.nan)
    transformed_df['grad_cnt'] = transformed_df['grad_cnt'].replace(
        '-', np.nan)

    # Convert GRAD_CNT and ENROLL_CNT columns to numeric
    transformed_df['grad_cnt'] = pd.to_numeric(
        transformed_df['grad_cnt'], errors='coerce')
    transformed_df['enroll_cnt'] = pd.to_numeric(
        transformed_df['enroll_cnt'], errors='coerce')

    # Calculate numeric column for graduation percent
    transformed_df['grad_pct_numeric'] = transformed_df['grad_cnt'] / \
        transformed_df['enroll_cnt']

    # Rename string column for GRAD_PCT
    transformed_df = transformed_df.rename(
        columns={'grad_pct': 'grad_pct_text'})

    # Drop duplicates; sort by SUPPRESSION_FLAG with 0 (not suppresed) on top
    # then sort by ENROLL_CNT descending; for duplicates, keep the 1st row
    transformed_df = transformed_df.sort_values(
        by=['suppression_flag', 'enroll_cnt'], ascending=[True, False])
    transformed_df = transformed_df.drop_duplicates(
        subset=['aggregation_code', 'membership_desc', 'subgroup_name'],
        keep='first')

    # Final dataset should have exactly 1 row for each combination of groups;
    # add rows for missing groups to indicate missing values
    all_years = transformed_df[['report_school_year',
                                'graduation_year']].drop_duplicates()
    all_aggregations = transformed_df[[
        'aggregation_type', 'aggregation_code',
        'nrc_code', 'nrc_desc']].drop_duplicates()
    all_memberships = transformed_df['membership_desc'].drop_duplicates()
    all_subgroups = transformed_df['subgroup_name'].drop_duplicates()
    # Cross join groups data to create a master DF with all group combos
    all_groups = pd.merge(all_years, all_aggregations, how='cross').merge(
        all_memberships, how='cross').merge(all_subgroups, how='cross')
    # Join all_groups with data to ensure all groups are represented
    transformed_df = pd.merge(all_groups, transformed_df, on=[
        'report_school_year', 'graduation_year', 'aggregation_type',
        'aggregation_code', 'nrc_code', 'nrc_desc', 'membership_desc',
        'subgroup_name'], how='left')

    # Set order for returned columns
    cols_order = [
        'graduation_year', 'aggregation_code', 'membership_desc',
        'subgroup_name', 'report_school_year', 'aggregation_type', 'nrc_code',
        'nrc_desc', 'enroll_cnt', 'grad_cnt', 'grad_pct_text',
        'grad_pct_numeric', 'suppression_flag'
    ]
    transformed_df = transformed_df[cols_order]

    return transformed_df
