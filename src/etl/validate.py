"""Functions for data validation within ETL pipelines."""


import numpy as np
from pandas.api import types as ptypes


def validate_district_characteristics_data(districts_df):
    """Perform data validation checks on school district characteristics data.

    Args:
        districts_df (DataFrame): data on school district characteristics

    Returns:
        dict<str, boolean>: mapping of individual data validation test names to
            test results
        boolean: whether or not all validation checks collectively passed
    """
    # Kepp track of results of tests
    results = {}
    success = True

    # Test 1: data is non-empty
    test_1_success = (len(districts_df) > 0)
    results['Dataset is non-empty'] = test_1_success
    success = success and test_1_success

    # Test 2: column names match expected
    expected_columns = [
        'district_id', 'year', 'name_short', 'name_full', 'nrc_code',
        'nrc_desc', 'tot_enrollment', 'pct_poc', 'num_free_lunch',
        'pct_free_lunch', 'num_reduced_lunch', 'pct_reduced_lunch',
        'federal_per_pupil_exp', 'state_local_per_pupil_exp',
        'tot_per_pupil_exp', 'num_teach'
    ]
    test_2_success = (list(districts_df.columns) == expected_columns)
    results['Column names match expected'] = test_2_success
    success = success and test_2_success

    # Test 3: columns match expected data types
    test_3_success = ptypes.is_string_dtype(districts_df['district_id']) and \
        ptypes.is_integer_dtype(districts_df['year']) and \
        ptypes.is_string_dtype(districts_df['name_short']) and \
        ptypes.is_string_dtype(districts_df['name_full']) and \
        ptypes.is_string_dtype(districts_df['nrc_code']) and \
        ptypes.is_string_dtype(districts_df['nrc_desc']) and \
        ptypes.is_integer_dtype(districts_df['tot_enrollment']) and \
        ptypes.is_float_dtype(districts_df['pct_poc']) and \
        ptypes.is_integer_dtype(districts_df['num_free_lunch']) and \
        ptypes.is_integer_dtype(districts_df['pct_free_lunch']) and \
        ptypes.is_integer_dtype(districts_df['num_reduced_lunch']) and \
        ptypes.is_integer_dtype(districts_df['pct_reduced_lunch']) and \
        ptypes.is_float_dtype(districts_df['federal_per_pupil_exp']) and \
        ptypes.is_float_dtype(districts_df['state_local_per_pupil_exp']) and \
        ptypes.is_float_dtype(districts_df['tot_per_pupil_exp']) and \
        ptypes.is_integer_dtype(districts_df['num_teach'])
    results['Coumns match expected data types'] = test_3_success
    success = success and test_3_success

    # Test 4: no null values for district_id and year
    test_4_success = \
        not districts_df[['district_id', 'year']].isna().any().any()
    results['No missing values for district ID or year'] = test_4_success
    success = success and test_4_success

    # Test 5: no duplicates for district_id and year
    test_5_success = \
        (len(districts_df) ==
         len(districts_df[['district_id', 'year']].drop_duplicates()))
    results['No duplicates for district ID and year'] = test_5_success
    success = success and test_5_success

    # Test 6: every combination of district_id and year is present
    test_6_success = \
        (len(districts_df) ==
         (districts_df['district_id'].nunique() *
          districts_df['year'].nunique()))
    results['All district ID and year comibinations present'] = test_6_success
    success = success and test_6_success

    # Test 7: tot_enrollment is either null or > 0
    test_7_success = (districts_df['tot_enrollment'].isna() |
                      districts_df['tot_enrollment'] > 0).all()
    results['Total enrollment is positive'] = test_7_success
    success = success and test_7_success

    # Test 8: pct_poc is either null or between 0 and 100
    test_8_success = (districts_df['pct_poc'].isna() |
                      ((districts_df['pct_poc'] >= 0) &
                       (districts_df['pct_poc'] <= 100))).all()
    results['Pct POC is between 0 and 100'] = test_8_success
    success = success and test_8_success

    # Test 9: num_free_lunch is either null or >= 0
    test_9_success = (districts_df['num_free_lunch'].isna() |
                      districts_df['num_free_lunch'] >= 0).all()
    results['Free lunch count is non-negative'] = test_9_success
    success = success and test_9_success

    # Test 10: pct_free_lunch is either null or between 0 and 100
    test_10_success = (districts_df['pct_free_lunch'].isna() |
                       ((districts_df['pct_free_lunch'] >= 0) &
                        (districts_df['pct_free_lunch'] <= 100))).all()
    results['Pct free lunch is between 0 and 100'] = test_10_success
    success = success and test_10_success

    # Test 11: num_reduced_lunch is either null or >= 0
    test_11_success = (districts_df['num_reduced_lunch'].isna() |
                       (districts_df['num_reduced_lunch'] >= 0)).all()
    results['Reduced lunch count is non-negative'] = test_11_success
    success = success and test_11_success

    # Test 12: pct_reduced_lunch is either null or between 0 and 100
    test_12_success = (districts_df['pct_reduced_lunch'].isna() |
                       ((districts_df['pct_reduced_lunch'] >= 0) &
                        (districts_df['pct_reduced_lunch'] <= 100))).all()
    results['Pct reduced lunch is between 0 and 100'] = test_12_success
    success = success and test_12_success

    # Test 13: federal_per_pupil_exp is either null or > 0
    test_13_success = (districts_df['federal_per_pupil_exp'].isna() |
                       districts_df['federal_per_pupil_exp'] > 0).all()
    results['Federal expenditures is positive'] = test_13_success
    success = success and test_13_success

    # Test 14: state_local_per_pupil_exp is either null or > 0
    test_14_success = (districts_df['state_local_per_pupil_exp'].isna() |
                       (districts_df['state_local_per_pupil_exp'] > 0)).all()
    results['State/local expenditures is positive'] = test_14_success
    success = success and test_14_success

    # Test 15: tot_per_pupil_exp is either null or > 0
    test_15_success = (districts_df['tot_per_pupil_exp'].isna() |
                       (districts_df['tot_per_pupil_exp'] > 0)).all()
    results['Total expenditures is positive'] = test_15_success
    success = success and test_15_success

    # Test 16: tot_per_pupil_exp is calculated correctly as a sum
    test_16_success = \
        ((districts_df['federal_per_pupil_exp'].isna()) |
         (districts_df['state_local_per_pupil_exp'].isna()) |
         (np.isclose(districts_df['tot_per_pupil_exp'],
                     districts_df['federal_per_pupil_exp'] +
                     districts_df['state_local_per_pupil_exp'],
                     equal_nan=True))).all()
    results['Total expenditures calculated correctly'] = test_16_success
    success = success and test_16_success

    # Test 17: num_teach is either null or > 0
    test_17_success = (districts_df['num_teach'].isna() |
                       districts_df['num_teach'] > 0).all()
    results['Teacher count is positive'] = test_17_success
    success = success and test_17_success

    return results, success


