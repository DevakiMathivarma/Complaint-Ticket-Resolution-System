

import logging

logger=logging.getLogger(__name__)


def send_assignment_email(agent_email:str,ticket_id:int):
    logger.info(f"assignment email sent to {agent_email} for ticket {ticket_id}")


def send_resolution_email(customer_email:str,ticket_id:int):
    logger.info(f"resolution email sent to {customer_email} for ticket {ticket_id}")


def send_overdue_notification(ticket_id:int):
    logger.info(f"overdue notification sent for ticket {ticket_id}")