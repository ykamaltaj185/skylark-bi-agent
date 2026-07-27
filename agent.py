import os
import re
import pandas as pd
from datetime import datetime

from dotenv import load_dotenv
from google import genai

# ============================================================
# LOAD ENVIRONMENT VARIABLES
# ============================================================

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    raise ValueError(
        "GEMINI_API_KEY not found. "
        "Please add GEMINI_API_KEY=your_key to the .env file."
    )

# ============================================================
# GEMINI CLIENT
# ============================================================

client = genai.Client(
    api_key=GEMINI_API_KEY
)



















































import pandas as pd
from datetime import datetime

from monday_client import (
    fetch_board_items,
    DEALS_BOARD_ID,
    WORK_ORDERS_BOARD_ID
)

from analytics.data_processor import (
    prepare_deals,
    prepare_work_orders
)


# ============================================================
# LOAD DATA FROM MONDAY.COM
# ============================================================

def load_business_data():

    print("\nFetching latest data from Monday.com...")

    deals_raw = fetch_board_items(
        DEALS_BOARD_ID
    )

    work_orders_raw = fetch_board_items(
        WORK_ORDERS_BOARD_ID
    )

    deals = prepare_deals(
        deals_raw
    )

    work_orders = prepare_work_orders(
        work_orders_raw
    )

    return deals, work_orders


# ============================================================
# QUERY UNDERSTANDING
# ============================================================

def understand_query(question):

    q = question.lower().strip()

    plan = {
        "data_source": None,
        "metric": None,
        "sector": None,
        "time_period": None,
        "needs_clarification": False
    }

    # --------------------------------------------------------
    # SECTOR DETECTION
    # --------------------------------------------------------

    sectors = [
        "mining",
        "powerline",
        "energy",
        "infrastructure",
        "renewable",
        "oil",
        "gas"
    ]

    for sector in sectors:

        if sector in q:

            plan["sector"] = sector.title()

            break

    # --------------------------------------------------------
    # LEADERSHIP UPDATE
    # CHECK THIS FIRST
    # --------------------------------------------------------

    if any(
        phrase in q
        for phrase in [
            "leadership update",
            "leadership report",
            "management update",
            "business update",
            "executive update",
            "executive summary"
        ]
    ):

        plan["data_source"] = "both"

        plan["metric"] = "leadership_update"

        return plan

    # --------------------------------------------------------
    # PIPELINE
    # --------------------------------------------------------

    if any(
        word in q
        for word in [
            "pipeline",
            "deal",
            "deals",
            "opportunity",
            "opportunities",
            "sales pipeline"
        ]
    ):

        plan["data_source"] = "deals"

        plan["metric"] = "pipeline"

    # --------------------------------------------------------
    # BILLING
    # --------------------------------------------------------

    elif any(
        word in q
        for word in [
            "billing",
            "billed",
            "invoice",
            "invoiced"
        ]
    ):

        plan["data_source"] = "work_orders"

        plan["metric"] = "billing"

    # --------------------------------------------------------
    # COLLECTIONS
    # --------------------------------------------------------

    elif any(
        word in q
        for word in [
            "collection",
            "collections",
            "collected",
            "cash"
        ]
    ):

        plan["data_source"] = "work_orders"

        plan["metric"] = "collections"

    # --------------------------------------------------------
    # RECEIVABLES
    # --------------------------------------------------------

    elif any(
        word in q
        for word in [
            "receivable",
            "receivables",
            "outstanding",
            "amount due",
            "due amount"
        ]
    ):

        plan["data_source"] = "work_orders"

        plan["metric"] = "receivables"

    # --------------------------------------------------------
    # WORK ORDERS / OPERATIONS
    # --------------------------------------------------------

    elif any(
        word in q
        for word in [
            "execution",
            "project",
            "projects",
            "work order",
            "work orders",
            "operational",
            "operations"
        ]
    ):

        plan["data_source"] = "work_orders"

        plan["metric"] = "execution"

    # --------------------------------------------------------
    # OVERALL BUSINESS
    # --------------------------------------------------------

    elif any(
        word in q
        for word in [
            "business",
            "overall",
            "performance",
            "company"
        ]
    ):

        plan["data_source"] = "both"

        plan["metric"] = "leadership_update"

    # --------------------------------------------------------
    # CLARIFICATION
    # --------------------------------------------------------

    else:

        plan["needs_clarification"] = True

    # --------------------------------------------------------
    # TIME PERIOD
    # --------------------------------------------------------

    if "this quarter" in q:

        plan["time_period"] = "current_quarter"

    elif "current quarter" in q:

        plan["time_period"] = "current_quarter"

    elif "this month" in q:

        plan["time_period"] = "current_month"

    elif "current month" in q:

        plan["time_period"] = "current_month"

    elif "this year" in q:

        plan["time_period"] = "current_year"

    elif "current year" in q:

        plan["time_period"] = "current_year"

    return plan