def validate_nrc_data(nrc_df):
    """Perform data validation checks on NRC (needs-resources categories) data.

    Args:
        nrc_df (DataFrame): data on NRCs for school districts

    Returns:
        dict<str, boolean>: mapping of individual data validation test names to
            test results
        boolean: whether or not all validation checks collectively passed
    """
    # Keep track of results of tests
    results = {}
    success = True

    # Test 1: column names match expected
    expected_coumns = ['entity_cd', 'year', 'nrc_code', 'nrc_desc']
    test_1_success = (list(nrc_df.columns) == expected_coumns)
    results['Columns match expected name'] = test_1_success
    success = success and test_1_success

    # Test 2: columns match expected data types
    test_2_success = ptypes.is_string_dtype(nrc_df['entity_cd']) and \
        ptypes.is_integer_dtype(nrc_df['year']) and \
        ptypes.is_string_dtype(nrc_df['nrc_code']) and \
        ptypes.is_string_dtype(nrc_df['nrc_desc'])
    results['Column data types match expected'] = test_2_success
    success = success and test_2_success

    # Test 3: no missing values
    test_3_success = not nrc_df.isna().any().any()
    results['No missing values'] = test_3_success
    success = success and test_3_success

    # Test 4: no duplicate entity IDs
    test_4_success = (len(nrc_df) == nrc_df['entity_cd'].nunique())
    results['No duplicate entity IDs'] = test_4_success
    success = success and test_4_success

    # Test 5: exactly one value of year
    test_5_success = (nrc_df['year'].nunique() == 1)
    results['Value for year is unique'] = test_5_success
    success = success and test_5_success

    # Test 6: nrc_code values match expected values
    expected_nrc_values = ['1', '2', '3', '4', '5', '6']
    test_6_success = (set(nrc_df['nrc_code'].unique().tolist()) ==
                      set(expected_nrc_values))
    results['NRC codes match expected values'] = test_6_success
    success = success and test_6_success

    # Test 7: there are exactly 6 nrc_desc values
    test_7_success = (nrc_df['nrc_desc'].nunique() == 6)
    results['Exactly 6 NRC description values'] = test_7_success
    success = success and test_7_success

    # Test 8: values of nrc_code and nrc_desc are paired uniquely
    test_8_success = (
        len(nrc_df[['nrc_code', 'nrc_desc']].drop_duplicates()) == 6)
    results['NRC codes and descriptions paired uniquely'] = test_8_success
    success = success and test_8_success

    return results, success


