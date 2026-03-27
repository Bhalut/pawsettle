from __future__ import annotations

import logging

from celery import shared_task

from apps.claims.application.services import process_claim
from core.request_context import reset_request_id, set_request_id

logger = logging.getLogger(__name__)

TASK_MAX_RETRIES = 3
TASK_TIME_LIMIT_SECONDS = 300


def enqueue_claim_processing(claim_id: int, *, request_id: str = "-") -> None:
    process_claim_task.delay(claim_id, request_id=request_id)


@shared_task(bind=True, max_retries=TASK_MAX_RETRIES, time_limit=TASK_TIME_LIMIT_SECONDS)
def process_claim_task(self, claim_id: int, request_id: str = "-") -> None:
    token = set_request_id(request_id)
    try:
        logger.info("claim_task_started claim_id=%s attempt=%s", claim_id, self.request.retries)
        process_claim(claim_id=claim_id)
        logger.info("claim_task_finished claim_id=%s", claim_id)
    except Exception as exc:
        logger.exception("claim_task_failed claim_id=%s attempt=%s", claim_id, self.request.retries)
        retry_countdown = 60 * (2**self.request.retries)
        raise self.retry(exc=exc, countdown=retry_countdown) from exc
    finally:
        reset_request_id(token)
