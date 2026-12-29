from django.core.management.base import CommandError
from django.db import connection

from myapp.models import DailyErrorReport, WorkerError

from ._base import BaseWorkerCommand


class Command(BaseWorkerCommand):
    """Count one day's worker errors per iteration."""

    NAME = "error_report_worker"
    help = "Fill pending daily error reports using SKIP LOCKED."

    def run(self) -> None:
        """Skip reports locked by other workers until the next pass."""
        if not connection.features.has_select_for_update_skip_locked:
            msg = "This example needs SELECT FOR UPDATE SKIP LOCKED."
            raise CommandError(msg)

        # BaseWorkerCommand holds the transaction through the result write.
        report = (
            DailyErrorReport.objects.filter(error_count__isnull=True)
            .select_for_update(skip_locked=True)
            .order_by("day")
            .first()
        )
        if report is not None:
            report.error_count = WorkerError.objects.filter(created_at__date=report.day).count()
            report.save(update_fields=["error_count"])