def validate_staffing_data(staffing_df):
    """Perform data validation checks on school district staffing data.

    Args:
        staffing_df (DataFrame): data on staffing for school districts

    Returns:
        dict<str, boolean>: mapping of individual data validation test names to
            test results
        boolean: whether or not all validation checks collectively passed
    """
    # Keep track of results of tests
    results = {}
    success = True

    # Test 1: column names match expected
    expected_columns = ['entity_cd', 'year', 'num_teach']
    test_1_success = (list(staffing_df.columns) == expected_columns)
    results['Columns match expected names'] = test_1_success
    success = success and test_1_success

    # Test 2: columns match expected data types
    test_2_success = ptypes.is_string_dtype(staffing_df['entity_cd']) and \
        ptypes.is_integer_dtype(staffing_df['year']) and \
        ptypes.is_integer_dtype(staffing_df['num_teach'])
    results['Column data types match expected'] = test_2_success
    success = success and test_2_success

    # Test 3: no missing values for entity ID or year
    test_3_success = \
        staffing_df[['entity_cd', 'year']].isna().any(axis=1).sum() == 0
    results['No missing values for key columns'] = test_3_success
    success = success and test_3_success

    # Test 4: no duplicate entity IDs
    test_4_success = \
        (len(staffing_df) == staffing_df['entity_cd'].nunique())
    results['No duplicate entity IDs'] = test_4_success
    success = success and test_4_success

    # Test 5: exactly one value of year
    test_5_success = (staffing_df['year'].nunique() == 1)
    results['Value for year is unique'] = test_5_success
    success = success and test_5_success

    # Test 6: teacher count is positive, > 0
    test_6_success = (staffing_df['num_teach'].isna() |
                      staffing_df['num_teach'] > 0).all()
    results['Teacher count is positive'] = test_6_success
    success = success and test_6_success

    return results, success


