"""
forms package
-------------
Re-exports all WTForms form classes for convenient importing elsewhere in
the application, e.g. `from forms import RescueReportForm`.
"""

from forms.forms import (
    RescueReportForm,
    AdminLoginForm,
    UpdateStatusForm,
    UpdatePriorityForm,
    SearchForm,
)

__all__ = [
    "RescueReportForm",
    "AdminLoginForm",
    "UpdateStatusForm",
    "UpdatePriorityForm",
    "SearchForm",
]