# ============================================================
# FILTER SECTOR
# ============================================================

def filter_by_sector(
    df,
    sector
):

    if (
        sector is None
        or "sector" not in df.columns
    ):

        return df

    sector_series = (
        df["sector"]
        .fillna("")
        .astype(str)
        .str.strip()
        .str.lower()
    )

    mask = sector_series.str.contains(
        sector.lower(),
        na=False
    )

    return df[
        mask
    ].copy()


# ============================================================
# FILTER CURRENT QUARTER
# ============================================================

def filter_current_quarter(
    df,
    date_column
):

    if date_column not in df.columns:

        return df

    today = pd.Timestamp.today()

    quarter = (
        today.month - 1
    ) // 3 + 1

    start_month = (
        quarter - 1
    ) * 3 + 1

    start_date = pd.Timestamp(
        year=today.year,
        month=start_month,
        day=1
    )

    end_month = start_month + 2

    end_date = (
        pd.Timestamp(
            year=today.year,
            month=end_month,
            day=1
        )
        + pd.offsets.MonthEnd(1)
    )

    dates = pd.to_datetime(
        df[date_column],
        errors="coerce"
    )

    return df[
        (
            dates >= start_date
        )
        &
        (
            dates <= end_date
        )
    ].copy()


# ============================================================
# FILTER CURRENT MONTH
# ============================================================

def filter_current_month(
    df,
    date_column
):

    if date_column not in df.columns:

        return df

    today = pd.Timestamp.today()

    start_date = pd.Timestamp(
        year=today.year,
        month=today.month,
        day=1
    )

    end_date = (
        start_date
        + pd.offsets.MonthEnd(1)
    )

    dates = pd.to_datetime(
        df[date_column],
        errors="coerce"
    )

    return df[
        (
            dates >= start_date
        )
        &
        (
            dates <= end_date
        )
    ].copy()


# ============================================================
# FILTER CURRENT YEAR
# ============================================================

def filter_current_year(
    df,
    date_column
):

    if date_column not in df.columns:

        return df

    today = pd.Timestamp.today()

    start_date = pd.Timestamp(
        year=today.year,
        month=1,
        day=1
    )

    end_date = pd.Timestamp(
        year=today.year,
        month=12,
        day=31
    )

    dates = pd.to_datetime(
        df[date_column],
        errors="coerce"
    )

    return df[
        (
            dates >= start_date
        )
        &
        (
            dates <= end_date
        )
    ].copy()


# ============================================================
# DATA QUALITY
# ============================================================

def data_quality_report(
    deals,
    work_orders
):

    issues = []

    # --------------------------------------------------------
    # EMPTY DATA
    # --------------------------------------------------------

    if len(deals) == 0:

        issues.append(
            "No deal records were available."
        )

    if len(work_orders) == 0:

        issues.append(
            "No work order records were available."
        )

    # --------------------------------------------------------
    # DEAL VALUES
    # --------------------------------------------------------

    if "deal_value" in deals.columns:

        missing = int(
            deals[
                "deal_value"
            ]
            .isna()
            .sum()
        )

        if missing > 0:

            issues.append(
                f"{missing} deal records have missing deal values."
            )

    # --------------------------------------------------------
    # SECTOR
    # --------------------------------------------------------

    if "sector" in deals.columns:

        missing = int(
            deals[
                "sector"
            ]
            .isna()
            .sum()
        )

        if missing > 0:

            issues.append(
                f"{missing} deal records have no sector."
            )

    # --------------------------------------------------------
    # DEAL STATUS
    # --------------------------------------------------------

    if "deal_status" in deals.columns:

        missing = int(
            deals[
                "deal_status"
            ]
            .isna()
            .sum()
        )

        if missing > 0:

            issues.append(
                f"{missing} deal records have no deal status."
            )

    # --------------------------------------------------------
    # RECEIVABLES
    # --------------------------------------------------------

    if "amount_receivable" in work_orders.columns:

        missing = int(
            work_orders[
                "amount_receivable"
            ]
            .isna()
            .sum()
        )

        if missing > 0:

            issues.append(
                f"{missing} work orders have missing receivable values."
            )

    return issues