def validate_expenditures_data(expenditures_df):
    """Perform data validation checks on school funding expenditures data.

    Args:
        expenditures_df (DataFrame): data on funding for school districts

    Returns:
        dict<str, boolean>: mapping of individual data validation test names to
            test results
        boolean: whether or not all validation checks collectively passed
    """
    # Keep track of results of tests
    results = {}
    success = True

    # Test 1: column names match expected
    expected_columns = [
        'entity_cd', 'year', 'pupil_count_tot', 'federal_exp',
        'state_local_exp', 'fed_state_local_exp', 'federal_per_pupil_exp',
        'state_local_per_pupil_exp', 'tot_per_pupil_exp'
    ]
    test_1_success = (list(expenditures_df.columns) == expected_columns)
    results['Columns match expected names'] = test_1_success
    success = success and test_1_success

    # Test 2: columns match expected data types
    test_2_success = ptypes.is_string_dtype(expenditures_df['entity_cd']) and \
        ptypes.is_integer_dtype(expenditures_df['year']) and \
        ptypes.is_integer_dtype(expenditures_df['pupil_count_tot']) and \
        ptypes.is_float_dtype(expenditures_df['federal_exp']) and \
        ptypes.is_float_dtype(expenditures_df['state_local_exp']) and \
        ptypes.is_float_dtype(expenditures_df['fed_state_local_exp']) and \
        ptypes.is_float_dtype(expenditures_df['federal_per_pupil_exp']) and \
        ptypes.is_float_dtype(
            expenditures_df['state_local_per_pupil_exp']) and \
        ptypes.is_float_dtype(expenditures_df['tot_per_pupil_exp'])
    results['Column data types match expected'] = test_2_success
    success = success and test_2_success

    # Test 3: no missing values for entity ID or year
    test_3_success = \
        expenditures_df[['entity_cd', 'year']].isna().any(axis=1).sum() == 0
    results['No missing values for key columns'] = test_3_success
    success = success and test_3_success

    # Test 4: no duplicate entity IDs
    test_4_success = \
        (len(expenditures_df) == expenditures_df['entity_cd'].nunique())
    results['No duplicate entity IDs'] = test_4_success
    success = success and test_4_success

    # Test 5: total expenditures is calculated correctly
    test_5_success = (np.isclose(
        expenditures_df['fed_state_local_exp'],
        (expenditures_df['federal_exp'] + expenditures_df['state_local_exp']),
        equal_nan=True
    ) | (expenditures_df[
        ['fed_state_local_exp', 'state_local_exp', 'federal_exp']
    ].isna().any(axis=1))).all()
    results['Total expenditures calculated correctly'] = test_5_success
    success = success and test_5_success

    # Test 6: federal per pupil is calculated correctly
    test_6_success = np.isclose(
        expenditures_df['federal_per_pupil_exp'],
        (expenditures_df['federal_exp'] / expenditures_df['pupil_count_tot']),
        equal_nan=True
    ).all()
    results['Federal per pupil calculated correctly'] = test_6_success
    success = success and test_6_success

    # Test 7: state/local per pupil is calculated correctly
    test_7_success = np.isclose(
        expenditures_df['state_local_per_pupil_exp'],
        (expenditures_df['state_local_exp'] /
         expenditures_df['pupil_count_tot']),
        equal_nan=True
    ).all()
    results['State/local per pupil calculated correctly'] = test_7_success
    success = success and test_7_success

    # Test 8: total per pupil is calculated correctly
    test_8_success = np.isclose(
        expenditures_df['tot_per_pupil_exp'],
        (expenditures_df['fed_state_local_exp'] /
         expenditures_df['pupil_count_tot']),
        equal_nan=True
    ).all()
    results['Total per pupil calculated correctly'] = test_8_success
    success = success and test_8_success

    # Test 9: per pupil values are consistent
    test_9_success = (np.isclose(
        expenditures_df['tot_per_pupil_exp'],
        (expenditures_df['federal_per_pupil_exp'] +
         expenditures_df['state_local_per_pupil_exp']),
        equal_nan=True
    ) | (expenditures_df[
        ['tot_per_pupil_exp', 'federal_per_pupil_exp',
         'state_local_per_pupil_exp']
    ].isna().any(axis=1))).all()
    results['Per pupil calculations are mutually consistent'] = test_9_success
    success = success and test_9_success

    return results, success


def validate_student_data(students_df):
    """Perform data validation checks on student free/reduced lunch data.

    Args:
        students_df (DataFrame): data on students and free/reduced lunches

    Returns:
        dict<str, boolean>: mapping of individual data validation test names to
            test results
        boolean: whether or not all validation checks collectively passed
    """
    # Keep track of results of tests
    results = {}
    success = True

    # Test 1: column names match expected
    expected_columns = ['entity_cd', 'year', 'num_free_lunch',
                        'pct_free_lunch', 'num_reduced_lunch',
                        'pct_reduced_lunch']
    test_1_success = (list(students_df.columns) == expected_columns)
    results['Columns match expected names'] = test_1_success
    success = success and test_1_success

    # Test 2: columns match expected data types
    test_2_success = ptypes.is_string_dtype(students_df['entity_cd']) and \
        ptypes.is_integer_dtype(students_df['year']) and \
        ptypes.is_integer_dtype(students_df['num_free_lunch']) and \
        ptypes.is_integer_dtype(students_df['pct_free_lunch']) and \
        ptypes.is_integer_dtype(students_df['num_reduced_lunch']) and \
        ptypes.is_integer_dtype(students_df['pct_reduced_lunch'])
    results['Column data types match expected'] = test_2_success
    success = success and test_2_success

    # Test 3: no missing values for entity ID or year
    test_3_success = \
        students_df[['entity_cd', 'year']].isna().any(axis=1).sum() == 0
    results['No missing values for key columns'] = test_3_success
    success = success and test_3_success

    # Test 4: no duplicate entity IDs
    test_4_success = (len(students_df) == students_df['entity_cd'].nunique())
    results['No duplicate entity IDs'] = test_4_success
    success = success and test_4_success

    # Test 5: pct free lunch between 0 and 100
    test_5_success = (students_df['pct_free_lunch'].min() >= 0 and
                      students_df['pct_free_lunch'].max() <= 100)
    results['Percent free lunch between 0 and 100'] = test_5_success
    success = success and test_5_success

    # Test 6: pct reduced lunch between 0 and 100
    test_6_success = (students_df['pct_reduced_lunch'].min() >= 0 and
                      students_df['pct_reduced_lunch'].max() <= 100)
    results['Percent reduced lunch between 0 and 100'] = test_6_success
    success = test_6_success

    return results, success


