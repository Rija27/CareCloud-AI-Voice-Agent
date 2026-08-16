"""Vapi Server URL webhook endpoint."""

from __future__ import annotations

import hmac
import json
import logging
from typing import Any, Dict, Iterable, Optional

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.database import get_db_session
from app.services.vapi_service import VapiService

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/vapi", tags=["vapi"])


def is_authorized(authorization: Optional[str]) -> bool:
    """Fail closed unless the exact Bearer webhook secret is supplied."""
    secret = settings.vapi_webhook_secret
    return bool(secret and authorization and authorization.startswith("Bearer ") and hmac.compare_digest(authorization[7:], secret))


def extract_caller_phone(message: Dict[str, Any]) -> Optional[str]:
    call = message.get("call") or {}
    candidates: Iterable[Any] = (
        (call.get("from") or {}).get("phoneNumber"), call.get("phoneNumber"),
        (message.get("customer") or {}).get("number"), (message.get("customer") or {}).get("phoneNumber"),
    )
    return next((value for value in candidates if isinstance(value, str) and value.strip()), None)


def _result(tool_call_id: Any, tool_name: str, result: Dict[str, Any]) -> Dict[str, str]:

    value = json.dumps(
        result,
        separators=(",", ":"),
        default=str
    ).replace("\r", "").replace("\n", "")

    return {
        "name": tool_name,
        "toolCallId": str(tool_call_id),
        "result": value,
    }

def _tool_input(tool_call: Dict[str, Any]) -> Dict[str, Any]:
    """
    Extract tool arguments from Vapi's different tool-call formats.

    Supports:
    - parameters: {...}
    - arguments: {...}
    - function.arguments: "{...JSON...}"
    """

    # Standard Vapi format
    data = tool_call.get("parameters")

    if isinstance(data, dict):
        return data

    # Direct arguments dictionary
    data = tool_call.get("arguments")

    if isinstance(data, dict):
        return data

    # OpenAI/Vapi function-call format
    function = tool_call.get("function")

    if isinstance(function, dict):
        data = function.get("arguments")

        # Vapi sends arguments as a JSON string
        if isinstance(data, str):
            try:
                parsed = json.loads(data)
                return parsed if isinstance(parsed, dict) else {}
            except json.JSONDecodeError:
                logger.exception("Failed to parse Vapi function arguments")
                return {}

        if isinstance(data, dict):
            return data

    return {}

def _execute_tool(
    db: Session,
    tool_call: Dict[str, Any],
    call_id: Optional[str],
    caller_phone: Optional[str],
) -> Dict[str, Any]:

    # Vapi normally sends:
    # {
    #   "id": "...",
    #   "name": "create_patient",
    #   "parameters": {...}
    # }
    #
    # But support alternate OpenAI-style nesting too.

    name = tool_call.get("name")

    if not name:
        function = tool_call.get("function") or {}
        if isinstance(function, dict):
            name = function.get("name")

    if isinstance(name, str):
        name = name.strip()

    data = _tool_input(tool_call)

    logger.info(
        "Vapi tool received: name=%r, tool_call_id=%r",
        name,
        tool_call.get("id"),
    )

    logger.info(
        "Vapi parsed tool input: %s",
        data,
    )

    if name == "lookup_patient_by_phone":
        return VapiService.lookup_patient_by_phone_tool(
            db,
            data,
            trusted_caller_phone=caller_phone,
        )

    if name == "verify_existing_patient":
        return VapiService.verify_existing_patient_tool(
            db,
            data,
            call_id=call_id,
            trusted_caller_phone=caller_phone,
        )

    if name == "create_patient":
        logger.info("Executing create_patient tool")
        return VapiService.create_patient_tool(
            db,
            data,
            trusted_caller_phone=caller_phone,
        )

    if name == "update_patient":
        return VapiService.update_patient_tool(
            db,
            data,
            call_id=call_id,
            trusted_caller_phone=caller_phone,
        )

    if name == "restart_registration":
        return VapiService.restart_registration_tool(
            call_id=call_id
        )

    logger.error(
        "Unknown Vapi tool received. name=%r, keys=%s",
        name,
        list(tool_call.keys()),
    )

    return {
        "ok": False,
        "code": "UNKNOWN_TOOL",
        "message": f"Unknown tool: {name!r}",
    }

@router.post("/webhook")
async def handle_webhook(request: Request, db: Session = Depends(get_db_session)) -> Dict[str, Any]:
    """Receive Vapi `tool-calls` and return a result for each tool call."""
    if not is_authorized(request.headers.get("Authorization")):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Unauthorized webhook")
    try:
        body = await request.json()
    except json.JSONDecodeError as error:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid JSON") from error
    message = body.get("message")
    if not isinstance(message, dict):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid Vapi message")
    if message.get("type") != "tool-calls":
        return {"results": []}
    tool_calls = message.get("toolCallList")
    if not isinstance(tool_calls, list):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid Vapi tool call list")
    call_id, caller_phone = (message.get("call") or {}).get("id"), extract_caller_phone(message)
    results = []
    for tool_call in tool_calls:
        if not isinstance(tool_call, dict):
            results.append(
                _result(
                    "",
                    "",
                    {
                        "ok": False,
                        "code": "INVALID_TOOL_CALL",
                        "message": "Invalid tool call.",
                    },
                )
            )
            continue

        logger.info(
            "Vapi tool call received: id=%r name=%r keys=%s",
            tool_call.get("id"),
            tool_call.get("name"),
            list(tool_call.keys()),
        )

        try:
            result = _execute_tool(
                db,
                tool_call,
                call_id,
                caller_phone,
            )
        except Exception:
            logger.exception(
                "Vapi tool execution failed: %s",
                tool_call.get("name"),
            )
            result = {
                "ok": False,
                "code": "INTERNAL_ERROR",
                "message": "Unable to complete the request.",
            }

        results.append(
            _result(
                tool_call.get("id", ""),
                tool_call.get("name", ""),
                result,
            )
        )
    return {"results": results}
