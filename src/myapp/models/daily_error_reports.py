from django.db import models


class DailyErrorReport(models.Model):
    """Queue one report per day. A null count means the report is pending."""

    day = models.DateField(primary_key=True)
    error_count = models.PositiveBigIntegerField(null=True, editable=False)

    def __str__(self) -> str:
        """Return the report date."""
        return self.day.isoformat()