def validate_district_data(districts_df):
    """Perform data validation checks on school district identification data.

    Args:
        districts_df (DataFrame): data on school district identification

    Returns:
        dict<str, boolean>: mapping of individual data validation test names to
            test results
        boolean: whether or not all validation checks collectively passed
    """
    # Keep track of results of tests
    results = {}
    success = True

    # Test 1: column names match expected
    expected_columns = ['district_id', 'name_short', 'name_full']
    test_1_success = (list(districts_df.columns) == expected_columns)
    results['Columns match expected names'] = test_1_success
    success = success and test_1_success

    # Test 2: columns match expected data types
    test_2_success = ptypes.is_string_dtype(districts_df['district_id']) and \
        ptypes.is_string_dtype(districts_df['name_short']) and \
        ptypes.is_string_dtype(districts_df['name_full'])
    results['Column data types match expected'] = test_2_success
    success = success and test_2_success

    # Test 3: no missing values
    test_3_success = districts_df.isna().any(axis=1).sum() == 0
    results['No missing values'] = test_3_success
    success = success and test_3_success

    # Test 4: no duplicate district IDs
    test_4_success = (len(districts_df) ==
                      districts_df['district_id'].nunique())
    results['No duplicate district IDs'] = test_4_success
    success = success and test_4_success

    return results, success


def validate_enrollment_data(enrollment_df):
    """Perform data validation checks on enrollment and demographics data.

    Args:
        enrollment_df (DataFrame): data on enrollment and demographics

    Returns:
        dict<str, boolean>: mapping of individual data validation test names to
            test results
        boolean: whether or not all validation checks collectively passed
    """
    # Keep track of results of tests
    results = {}
    success = True

    # Test 1: column names match expected
    expected_columns = ['entity_cd', 'year', 'tot_enrollment', 'pct_poc']
    test_1_success = (list(enrollment_df.columns) == expected_columns)
    results['Columns match expected names'] = test_1_success
    success = success and test_1_success

    # Test 2: columns match expected data types
    test_2_success = ptypes.is_string_dtype(enrollment_df['entity_cd']) and \
        ptypes.is_integer_dtype(enrollment_df['year']) and \
        ptypes.is_integer_dtype(enrollment_df['tot_enrollment']) and \
        ptypes.is_float_dtype(enrollment_df['pct_poc'])
    results['Column data types match expected'] = test_2_success
    success = success and test_2_success

    # Test 3: no rows with nulls for entity_cd, year, or tot_enrollment
    test_3_success = enrollment_df[[
        'entity_cd', 'year', 'tot_enrollment']].isna().any(axis=1).sum() == 0
    results['No missing values for ID, year, or enrollment'] = test_3_success
    success = success and test_3_success

    # Test 4: no duplicate entity IDs
    test_4_success = (len(enrollment_df) ==
                      enrollment_df['entity_cd'].nunique())
    results['No duplicate entity IDs'] = test_4_success
    success = success and test_4_success

    # Test 5: exactly 1 value for year
    test_5_success = (enrollment_df['year'].nunique() == 1)
    results['Unique value of year'] = test_5_success
    success = success and test_5_success

    # Test 6: enrollment is non-negative
    test_6_success = not (enrollment_df['tot_enrollment'] < 0).any(axis=None)
    results['Enrollment is non-negative'] = test_6_success
    success = success and test_6_success

    # Test 7: pct_poc is between 0 and 100
    test_7_success = enrollment_df['pct_poc'].min() >= 0.0 \
        and enrollment_df['pct_poc'].max() <= 100.0
    results['All percentages between 0 and 100'] = test_7_success
    success = success and test_7_success

    # Test 8: pct_poc is missing only when enrollment is 0
    test_8_success = (
        enrollment_df[enrollment_df['pct_poc'].isna()]
        ['tot_enrollment'] == 0).all()
    results['Missing percentage POC implies enrollment of 0'] = test_8_success
    success = success and test_8_success

    # Test 9: if enrollment is 0, then pct_poc must be missing
    test_9_success = (
        enrollment_df[enrollment_df['tot_enrollment'] == 0]
        ['pct_poc'].isna().all())
    results['Enrollment of 0 implies missing percentage POC'] = test_9_success
    success = success and test_9_success

    return results, success


