import os
import requests
from dotenv import load_dotenv


# ============================================================
# LOAD ENVIRONMENT VARIABLES
# ============================================================

load_dotenv()

MONDAY_API_TOKEN = os.getenv(
    "MONDAY_API_TOKEN"
)

DEALS_BOARD_ID = os.getenv(
    "DEALS_BOARD_ID"
)

WORK_ORDERS_BOARD_ID = os.getenv(
    "WORK_ORDERS_BOARD_ID"
)

MONDAY_API_URL = (
    "https://api.monday.com/v2"
)


# ============================================================
# VALIDATE CONFIGURATION
# ============================================================

if not MONDAY_API_TOKEN:
    raise ValueError(
        "MONDAY_API_TOKEN is missing. "
        "Check your .env file."
    )

if not DEALS_BOARD_ID:
    raise ValueError(
        "DEALS_BOARD_ID is missing. "
        "Check your .env file."
    )

if not WORK_ORDERS_BOARD_ID:
    raise ValueError(
        "WORK_ORDERS_BOARD_ID is missing. "
        "Check your .env file."
    )


# Convert board IDs to integers
DEALS_BOARD_ID = int(
    DEALS_BOARD_ID
)

WORK_ORDERS_BOARD_ID = int(
    WORK_ORDERS_BOARD_ID
)


# ============================================================
# FETCH ALL ITEMS FROM MONDAY.COM
# ============================================================

def fetch_board_items(
    board_id
):
    """
    Fetch all items from a Monday.com board.
    """

    query = """
    query ($board_id: ID!, $cursor: String) {
        boards(ids: [$board_id]) {
            items_page(
                limit: 500,
                cursor: $cursor
            ) {
                cursor
                items {
                    id
                    name
                    column_values {
                        id
                        text
                        value
                    }
                }
            }
        }
    }
    """

    headers = {
        "Authorization":
            MONDAY_API_TOKEN,

        "Content-Type":
            "application/json"
    }

    variables = {
        "board_id":
            str(board_id),

        "cursor":
            None
    }

    all_items = []

    while True:

        try:

            response = requests.post(
                MONDAY_API_URL,
                json={
                    "query":
                        query,

                    "variables":
                        variables
                },
                headers=headers,
                timeout=30
            )

        except requests.RequestException as e:

            raise Exception(
                "Could not connect to Monday.com API.\n"
                f"Error: {e}"
            )

        # ----------------------------------------------------
        # HTTP ERROR
        # ----------------------------------------------------

        if response.status_code != 200:

            raise Exception(
                f"Monday API Error: "
                f"{response.status_code}\n"
                f"{response.text}"
            )

        # ----------------------------------------------------
        # PARSE RESPONSE
        # ----------------------------------------------------

        try:

            result = response.json()

        except ValueError:

            raise Exception(
                "Monday.com returned an invalid response."
            )

        # ----------------------------------------------------
        # GRAPHQL ERROR
        # ----------------------------------------------------

        if "errors" in result:

            raise Exception(
                "Monday GraphQL Error:\n"
                f"{result['errors']}"
            )

        # ----------------------------------------------------
        # BOARD DATA
        # ----------------------------------------------------

        board_data = (
            result
            .get("data", {})
            .get("boards")
        )

        if not board_data:

            raise Exception(
                f"Board not found or inaccessible: "
                f"{board_id}"
            )

        page = (
            board_data[0]
            .get("items_page")
        )

        if not page:

            raise Exception(
                f"Could not retrieve items "
                f"from board: {board_id}"
            )

        # ----------------------------------------------------
        # ADD ITEMS
        # ----------------------------------------------------

        items = page.get(
            "items",
            []
        )

        all_items.extend(
            items
        )

        # ----------------------------------------------------
        # PAGINATION
        # ----------------------------------------------------

        cursor = page.get(
            "cursor"
        )

        if not cursor:

            break

        variables[
            "cursor"
        ] = cursor

    return all_items


# ============================================================
# PRINT BOARD DATA
# ============================================================

def print_board_data(
    board_name,
    board_id
):

    print(
        "\n"
        + "=" * 60
    )

    print(
        f"FETCHING: {board_name}"
    )

    print(
        "=" * 60
    )

    items = fetch_board_items(
        board_id
    )

    print(
        f"Total items fetched: "
        f"{len(items)}"
    )

    # Print first 5 records only
    for item in items[:5]:

        print(
            "\nItem ID:",
            item["id"]
        )

        print(
            "Item Name:",
            item["name"]
        )

        for column in item[
            "column_values"
        ]:

            print(
                f"{column['id']} = "
                f"{column['text']}"
            )

    return items


# ============================================================
# MAIN TEST
# ============================================================

if __name__ == "__main__":

    print(
        "Connecting to Monday.com..."
    )

    print(
        "\nDeals Board ID:"
    )

    print(
        DEALS_BOARD_ID
    )

    print(
        "\nWork Orders Board ID:"
    )

    print(
        WORK_ORDERS_BOARD_ID
    )

    # --------------------------------------------------------
    # FETCH DEALS
    # --------------------------------------------------------

    deals = print_board_data(
        "Deals",
        DEALS_BOARD_ID
    )

    # --------------------------------------------------------
    # FETCH WORK ORDERS
    # --------------------------------------------------------

    work_orders = print_board_data(
        "Work Orders",
        WORK_ORDERS_BOARD_ID
    )

    # --------------------------------------------------------
    # SUCCESS
    # --------------------------------------------------------

    print(
        "\n"
        + "=" * 60
    )

    print(
        "CONNECTION SUCCESSFUL!"
    )

    print(
        "=" * 60
    )

    print(
        f"\nDeals fetched: "
        f"{len(deals)}"
    )

    print(
        f"Work Orders fetched: "
        f"{len(work_orders)}"
    )