"""
=============================================================
DJANGO SIGNALS DEMONSTRATION — AccuKnox Trainee Assignment
=============================================================

Question 1: Are Django signals synchronous or asynchronous?
Question 2: Do Django signals run in the same thread as the caller?
Question 3: Do Django signals run in the same DB transaction as the caller?
"""

import threading
import time
import logging

from django.db import connection, transaction
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import DemoModel

logger = logging.getLogger(__name__)

# ──────────────────────────────────────────────────────────────────────────────
# Q1 — SYNCHRONOUS vs ASYNCHRONOUS
# Proof strategy: record time-stamps in the signal handler (with an artificial
# delay) and in the caller.  If signals were async the caller would finish
# before the handler; if sync the caller blocks until the handler returns.
# ──────────────────────────────────────────────────────────────────────────────

Q1_LOG = []          # shared list that records event order


@receiver(post_save, sender=DemoModel)
def q1_sync_proof_handler(sender, instance, created, **kwargs):
    """
    Signal handler for Q1.
    Sleeps for 2 seconds to make the synchronous blocking effect obvious.
    """
    if not created:
        return

    Q1_LOG.append(f"[SIGNAL HANDLER] started  — time={time.time():.4f}")
    time.sleep(2)                          # artificial delay
    Q1_LOG.append(f"[SIGNAL HANDLER] finished — time={time.time():.4f}")


# ──────────────────────────────────────────────────────────────────────────────
# Q2 — SAME THREAD as the caller?
# Proof strategy: capture threading.current_thread().ident both inside the
# signal handler and in the caller; compare them.
# ──────────────────────────────────────────────────────────────────────────────

Q2_THREAD_IDS = {}   # {'caller': <id>, 'handler': <id>}


@receiver(post_save, sender=DemoModel)
def q2_thread_proof_handler(sender, instance, created, **kwargs):
    """Signal handler for Q2 — records the handler's thread id."""
    if not created:
        return
    Q2_THREAD_IDS['handler'] = threading.current_thread().ident
    Q2_THREAD_IDS['handler_name'] = threading.current_thread().name


# ──────────────────────────────────────────────────────────────────────────────
# Q3 — SAME DATABASE TRANSACTION as the caller?
# Proof strategy:
#   • Wrap DemoModel.objects.create() in a transaction.atomic() block.
#   • Inside the signal handler, deliberately raise an exception AFTER
#     logging the inner transaction state.
#   • If the signal runs in the same transaction, the exception will roll back
#     the outer transaction too → the DemoModel row will NOT be in the DB.
#   • We also use on_commit() to show the alternative pattern.
# ──────────────────────────────────────────────────────────────────────────────

Q3_LOG = []


@receiver(post_save, sender=DemoModel)
def q3_transaction_proof_handler(sender, instance, created, **kwargs):
    """
    Signal handler for Q3 — checks whether we are still inside the caller's
    transaction and deliberately raises to prove rollback behaviour.
    """
    if not created:
        return

    # Check: are we in an atomic block right now?
    in_atomic = connection.in_atomic_block
    Q3_LOG.append(
        f"[SIGNAL HANDLER] connection.in_atomic_block = {in_atomic}"
    )
    Q3_LOG.append(
        f"[SIGNAL HANDLER] instance pk before potential rollback = {instance.pk}"
    )

    # Raise intentionally — if we share the transaction this rolls back the
    # save that triggered us.
    raise Exception(
        "Q3 PROOF: Intentional exception inside signal handler. "
        "If we are in the same transaction the outer save will be rolled back."
    )