def validate_grad_rate_data(grad_rate_df):
    """Perform data validation checks on school district graduation rate data.

    Args:
        grad_rate_df (DataFrame): data on graduation rates

    Returns:
        dict<str, boolean>: mapping of individual data validation test names to
            test results
        boolean: whether or not all validation checks collectively passed
    """
    # Keep track of results of tests
    results = {}
    success = True

    # Test 1: years must be unique
    test_1_success = (grad_rate_df['report_school_year'].nunique(
    ) == 1 and grad_rate_df['graduation_year'].nunique() == 1)
    results['Years are unique'] = test_1_success
    success = success and test_1_success

    # Test 2: year values must match
    test_2_success = grad_rate_df['graduation_year'].equals(
        grad_rate_df['report_school_year'].str[-2:].astype(int) + 2000)
    results['Year columns match'] = test_2_success
    success = success and test_2_success

    # Test 3: no group values are missing
    # Group values are values for years, aggregations, memberships, and
    # subgroups
    group_cols = ['report_school_year', 'graduation_year', 'aggregation_type',
                  'aggregation_code', 'membership_desc', 'subgroup_name']
    test_3_success = (grad_rate_df[group_cols].isna().any(axis=1).sum() == 0)
    results['No missing group values'] = test_3_success
    success = success and test_3_success

    # Test 4: no missing values for NRC descriptions of districts
    test_4_success = (grad_rate_df[grad_rate_df['aggregation_type'] ==
                                   'District'][['nrc_code', 'nrc_desc']]
                      .isna().any(axis=1).sum() == 0)
    results['No missing district NRCs'] = test_4_success
    success = success and test_4_success

    # Test 5: membership values exactly match expected list
    expected_memberships = ['4 Year Outcome', '4 Year Outcome - August',
                            '5 Year Outcome', '5 Year Outcome - August',
                            '6 Year Outcome', '6 Year Outcome - August']
    test_5_success = \
        (set(grad_rate_df['membership_desc'].unique().tolist()) ==
         set(expected_memberships))
    results['Memberships match expected values'] = test_5_success
    success = success and test_5_success

    # Test 6: subgroup values exactly match expected list
    expected_subgroups = [
        'All Students', 'American Indian or Alaska Native',
        'Asian or Pacific Islander', 'Black or African American',
        'Economically Disadvantaged', 'English Language Learner', 'Female',
        'General Education Students', 'Hispanic or Latino', 'Homeless',
        'In Foster Care', 'Male', 'Migrant', 'Multiracial',
        'Non-English Language Learner', 'Not Economically Disadvantaged',
        'Not Homeless', 'Not Migrant', 'Not in Foster Care',
        'Parent Not in Armed Forces', 'Parent in Armed Forces',
        'Students with Disabilities', 'White'
    ]
    test_6_success = \
        (set(grad_rate_df['subgroup_name'].unique().tolist()) ==
         set(expected_subgroups))
    results['Subgroups match expected values'] = test_6_success
    success = success and test_6_success

    # Test 7: graduation rates are calculated correctly
    test_7_success = np.allclose(
        grad_rate_df['grad_pct_numeric'],
        grad_rate_df['grad_cnt'] / grad_rate_df['enroll_cnt'],
        equal_nan=True)
    results['Graduation rate calculations are correct'] = test_7_success
    success = success and test_7_success

    # Test 8: all numeric values are non-negative
    test_8_success = not (
        grad_rate_df[['enroll_cnt', 'grad_cnt', 'grad_pct_numeric']] < 0)\
        .any(axis=None)
    results['All counts are non-negative'] = test_8_success
    success = success and test_8_success

    # Test 9: no groups are duplicated
    test_9_success = grad_rate_df.duplicated(subset=group_cols).sum() == 0
    results['No duplicated groups'] = test_9_success
    success = success and test_9_success

    # Test 10: all group combinations are present
    aggregations_count = grad_rate_df['aggregation_code'].nunique()
    expected_group_count = aggregations_count * \
        len(expected_memberships) * len(expected_subgroups)
    test_10_success = len(grad_rate_df) == expected_group_count
    results['All group combinations present'] = test_10_success
    success = success and test_10_success

    return results, success
