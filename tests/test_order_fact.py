
"""
Independent data contract tests for the exported order fact table.

Validates the structure, completeness and business rules of the
analytical dataset consumed by the notebook and dashboard.

Run: python -m pytest tests/ -v
"""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest


# --- Project Configuration ---

ROOT = Path(__file__).resolve().parents[1]
FACT = ROOT / "data" / "order_fact.parquet"
RAW = ROOT / "data" / "raw"


# --- Test Fixtures ---

@pytest.fixture(scope="module")
def fact():
    return pd.read_parquet(FACT)


@pytest.fixture(scope="module")
def raw_orders():
    return pd.read_csv(RAW / "orders.csv")


# --- Dataset Integrity ---

def test_fact_table_exists():
    assert FACT.is_file(), "Order fact table has not been exported"

    df_fact = pd.read_parquet(FACT)

    assert not df_fact.empty, "Order fact table is empty"


def test_order_ids_unique(fact):
    assert fact["order_id"].notna().all()
    assert fact["order_id"].is_unique


def test_all_source_orders_retained(fact, raw_orders):
    # Arrange
    expected_order_ids = set(raw_orders["order_id"])

    # Act
    actual_order_ids = set(fact["order_id"])

    # Assert
    assert actual_order_ids == expected_order_ids
    assert len(fact) == len(expected_order_ids)


def test_required_columns_present(fact):
    # Arrange
    required_columns = {
        "order_id",
        "customer_id",
        "order_status",
        "items_value",
        "freight",
        "order_value",
        "n_lines",
        "main_category",
        "region",
        "channel",
        "fulfillment",
        "approval_hours",
        "delivery_days",
        "promised_days",
        "is_late",
        "payment_type",
        "review_score",
        "order_rank",
        "is_sale",
        "is_value_eligible",
        "has_valid_items",
        "has_payment",
        "delivery_timestamp_invalid",
    }

    # Act
    missing_columns = required_columns - set(fact.columns)

    # Assert
    assert not missing_columns, (
        f"Missing required columns: {missing_columns}"
    )


# --- Financial Business Rules ---

def test_financial_eligibility(fact):
    # Arrange
    expected_sales = ~fact["order_status"].isin(
        ["canceled", "unavailable"]
    )

    expected_eligibility = (
        expected_sales & fact["has_valid_items"]
    )

    # Assert
    assert fact["is_sale"].notna().all()
    assert fact["is_value_eligible"].notna().all()

    assert fact["is_sale"].eq(expected_sales).all()
    assert fact["is_value_eligible"].eq(
        expected_eligibility
    ).all()

    assert fact.loc[
        fact["is_value_eligible"], "order_value"
    ].notna().all()


def test_order_value_reconciliation(fact):
    # Arrange
    df_valid = fact.loc[fact["has_valid_items"]]

    expected_values = (
        df_valid["items_value"] + df_valid["freight"]
    )

    # Assert
    np.testing.assert_allclose(
        df_valid["order_value"],
        expected_values,
        rtol=0,
        atol=0.01,
        equal_nan=False
    )


# --- Operational Business Rules ---

def test_invalid_delivery_timestamps(fact):
    df_invalid = fact.loc[
        fact["delivery_timestamp_invalid"]
    ]

    assert df_invalid["delivery_days"].isna().all()
    assert df_invalid["is_late"].isna().all()


# --- Customer and Payment Rules ---

def test_review_scores_valid(fact):
    known_scores = fact["review_score"].dropna()

    assert known_scores.isin([1, 2, 3, 4, 5]).all()


def test_payment_availability_consistent(fact):
    expected_has_payment = fact["payment_type"].notna()

    assert fact["has_payment"].notna().all()
    assert fact["has_payment"].eq(
        expected_has_payment
    ).all()
