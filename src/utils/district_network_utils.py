"""Utilities for managing network graphs of school districts.

This module provides functions for using algorithms and data structures to
build adjacency graph networks of similar school districts.
"""


import numpy as np
from sklearn.compose import ColumnTransformer, make_column_selector
from sklearn.neighbors import NearestNeighbors
from sklearn.preprocessing import MinMaxScaler, OneHotEncoder
from sklearn.impute import KNNImputer

from src.utils.adjacency_list_graph import AdjacencyListGraph


def get_district_adjacency_graph(district_characteristics_df, k):
    """Create an adjacency graph connecting similar school districts.

    Uses a custom AdjacencyListGraph data structure and a k-nearest neighbors
    model to draw edges between similar districts. For each district, a
    non-directed edge is drawn between that district and each of its
    k-nearest neighbors.

    The overall time complexity of this algorithm is O(N * (DlogN + k)) for
    N school districts, D columns/dimensions of data, and k neighbors. Given
    D and k as constants, the asymptotic time complexity simplifies to
    O(NlogN).

    Args:
        district_characteristics_df (DataFrame): school district data, filtered
            to include exactly 1 year of data and 1 row per school district
        k (int): minimum number of edges to draw for each district

    Returns:
        AdjacencyListGraph: adjacency graph network containing district
            vertex and edge data
    """
    # The data set must contain exactly 1 year and exactly 1 row per school
    # district; otherwise, these algorithms will break
    if not district_characteristics_df['district_id'].is_unique:
        # Return an empty adjacency list graph and exit the function
        return AdjacencyListGraph()

    # Initialize adjacency graph
    adjacency_list_graph = AdjacencyListGraph()

    # Fit KNN model
    # This function is O(D * NlogN) for N school districts and D dimensions
    # (columns) of data
    distances, indices = fit_district_k_nearest_neighbors(
        district_characteristics_df, k
    )

    # Iterate through districts
    # This outer loop has O(N) time complexity; the inner loop has time
    # complexity O(k); the total complexity for the loop is O(N * k)
    for i in range(len(indices)):
        # indices is a list of lists; each list has k+1 elements with a
        # district index as the first value and indexes of adjacent districts
        # as the other values
        # indices are in the same order as district_filtered_df

        # Extract values
        indices_row = indices[i]
        weights_row = distances[i]
        district_index = indices_row[0]
        adjacent_district_indexes = indices_row[1:]
        edge_weights = weights_row[1:]

        # Extract district data associated with district_index
        district_record = \
            district_characteristics_df.iloc[district_index].to_dict()
        district_name = district_record['name_full']

        # Add edges to graph
        # This inner loop executes k times for k neighbors per district
        for j in range(len(adjacent_district_indexes)):
            # Index values
            adj_district_index = adjacent_district_indexes[j]
            edge_weight = edge_weights[j]

            # Extract district data associated with adj_district_index
            adj_district_record = \
                district_characteristics_df.iloc[adj_district_index].to_dict()
            adj_district_name = adj_district_record['name_full']

            # Add edge between districts, including district data
            adjacency_list_graph.add_edge(district_name, district_record,
                                          adj_district_name,
                                          adj_district_record, edge_weight)

    return adjacency_list_graph


def fit_district_k_nearest_neighbors(district_characteristics_df, k):
    """Fit a k-nearest neighbors model to school district data.

    Calculates the Euclidean district between each school district according to
    district characteristics, and determines the k districts nearest to each
    district.

    This algorithm has a time complexity of O(D * NlogN) for a data set with
    N rows and D columns.

    Args:
        district_characteristics_df (DataFrame): school district data, filtered
            to include exactly 1 year of data and 1 row per school district
        k (int): number of nearest neighbors to calculate for each district

    Returns:
        distances (ndarray): the Euclidean distances of each district to each
            of its k-nearest district neighbors
        indices (ndarray): the integer row indices of the k-nearest district
            neighbors to each district, including the district itself as the
            nearest neighbor
            Example: [[0, 2, 5], [1, 2, 7], [2, 6, 3]]
    """
    # Format data for ML
    # All vectorized DataFrame operations are O(1)
    features_df = district_characteristics_df.copy()

    # Select desired feature columns only
    features_df = features_df[['nrc_category', 'tot_enrollment', 'pct_poc',
                               'pct_free_lunch', 'tot_per_pupil_exp',
                               'student_teacher_ratio']]

    # Define transformations for columns
    # Transformations are O(N * D) for a data set with N rows and D columns
    preprocessor = ColumnTransformer(
        transformers=[
            # Min-max normalization for numerical columns
            ('num', MinMaxScaler(),
             make_column_selector(dtype_include=['number'])),
            # One-hot encoding for categorical columns
            ('cat',
             OneHotEncoder(handle_unknown='ignore', sparse_output=False),
             make_column_selector(dtype_include=[
                 'object', 'category', 'string']))
        ],
        remainder='drop'
    ).set_output(transform="pandas")  # format output as DataFrame

    features_transformed_df = preprocessor.fit_transform(features_df)

    # Impute missing values
    imputer = KNNImputer(n_neighbors=k+1).set_output(transform='pandas')
    features_imputed_df = imputer.fit_transform(features_transformed_df)

    # Fit unsupervized K-Nearest Neighbors model
    # Training the model has time complexity O(D * NlogN) for a data set with
    # N rows and D columns
    knn = NearestNeighbors(n_neighbors=k+1,
                           metric='euclidean').fit(features_imputed_df)

    # Extract data on nodes and neighbors
    # Querying the model has time complexity O(N * D) in the worst case for a
    # data set wtih N rows and D columns
    distances, indices = knn.kneighbors(features_imputed_df)

    return distances, indices