# ============================================================
# PIPELINE ANALYSIS
# ============================================================

def analyze_pipeline(
    deals,
    sector=None,
    current_quarter=False,
    current_month=False,
    current_year=False
):

    df = deals.copy()

    # --------------------------------------------------------
    # SECTOR FILTER
    # --------------------------------------------------------

    if sector:

        df = filter_by_sector(
            df,
            sector
        )

    # --------------------------------------------------------
    # DATE FILTER
    # --------------------------------------------------------

    if current_quarter:

        df = filter_current_quarter(
            df,
            "close_date"
        )

    elif current_month:

        df = filter_current_month(
            df,
            "close_date"
        )

    elif current_year:

        df = filter_current_year(
            df,
            "close_date"
        )

    # --------------------------------------------------------
    # TOTAL PIPELINE
    # --------------------------------------------------------

    total_value = 0

    if "deal_value" in df.columns:

        total_value = (
            pd.to_numeric(
                df["deal_value"],
                errors="coerce"
            )
            .fillna(0)
            .sum()
        )

    deal_count = len(df)

    # --------------------------------------------------------
    # OPEN PIPELINE
    # --------------------------------------------------------

    open_pipeline = 0

    open_deal_count = 0

    if "deal_status" in df.columns:

        status = (
            df["deal_status"]
            .fillna("")
            .astype(str)
            .str.strip()
            .str.lower()
        )

        open_mask = (
            status == "open"
        )

        open_deal_count = int(
            open_mask.sum()
        )

        if "deal_value" in df.columns:

            open_pipeline = (
                pd.to_numeric(
                    df.loc[
                        open_mask,
                        "deal_value"
                    ],
                    errors="coerce"
                )
                .fillna(0)
                .sum()
            )

    # --------------------------------------------------------
    # WEIGHTED PIPELINE
    # --------------------------------------------------------

    weighted_pipeline = None

    if (
        "deal_value" in df.columns
        and "closure_probability" in df.columns
    ):

        probability_map = {
            "high": 0.75,
            "medium": 0.50,
            "low": 0.25
        }

        raw_probability = (
            df[
                "closure_probability"
            ]
            .astype("string")
            .str.strip()
            .str.lower()
        )

        probabilities = pd.to_numeric(
            raw_probability,
            errors="coerce"
        )

        probabilities = probabilities.fillna(
            raw_probability.map(
                probability_map
            )
        )

        probabilities = probabilities.apply(
            lambda x:
                x / 100
                if pd.notna(x) and x > 1
                else x
        )

        weighted_pipeline = (
            pd.to_numeric(
                df[
                    "deal_value"
                ],
                errors="coerce"
            )
            .fillna(0)
            *
            probabilities.fillna(0)
        ).sum()

    # --------------------------------------------------------
    # DEAL STATUS
    # --------------------------------------------------------

    status_distribution = {}

    if "deal_status" in df.columns:

        status_distribution = (
            df[
                "deal_status"
            ]
            .fillna("Unknown")
            .value_counts()
            .to_dict()
        )

    # --------------------------------------------------------
    # DEAL STAGE
    # --------------------------------------------------------

    stage_distribution = {}

    if "deal_stage" in df.columns:

        stage_distribution = (
            df[
                "deal_stage"
            ]
            .fillna("Unknown")
            .value_counts()
            .to_dict()
        )

    # --------------------------------------------------------
    # TOP OPPORTUNITIES
    # --------------------------------------------------------

    top_deals = []

    if (
        "deal_value" in df.columns
        and len(df) > 0
    ):

        temp = df.copy()

        temp["deal_value"] = pd.to_numeric(
            temp["deal_value"],
            errors="coerce"
        )

        top = (
            temp
            .dropna(
                subset=[
                    "deal_value"
                ]
            )
            .sort_values(
                "deal_value",
                ascending=False
            )
            .head(5)
        )

        for _, row in top.iterrows():

            top_deals.append(
                {
                    "name": row.get(
                        "item_name",
                        "Unknown"
                    ),
                    "value": row.get(
                        "deal_value",
                        0
                    ),
                    "stage": row.get(
                        "deal_stage",
                        "Unknown"
                    ),
                    "status": row.get(
                        "deal_status",
                        "Unknown"
                    )
                }
            )

    return {
        "deal_count":
            deal_count,

        "total_pipeline":
            float(
                total_value
            ),

        "open_pipeline":
            float(
                open_pipeline
            ),

        "open_deal_count":
            open_deal_count,

        "weighted_pipeline":
            (
                float(
                    weighted_pipeline
                )
                if weighted_pipeline is not None
                else None
            ),

        "status_distribution":
            status_distribution,

        "stage_distribution":
            stage_distribution,

        "top_deals":
            top_deals
    }


