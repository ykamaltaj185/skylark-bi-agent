import pandas as pd

from analytics.column_mapper import (
    DEALS_COLUMN_MAP,
    WORK_ORDERS_COLUMN_MAP
)


def clean_value(value):

    if value is None:
        return None

    value = str(value).strip()

    if value.lower() in [
        "",
        "none",
        "null",
        "nan",
        "n/a",
        "na"
    ]:
        return None

    return value


def monday_items_to_dataframe(
    items,
    column_map
):
    """
    Convert Monday.com API response
    into a clean DataFrame with
    business-friendly column names.
    """

    reverse_map = {
        monday_id: standard_name
        for standard_name, monday_id
        in column_map.items()
    }

    records = []

    for item in items:

        record = {
            "item_id": item.get("id"),
            "item_name": item.get("name")
        }

        for column in item.get(
            "column_values",
            []
        ):

            monday_column_id = column.get(
                "id"
            )

            value = clean_value(
                column.get("text")
            )

            standard_name = reverse_map.get(
                monday_column_id,
                monday_column_id
            )

            record[
                standard_name
            ] = value

        records.append(record)

    return pd.DataFrame(records)


def convert_numeric_columns(
    df,
    columns
):

    for column in columns:

        if column in df.columns:

            df[column] = pd.to_numeric(
                df[column],
                errors="coerce"
            )

    return df


def convert_date_columns(
    df,
    columns
):

    for column in columns:

        if column in df.columns:

            df[column] = pd.to_datetime(
                df[column],
                errors="coerce"
            )

    return df


def normalize_text_columns(
    df,
    columns
):

    for column in columns:

        if column in df.columns:

            df[column] = (
                df[column]
                .astype("string")
                .str.strip()
            )

    return df


def prepare_deals(items):

    df = monday_items_to_dataframe(
        items,
        DEALS_COLUMN_MAP
    )

    # Numeric fields
    df = convert_numeric_columns(
        df,
        [
            "deal_value",
            "closure_probability"
        ]
    )

    # Dates
    df = convert_date_columns(
        df,
        [
            "close_date",
            "tentative_close_date",
            "created_date"
        ]
    )

    # Text normalization
    df = normalize_text_columns(
        df,
        [
            "sector",
            "deal_status",
            "deal_stage",
            "product_deal"
        ]
    )

    return df


def prepare_work_orders(items):

    df = monday_items_to_dataframe(
        items,
        WORK_ORDERS_COLUMN_MAP
    )

    # Numeric fields
    df = convert_numeric_columns(
        df,
        [
            "amount_excl_gst",
            "amount_incl_gst",
            "billed_value_excl_gst",
            "billed_value_incl_gst",
            "collected_amount",
            "amount_to_be_billed_excl_gst",
            "amount_to_be_billed_incl_gst",
            "amount_receivable"
        ]
    )

    # Dates
    df = convert_date_columns(
        df,
        [
            "data_delivery_date",
            "po_date",
            "probable_start_date",
            "probable_end_date",
            "last_invoice_date",
            "collection_date"
        ]
    )

    # Text normalization
    df = normalize_text_columns(
        df,
        [
            "sector",
            "execution_status",
            "wo_status",
            "billing_status",
            "invoice_status"
        ]
    )

    return df