
from collections.abc import Callable

Approver = Callable[[str], bool]


def cli_approver(description: str) -> bool:
    """Ask the user for explicit approval in the terminal."""

    print("\n" + "=" * 50)
    print("APPROVAL REQUIRED")
    print("=" * 50)
    print(description)

    answer = input("Approve this operation? (y/N): ").strip().lower()

    return answer == "y"


def auto_approve(_: str) -> bool:
    """Automatically approve operations in controlled tests."""

    return True


def auto_deny(_: str) -> bool:
    """Automatically deny operations in controlled tests."""

    return False


def request_approval(
    description: str,
    approver: Approver | None = None,
) -> bool:
    """Request approval before executing a side-effect operation."""

    approval_function = approver or cli_approver

    try:
        return approval_function(description) is True
    except (KeyboardInterrupt, SystemExit):
        raise
    except Exception:  # noqa: BLE001
        return False