# ============================================================
# WORK ORDER ANALYSIS
# ============================================================

def analyze_work_orders(
    work_orders,
    sector=None
):

    df = work_orders.copy()

    # --------------------------------------------------------
    # SECTOR FILTER
    # --------------------------------------------------------

    if sector:

        df = filter_by_sector(
            df,
            sector
        )

    billed = 0

    collected = 0

    receivable = 0

    # --------------------------------------------------------
    # BILLED
    # --------------------------------------------------------

    if "billed_value_incl_gst" in df.columns:

        billed = (
            pd.to_numeric(
                df[
                    "billed_value_incl_gst"
                ],
                errors="coerce"
            )
            .fillna(0)
            .sum()
        )

    # --------------------------------------------------------
    # COLLECTED
    # --------------------------------------------------------

    if "collected_amount" in df.columns:

        collected = (
            pd.to_numeric(
                df[
                    "collected_amount"
                ],
                errors="coerce"
            )
            .fillna(0)
            .sum()
        )

    # --------------------------------------------------------
    # RECEIVABLE
    # --------------------------------------------------------

    if "amount_receivable" in df.columns:

        receivable = (
            pd.to_numeric(
                df[
                    "amount_receivable"
                ],
                errors="coerce"
            )
            .fillna(0)
            .sum()
        )

    # --------------------------------------------------------
    # EXECUTION
    # --------------------------------------------------------

    execution = {}

    if "execution_status" in df.columns:

        execution = (
            df[
                "execution_status"
            ]
            .fillna("Unknown")
            .value_counts()
            .to_dict()
        )

    # --------------------------------------------------------
    # COLLECTION RATE
    # --------------------------------------------------------

    collection_rate = None

    if billed > 0:

        collection_rate = (
            collected
            / billed
        ) * 100

    return {

        "work_order_count":
            len(df),

        "billed":
            float(
                billed
            ),

        "collected":
            float(
                collected
            ),

        "receivable":
            float(
                receivable
            ),

        "collection_rate":
            collection_rate,

        "execution_status":
            execution
    }


# ============================================================
# FORMAT MONEY
# ============================================================

def format_money(
    value
):

    if value is None:

        return "N/A"

    value = float(
        value
    )

    if value >= 10000000:

        return (
            f"₹{value / 10000000:.2f} Cr"
        )

    if value >= 100000:

        return (
            f"₹{value / 100000:.2f} L"
        )

    return (
        f"₹{value:,.0f}"
    )


# ============================================================
# PIPELINE RESPONSE
# ============================================================

