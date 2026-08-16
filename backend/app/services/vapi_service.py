"""Privacy-preserving application service for Vapi function tools."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, timedelta
from threading import Lock
from typing import Any, Dict, Optional
import uuid

from pydantic import ValidationError as PydanticValidationError
from sqlalchemy.orm import Session

from app.schemas.patient import PatientCreate, PatientUpdate
from app.services.patient_service import PatientService
from app.utils.phone import normalize_phone_number
from app.utils.validation import ValidationError


@dataclass
class VerifiedPatient:
    patient_id: str
    caller_phone: str
    verified_at: datetime


class VapiService:
    """Execute Vapi tools without exposing patient demographics to the LLM."""

    _verification_ttl = timedelta(minutes=15)
    _verified_patients: Dict[str, VerifiedPatient] = {}
    _state_lock = Lock()

    @classmethod
    def _set_verified(
        cls,
        call_id: str,
        patient_id: str,
        caller_phone: str,
    ) -> None:
        with cls._state_lock:
            cls._verified_patients[call_id] = VerifiedPatient(
                patient_id,
                caller_phone,
                datetime.utcnow(),
            )

    @classmethod
    def _clear_verification(cls, call_id: Optional[str]) -> None:
        if call_id:
            with cls._state_lock:
                cls._verified_patients.pop(call_id, None)

    @classmethod
    def _verified_patient_id(
        cls,
        call_id: Optional[str],
        caller_phone: Optional[str],
    ) -> Optional[str]:
        if not call_id or not caller_phone:
            return None

        with cls._state_lock:
            verified = cls._verified_patients.get(call_id)

            if not verified:
                return None

            if datetime.utcnow() - verified.verified_at > cls._verification_ttl:
                cls._verified_patients.pop(call_id, None)
                return None

            normalized_phone = normalize_phone_number(caller_phone)

            if verified.caller_phone != normalized_phone:
                return None

            return verified.patient_id

    @staticmethod
    def _failure(code: str, message: str) -> Dict[str, Any]:
        return {
            "ok": False,
            "code": code,
            "message": message,
        }

    @staticmethod
    def _success(**values: Any) -> Dict[str, Any]:
        return {
            "ok": True,
            **values,
        }

    @staticmethod
    def _caller_phone(
        tool_input: Dict[str, Any],
        trusted_caller_phone: Optional[str],
    ) -> Optional[str]:
        """Prefer Vapi caller ID; fall back only if Vapi did not provide one."""

        phone = (
            trusted_caller_phone
            or tool_input.get("phone_number")
            or tool_input.get("caller_phone_number")
        )

        return normalize_phone_number(phone) if phone else None

    @classmethod
    def create_patient_tool(
        cls,
        db: Session,
        tool_input: Dict[str, Any],
        *,
        trusted_caller_phone: Optional[str] = None,
    ) -> Dict[str, Any]:

        # Vapi must explicitly confirm the collected information.
        if tool_input.get("confirmed") is not True:
            return cls._failure(
                "CONFIRMATION_REQUIRED",
                "Patient confirmation is required before saving.",
            )

        # Vapi sends patient data inside:
        #
        # {
        #   "patient": {
        #       "firstName": "...",
        #       ...
        #   },
        #   "confirmed": true
        # }

        patient_data = tool_input.get("patient")

        if not isinstance(patient_data, dict):
            return cls._failure(
                "INVALID_PATIENT_DATA",
                "Patient information was not provided correctly.",
            )

        # Convert Vapi camelCase fields to backend snake_case fields.
        data = {
            "first_name": patient_data.get("firstName"),
            "last_name": patient_data.get("lastName"),
            "date_of_birth": patient_data.get("dateOfBirth"),
            "sex": patient_data.get("sex"),
            "phone_number": patient_data.get("phoneNumber"),
            "street_address": patient_data.get("streetAddress"),
            "city": patient_data.get("city"),
            "state": patient_data.get("state"),
            "zip_code": patient_data.get("zipCode"),
            "apartment_suite": patient_data.get("apartmentSuite"),
            "email": patient_data.get("email"),
            "insurance_provider": patient_data.get("insuranceProvider"),
            "insurance_member_id": patient_data.get("insuranceMemberId"),
            "preferred_language": patient_data.get("preferredLanguage"),
            "emergency_contact_name": patient_data.get("emergencyContactName"),
            "emergency_contact_phone": patient_data.get("emergencyContactPhone"),
        }

        # Caller ID is trusted over the phone number supplied by the AI.
        caller_phone = cls._caller_phone(
            data,
            trusted_caller_phone,
        )

        if caller_phone:
            data["phone_number"] = caller_phone

        try:
            patient = PatientService.create_patient(
                db,
                PatientCreate(**data),
            )

            return cls._success(
                patient_id=str(patient.patient_id),
                message="Patient registration saved.",
            )

        except PydanticValidationError:
            return cls._failure(
                "INVALID_PATIENT_DATA",
                "Please correct the registration information and try again.",
            )

        except ValidationError as error:
            return cls._failure(
                error.code,
                error.message,
            )

        except Exception:
            return cls._failure(
                "INTERNAL_ERROR",
                "Unable to save the patient record.",
            )

    @classmethod
    def update_patient_tool(
        cls,
        db: Session,
        tool_input: Dict[str, Any],
        *,
        call_id: Optional[str],
        trusted_caller_phone: Optional[str] = None,
    ) -> Dict[str, Any]:

        if tool_input.get("confirmed") is not True:
            return cls._failure(
                "CONFIRMATION_REQUIRED",
                "Patient confirmation is required before updating."
            )

        caller_phone = cls._caller_phone(
            tool_input,
            trusted_caller_phone
        )

        patient_id = cls._verified_patient_id(
            call_id,
            caller_phone
        )

        if not patient_id:
            return cls._failure(
                "VERIFICATION_REQUIRED",
                "Identity verification is required before updating a patient."
            )

        data = dict(tool_input)

        for key in ("confirmed", "patient_id", "caller_phone_number"):
            data.pop(key, None)

        if trusted_caller_phone:
            data.pop("phone_number", None)

        if not data:
            return cls._failure(
                "NO_CHANGES",
                "Provide at least one change to update."
            )

        try:
            patient = PatientService.update_patient(
                db,
                uuid.UUID(patient_id),
                PatientUpdate(**data)
            )

            if not patient:
                cls._clear_verification(call_id)

                return cls._failure(
                    "PATIENT_NOT_FOUND",
                    "The verified patient record is no longer available."
                )

            return cls._success(
                patient_id=str(patient.patient_id),
                message="Patient record updated."
            )

        except PydanticValidationError:
            return cls._failure(
                "INVALID_UPDATE_DATA",
                "Please correct the update information and try again."
            )

        except ValidationError as error:
            return cls._failure(
                error.code,
                error.message
            )

        except Exception:
            return cls._failure(
                "INTERNAL_ERROR",
                "Unable to update the patient record."
            )
    @classmethod
    def verify_existing_patient_tool(
        cls,
        db: Session,
        tool_input: Dict[str, Any],
        *,
        call_id: Optional[str],
        trusted_caller_phone: Optional[str] = None,
    ) -> Dict[str, Any]:

        # Clear any previous verification before attempting a new one.
        cls._clear_verification(call_id)

        caller_phone = cls._caller_phone(
            tool_input,
            trusted_caller_phone,
        )

        first_name = tool_input.get("first_name")
        date_of_birth = tool_input.get("date_of_birth")

        if not caller_phone or not first_name or not date_of_birth:
            return cls._failure(
                "IDENTITY_FIELDS_REQUIRED",
                "Caller phone number, first name, and date of birth are required.",
            )

        patient = PatientService.get_patient_by_phone(
            db,
            caller_phone,
        )

        try:
            supplied_dob = date.fromisoformat(
                str(date_of_birth)
            )
        except ValueError:
            supplied_dob = None

        if (
            not patient
            or patient.first_name.casefold().strip()
            != str(first_name).casefold().strip()
            or patient.date_of_birth != supplied_dob
        ):
            return cls._failure(
                "VERIFICATION_FAILED",
                "The information could not be verified.",
            )

        if call_id:
            cls._set_verified(
                call_id,
                str(patient.patient_id),
                caller_phone,
            )

        return cls._success(
            verified=True,
            message="Identity verified.",
        )

    @classmethod
    def lookup_patient_by_phone_tool(
        cls,
        db: Session,
        tool_input: Dict[str, Any],
        *,
        trusted_caller_phone: Optional[str] = None,
    ) -> Dict[str, Any]:

        caller_phone = cls._caller_phone(
            tool_input,
            trusted_caller_phone,
        )

        if not caller_phone:
            return cls._failure(
                "MISSING_PHONE",
                "A caller phone number is required.",
            )

        exists = (
            PatientService.get_patient_by_phone(
                db,
                caller_phone,
            )
            is not None
        )

        return cls._success(
            exists=exists,
        )

    @classmethod
    def restart_registration_tool(
        cls,
        *,
        call_id: Optional[str],
    ) -> Dict[str, Any]:

        cls._clear_verification(call_id)

        return cls._success(
            message="Registration state cleared. Please start again.",
        )