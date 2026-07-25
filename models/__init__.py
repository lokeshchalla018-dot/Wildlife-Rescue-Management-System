"""
models package
---------------
Re-exports the model classes so other modules can simply do:

    from models import RescueRequest, Admin

instead of the longer `from models.models import RescueRequest`.
"""

from models.models import RescueRequest, Admin, STATUS_CHOICES, PRIORITY_CHOICES, CONDITION_CHOICES

__all__ = ["RescueRequest", "Admin", "STATUS_CHOICES", "PRIORITY_CHOICES", "CONDITION_CHOICES"]
