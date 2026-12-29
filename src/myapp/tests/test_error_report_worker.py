from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta

from django.core.management.base import CommandError
from django.db import connection, transaction
from django.test import TransactionTestCase, skipIfDBFeature, skipUnlessDBFeature
from django.utils import timezone

from myapp.management.commands.error_report_worker import Command
from myapp.models import DailyErrorReport, WorkerError


class ErrorReportWorkerTests(TransactionTestCase):
    @skipIfDBFeature("has_select_for_update_skip_locked")
    def test_unsupported_database(self):
        with self.assertRaisesMessage(CommandError, "SKIP LOCKED"):
            Command().run()

    @skipUnlessDBFeature("has_select_for_update_skip_locked")
    def test_skip_locked_report_then_retry_after_rollback(self):
        command = Command()
        error = WorkerError.objects.create(worker=command.config, error="Example")
        first = DailyErrorReport.objects.create(day=timezone.localdate(error.created_at))
        second = DailyErrorReport.objects.create(day=first.day + timedelta(days=1))

        def second_worker():
            try:
                with transaction.atomic():
                    Command().run()
            finally:
                connection.close()

        with ThreadPoolExecutor(max_workers=1) as pool:
            with transaction.atomic():
                command.run()
                first.refresh_from_db()
                self.assertEqual(first.error_count, 1)
                pool.submit(second_worker).result(timeout=10)
                transaction.set_rollback(True)

        first.refresh_from_db()
        second.refresh_from_db()
        self.assertIsNone(first.error_count)
        self.assertEqual(second.error_count, 0)

        with transaction.atomic():
            command.run()
        error.delete()
        with transaction.atomic():
            command.run()
        first.refresh_from_db()
        self.assertEqual(first.error_count, 1)
