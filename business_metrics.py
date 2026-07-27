import pandas as pd


# ============================================================
# DEAL METRICS
# ============================================================

def calculate_deal_metrics(df):

    metrics = {}

    metrics["total_deals"] = len(df)

    # Deal value
    if "deal_value" in df.columns:

        values = pd.to_numeric(
            df["deal_value"],
            errors="coerce"
        )

        metrics["total_pipeline_value"] = (
            values.sum()
        )

    else:

        metrics[
            "total_pipeline_value"
        ] = None

    # Active deals
    if "deal_status" in df.columns:

        active = df[
            df["deal_status"]
            .astype(str)
            .str.lower()
            .isin([
                "open",
                "active",
                "in progress"
            ])
        ]

        metrics[
            "active_deals"
        ] = len(active)

    else:

        metrics[
            "active_deals"
        ] = None

    # Sector distribution
    if "sector" in df.columns:

        metrics[
            "deals_by_sector"
        ] = (
            df["sector"]
            .value_counts()
            .to_dict()
        )

    return metrics


# ============================================================
# WORK ORDER METRICS
# ============================================================

def calculate_work_order_metrics(df):

    metrics = {}

    metrics[
        "total_work_orders"
    ] = len(df)

    # Billed value
    if "billed_value" in df.columns:

        billed = pd.to_numeric(
            df["billed_value"],
            errors="coerce"
        )

        metrics[
            "total_billed_value"
        ] = billed.sum()

    else:

        metrics[
            "total_billed_value"
        ] = None

    # Collected amount
    if "collected_amount" in df.columns:

        collected = pd.to_numeric(
            df["collected_amount"],
            errors="coerce"
        )

        metrics[
            "total_collected"
        ] = collected.sum()

    else:

        metrics[
            "total_collected"
        ] = None

    # Receivables
    if "amount_receivable" in df.columns:

        receivable = pd.to_numeric(
            df["amount_receivable"],
            errors="coerce"
        )

        metrics[
            "total_receivable"
        ] = receivable.sum()

    else:

        metrics[
            "total_receivable"
        ] = None

    # Sector distribution
    if "sector" in df.columns:

        metrics[
            "work_orders_by_sector"
        ] = (
            df["sector"]
            .value_counts()
            .to_dict()
        )

    return metrics