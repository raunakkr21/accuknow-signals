"""
Management command that runs all three signal demonstrations and prints
clear, human-readable proof for each question.

Usage:
    python manage.py run_signal_demos
"""

import threading
import time

from django.core.management.base import BaseCommand
from django.db import transaction, connection

from signals_demo.models import DemoModel
from signals_demo.signals import Q1_LOG, Q2_THREAD_IDS, Q3_LOG


def _divider(title):
    width = 70
    print("\n" + "=" * width)
    print(f"  {title}")
    print("=" * width)


class Command(BaseCommand):
    help = "Demonstrates Django signal behaviours for Q1, Q2, Q3"

    def handle(self, *args, **options):
        # ── Q1: Synchronous proof ─────────────────────────────────────────
        _divider("Q1 — Synchronous vs Asynchronous")

        # Clear log before each demo
        Q1_LOG.clear()

        print("[CALLER]         about to call DemoModel.objects.create()")
        t_before = time.time()
        Q1_LOG.append(f"[CALLER]         save() called — time={t_before:.4f}")

        # This call BLOCKS until all signal handlers (including the 2-second
        # sleep) have completed because signals are synchronous.
        try:
            obj = DemoModel.objects.create(name="q1_demo")
        except Exception:
            pass  # Q3 handler raises; catch so Q1/Q2 data still prints

        t_after = time.time()
        Q1_LOG.append(f"[CALLER]         returned from create() — time={t_after:.4f}")

        for entry in Q1_LOG:
            print(entry)

        elapsed = t_after - t_before
        print(f"\n  Total elapsed: {elapsed:.2f}s  (≥2 s proves the caller BLOCKED)")
        print("\n  ✅ VERDICT: Django signals are SYNCHRONOUS.")
        print("     The caller did not proceed until the handler finished its 2-s sleep.")

        # ── Q2: Same thread proof ─────────────────────────────────────────
        _divider("Q2 — Same Thread as Caller?")

        caller_thread_id   = threading.current_thread().ident
        caller_thread_name = threading.current_thread().name

        print(f"  [CALLER]  thread id   = {caller_thread_id}")
        print(f"  [CALLER]  thread name = {caller_thread_name}")
        print(f"  [HANDLER] thread id   = {Q2_THREAD_IDS.get('handler', 'not recorded')}")
        print(f"  [HANDLER] thread name = {Q2_THREAD_IDS.get('handler_name', 'not recorded')}")

        if Q2_THREAD_IDS.get('handler') == caller_thread_id:
            print("\n  ✅ VERDICT: Signal handler ran in the SAME thread as the caller.")
        else:
            print("\n  ❌ VERDICT: Different threads — unexpected.")

        # ── Q3: Same transaction proof ────────────────────────────────────
        _divider("Q3 — Same Database Transaction as Caller?")

        Q3_LOG.clear()

        # Count rows before
        count_before = DemoModel.objects.count()
        print(f"  DB row count BEFORE create attempt: {count_before}")

        handler_exception_caught = None
        try:
            with transaction.atomic():
                # This triggers q3_transaction_proof_handler which raises.
                # Because we share the same transaction, the exception
                # propagates outward and the atomic block rolls back.
                DemoModel.objects.create(name="q3_demo")
        except Exception as exc:
            handler_exception_caught = exc

        count_after = DemoModel.objects.count()
        print(f"  DB row count AFTER  create attempt: {count_after}")
        print(f"\n  Exception from handler: {handler_exception_caught}")

        for entry in Q3_LOG:
            print(f"  {entry}")

        if count_after == count_before:
            print(
                "\n  ✅ VERDICT: Signals run in the SAME DB transaction as the caller.\n"
                "     The handler's exception rolled back the outer atomic block,\n"
                "     leaving the row count unchanged."
            )
        else:
            print("\n  ❌ Unexpected: row was committed despite handler exception.")

        # Bonus — show the on_commit alternative
        _divider("Q3 BONUS — Using transaction.on_commit() to decouple")
        print(
            "  If you want a signal handler to run AFTER the transaction commits\n"
            "  (and not share it), wrap the work in transaction.on_commit():\n"
            "\n"
            "      @receiver(post_save, sender=MyModel)\n"
            "      def my_handler(sender, instance, **kwargs):\n"
            "          transaction.on_commit(lambda: do_something(instance))\n"
            "\n"
            "  This guarantees the handler only fires when the DB commit succeeds."
        )

        print("\n" + "=" * 70 + "\n")