def pipeline_response(
    result,
    sector=None,
    time_period=None
):

    scope = (
        f" for the {sector} sector"
        if sector
        else ""
    )

    period = ""

    if time_period == "current_quarter":

        period = " — Current Quarter"

    elif time_period == "current_month":

        period = " — Current Month"

    elif time_period == "current_year":

        period = " — Current Year"

    response = []

    response.append(
        f"### Pipeline Overview{scope}{period}"
    )

    response.append("")

    response.append(
        f"- **Total pipeline:** "
        f"{format_money(result['total_pipeline'])}"
    )

    response.append(
        f"- **Number of deals:** "
        f"{result['deal_count']}"
    )

    response.append(
        f"- **Open pipeline:** "
        f"{format_money(result['open_pipeline'])} "
        f"across {result['open_deal_count']} active deals"
    )

    if result[
        "weighted_pipeline"
    ] is not None:

        response.append(
            f"- **Weighted pipeline:** "
            f"{format_money(result['weighted_pipeline'])}"
        )

    response.append("")

    response.append(
        "### Key Insights"
    )

    if result[
        "status_distribution"
    ]:

        response.append(
            f"- **Deal status distribution:** "
            f"{result['status_distribution']}"
        )

    if result[
        "stage_distribution"
    ]:

        response.append(
            f"- **Current deal stages:** "
            f"{result['stage_distribution']}"
        )

    if result[
        "top_deals"
    ]:

        response.append(
            "\n**Top opportunities by value:**"
        )

        for deal in result[
            "top_deals"
        ]:

            response.append(
                f"- {deal['name']}: "
                f"{format_money(deal['value'])} "
                f"— Stage: {deal['stage']} "
                f"— Status: {deal['status']}"
            )

    # --------------------------------------------------------
    # BUSINESS INTERPRETATION
    # --------------------------------------------------------

    response.append("")

    response.append(
        "### Business Interpretation"
    )

    if result[
        "total_pipeline"
    ] > 0:

        open_percentage = (
            result[
                "open_pipeline"
            ]
            /
            result[
                "total_pipeline"
            ]
        ) * 100

        response.append(
            f"- Approximately **{open_percentage:.1f}%** "
            f"of total deal value is currently in active/open status."
        )

    if (
        result[
            "weighted_pipeline"
        ] is not None
        and result[
            "open_pipeline"
        ] > 0
    ):

        weighted_percentage = (
            result[
                "weighted_pipeline"
            ]
            /
            result[
                "open_pipeline"
            ]
        ) * 100

        response.append(
            f"- The weighted pipeline represents approximately "
            f"**{weighted_percentage:.1f}%** of the open pipeline value."
        )

    return "\n".join(
        response
    )


# ============================================================
# WORK ORDER RESPONSE
# ============================================================

def work_order_response(
    result,
    metric,
    sector=None
):

    scope = (
        f" for the {sector} sector"
        if sector
        else ""
    )

    response = []

    response.append(
        f"### Operational & Financial Overview{scope}"
    )

    response.append("")

    response.append(
        f"- **Work orders:** "
        f"{result['work_order_count']}"
    )

    response.append(
        f"- **Billed:** "
        f"{format_money(result['billed'])}"
    )

    response.append(
        f"- **Collected:** "
        f"{format_money(result['collected'])}"
    )

    response.append(
        f"- **Receivables:** "
        f"{format_money(result['receivable'])}"
    )

    if result[
        "collection_rate"
    ] is not None:

        response.append(
            f"- **Collection rate:** "
            f"{result['collection_rate']:.1f}% "
            f"of billed value has been collected."
        )

    response.append("")

    response.append(
        "### Key Insights"
    )

    if result[
        "execution_status"
    ]:

        response.append(
            f"- **Execution status:** "
            f"{result['execution_status']}"
        )

    if result[
        "receivable"
    ] > 0:

        response.append(
            "- **Cash-flow priority:** "
            "Outstanding receivables should be monitored "
            "and collection priorities reviewed."
        )

    return "\n".join(
        response
    )


# ============================================================
# LEADERSHIP UPDATE
# ============================================================

def leadership_update(
    deals,
    work_orders
):

    pipeline = analyze_pipeline(
        deals
    )

    operations = analyze_work_orders(
        work_orders
    )

    response = []

    response.append(
        "# Leadership Business Update"
    )

    response.append("")

    # --------------------------------------------------------
    # EXECUTIVE SUMMARY
    # --------------------------------------------------------

    response.append(
        "## Executive Summary"
    )

    response.append(
        f"- Pipeline stands at "
        f"**{format_money(pipeline['total_pipeline'])}** "
        f"across **{pipeline['deal_count']} deals**."
    )

    response.append(
        f"- Active/open pipeline is "
        f"**{format_money(pipeline['open_pipeline'])}** "
        f"across **{pipeline['open_deal_count']} deals**."
    )

    response.append(
        f"- Work order execution covers "
        f"**{operations['work_order_count']} projects**."
    )

    response.append("")

    # --------------------------------------------------------
    # PIPELINE
    # --------------------------------------------------------

    response.append(
        "## Pipeline"
    )

    response.append(
        f"- Total pipeline: "
        f"{format_money(pipeline['total_pipeline'])}"
    )

    response.append(
        f"- Open pipeline: "
        f"{format_money(pipeline['open_pipeline'])}"
    )

    response.append(
        f"- Active deals: "
        f"{pipeline['open_deal_count']}"
    )

    if pipeline[
        "weighted_pipeline"
    ] is not None:

        response.append(
            f"- Weighted pipeline: "
            f"{format_money(pipeline['weighted_pipeline'])}"
        )

    if pipeline[
        "status_distribution"
    ]:

        response.append(
            f"- Deal status distribution: "
            f"{pipeline['status_distribution']}"
        )

    response.append("")

    # --------------------------------------------------------
    # CASH
    # --------------------------------------------------------

    response.append(
        "## Cash / Collections"
    )

    response.append(
        f"- Billed: "
        f"{format_money(operations['billed'])}"
    )

    response.append(
        f"- Collected: "
        f"{format_money(operations['collected'])}"
    )

    response.append(
        f"- Receivables: "
        f"{format_money(operations['receivable'])}"
    )

    if operations[
        "collection_rate"
    ] is not None:

        response.append(
            f"- Collection rate: "
            f"{operations['collection_rate']:.1f}%"
        )

    response.append("")

    # --------------------------------------------------------
    # OPERATIONS
    # --------------------------------------------------------

    response.append(
        "## Operations"
    )

    if operations[
        "execution_status"
    ]:

        response.append(
            f"- Execution status: "
            f"{operations['execution_status']}"
        )

    response.append("")

    # --------------------------------------------------------
    # RECOMMENDED ACTIONS
    # --------------------------------------------------------

    response.append(
        "## Recommended Actions"
    )

    response.append(
        "- Prioritize high-value active opportunities "
        "and review their next sales actions."
    )

    response.append(
        "- Review outstanding receivables "
        "and define collection priorities."
    )

    response.append(
        "- Investigate deals with missing values, "
        "missing sectors, or incomplete records."
    )

    response.append(
        "- Review stalled or lost opportunities separately "
        "to identify pipeline leakage."
    )

    return "\n".join(
        response
    )


