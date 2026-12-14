import os


def create_account(display_name: str) -> dict[str, str]:
    """Return a fictional account payload for a documentation fixture."""
    return {
        "id": "acct_example",
        "display_name": display_name,
        "region": os.environ.get("ACCOUNT_REGION", "local"),
    }