# ============================================================
# MAIN AGENT
# ============================================================

def ask_agent(
    user_question
):

    print(
        "\n"
        + "=" * 60
    )

    print(
        "BUSINESS INTELLIGENCE AGENT"
    )

    print(
        "=" * 60
    )

    # --------------------------------------------------------
    # UNDERSTAND QUERY
    # --------------------------------------------------------

    plan = understand_query(
        user_question
    )

    if plan[
        "needs_clarification"
    ]:

        return (
            "I couldn't determine what business information "
            "you're asking for.\n\n"
            "You can ask me about:\n"
            "- Sales pipeline\n"
            "- Sector pipeline, e.g. Mining or Energy\n"
            "- Pipeline this quarter\n"
            "- Billing\n"
            "- Collections\n"
            "- Receivables\n"
            "- Work order execution\n"
            "- Leadership updates"
        )

    # --------------------------------------------------------
    # FETCH LIVE DATA
    # --------------------------------------------------------

    deals, work_orders = (
        load_business_data()
    )

    # --------------------------------------------------------
    # DATA QUALITY
    # --------------------------------------------------------

    issues = data_quality_report(
        deals,
        work_orders
    )

    # --------------------------------------------------------
    # PIPELINE
    # --------------------------------------------------------

    if plan[
        "metric"
    ] == "pipeline":

        result = analyze_pipeline(

            deals,

            sector=plan[
                "sector"
            ],

            current_quarter=(
                plan[
                    "time_period"
                ]
                == "current_quarter"
            ),

            current_month=(
                plan[
                    "time_period"
                ]
                == "current_month"
            ),

            current_year=(
                plan[
                    "time_period"
                ]
                == "current_year"
            )
        )

        answer = pipeline_response(

            result,

            plan[
                "sector"
            ],

            plan[
                "time_period"
            ]
        )

    # --------------------------------------------------------
    # WORK ORDERS
    # --------------------------------------------------------

    elif plan[
        "data_source"
    ] == "work_orders":

        result = analyze_work_orders(

            work_orders,

            plan[
                "sector"
            ]
        )

        answer = work_order_response(

            result,

            plan[
                "metric"
            ],

            plan[
                "sector"
            ]
        )

    # --------------------------------------------------------
    # LEADERSHIP
    # --------------------------------------------------------

    elif plan[
        "metric"
    ] == "leadership_update":

        answer = leadership_update(

            deals,

            work_orders
        )

    else:

        answer = (
            "I understand the question, "
            "but I need more information "
            "to calculate the requested metric."
        )

    # --------------------------------------------------------
    # DATA QUALITY CAVEAT
    # --------------------------------------------------------

    if issues:

        answer += (
            "\n\n### Data Quality Notes\n"
        )

        for issue in issues:

            answer += (
                f"- {issue}\n"
            )

    return answer