from sqlalchemy.orm import Session
from sqlalchemy import and_, desc
from datetime import datetime, date
from typing import Optional, List
import uuid

from app.db.models import Patient, SexEnum
from app.schemas.patient import PatientCreate, PatientUpdate, PatientResponse
from app.utils.phone import normalize_phone_number, state_full_to_abbrev
from app.utils.validation import PatientValidator, ValidationError


class PatientService:
    """Service layer for patient operations."""

    @staticmethod
    def create_patient(db: Session, patient_data: PatientCreate) -> Patient:
        """
        Create a new patient record with validation.
        
        Raises ValidationError if validation fails.
        """
        # Normalize phone number
        phone = normalize_phone_number(patient_data.phone_number)
        
        # Validate all required fields
        is_valid, error = PatientValidator.validate_first_name(patient_data.first_name)
        if not is_valid:
            raise ValidationError("INVALID_FIRST_NAME", error)
        
        is_valid, error = PatientValidator.validate_last_name(patient_data.last_name)
        if not is_valid:
            raise ValidationError("INVALID_LAST_NAME", error)
        
        is_valid, error = PatientValidator.validate_date_of_birth(patient_data.date_of_birth)
        if not is_valid:
            raise ValidationError("INVALID_DOB", error)
        
        is_valid, error = PatientValidator.validate_phone_number(phone)
        if not is_valid:
            raise ValidationError("INVALID_PHONE", error)
        
        is_valid, error = PatientValidator.validate_street_address(patient_data.street_address)
        if not is_valid:
            raise ValidationError("INVALID_STREET_ADDRESS", error)
        
        is_valid, error = PatientValidator.validate_city(patient_data.city)
        if not is_valid:
            raise ValidationError("INVALID_CITY", error)
        
        # Normalize state to uppercase
        state = patient_data.state.upper()
        is_valid, error = PatientValidator.validate_state(state)
        if not is_valid:
            raise ValidationError("INVALID_STATE", error)
        
        is_valid, error = PatientValidator.validate_zip_code(patient_data.zip_code)
        if not is_valid:
            raise ValidationError("INVALID_ZIP_CODE", error)
        
        # Validate optional fields
        if patient_data.email:
            is_valid, error = PatientValidator.validate_email(patient_data.email)
            if not is_valid:
                raise ValidationError("INVALID_EMAIL", error)
        
        if patient_data.emergency_contact_phone:
            is_valid, error = PatientValidator.validate_emergency_contact_phone(patient_data.emergency_contact_phone)
            if not is_valid:
                raise ValidationError("INVALID_EMERGENCY_PHONE", error)
        
        # Check for existing patient with same phone number (not deleted)
        existing = db.query(Patient).filter(
            and_(
                Patient.phone_number == phone,
                Patient.deleted_at.is_(None)
            )
        ).first()
        
        if existing:
            raise ValidationError("DUPLICATE_PHONE", f"A patient with phone number {phone} already exists.")
        
        # Create patient record
        db_patient = Patient(
            patient_id=uuid.uuid4(),
            first_name=patient_data.first_name.strip(),
            last_name=patient_data.last_name.strip(),
            date_of_birth=patient_data.date_of_birth,
            sex=patient_data.sex,
            phone_number=phone,
            street_address=patient_data.street_address.strip(),
            city=patient_data.city.strip(),
            state=state,
            zip_code=patient_data.zip_code.strip(),
            apartment_suite=patient_data.apartment_suite.strip() if patient_data.apartment_suite else None,
            email=patient_data.email,
            insurance_provider=patient_data.insurance_provider,
            insurance_member_id=patient_data.insurance_member_id,
            preferred_language=patient_data.preferred_language,
            emergency_contact_name=patient_data.emergency_contact_name,
            emergency_contact_phone=normalize_phone_number(patient_data.emergency_contact_phone) if patient_data.emergency_contact_phone else None,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        
        db.add(db_patient)
        db.commit()
        db.refresh(db_patient)
        
        return db_patient

    @staticmethod
    def get_patient(db: Session, patient_id: uuid.UUID) -> Optional[Patient]:
        """Get a patient by ID (active only)."""
        return db.query(Patient).filter(
            and_(
                Patient.patient_id == patient_id,
                Patient.deleted_at.is_(None)
            )
        ).first()

    @staticmethod
    def get_patient_by_phone(db: Session, phone_number: str) -> Optional[Patient]:
        """
        Get a patient by phone number (active only).
        
        Normalizes the phone number before lookup.
        """
        phone = normalize_phone_number(phone_number)
        return db.query(Patient).filter(
            and_(
                Patient.phone_number == phone,
                Patient.deleted_at.is_(None)
            )
        ).first()

    @staticmethod
    def list_patients(db: Session, skip: int = 0, limit: int = 100) -> List[Patient]:
        """List all active patients (not deleted)."""
        return db.query(Patient).filter(
            Patient.deleted_at.is_(None)
        ).order_by(desc(Patient.created_at)).offset(skip).limit(limit).all()

    @staticmethod
    def count_patients(db: Session) -> int:
        """Count all active patients (not deleted)."""
        return db.query(Patient).filter(Patient.deleted_at.is_(None)).count()

    @staticmethod
    def update_patient(db: Session, patient_id: uuid.UUID, patient_data: PatientUpdate) -> Optional[Patient]:
        """
        Update an existing patient record with validation.
        
        Only updates fields that are provided (not None).
        """
        patient = PatientService.get_patient(db, patient_id)
        if not patient:
            return None
        
        # Validate and update each field if provided
        if patient_data.first_name is not None:
            is_valid, error = PatientValidator.validate_first_name(patient_data.first_name)
            if not is_valid:
                raise ValidationError("INVALID_FIRST_NAME", error)
            patient.first_name = patient_data.first_name.strip()
        
        if patient_data.last_name is not None:
            is_valid, error = PatientValidator.validate_last_name(patient_data.last_name)
            if not is_valid:
                raise ValidationError("INVALID_LAST_NAME", error)
            patient.last_name = patient_data.last_name.strip()
        
        if patient_data.date_of_birth is not None:
            is_valid, error = PatientValidator.validate_date_of_birth(patient_data.date_of_birth)
            if not is_valid:
                raise ValidationError("INVALID_DOB", error)
            patient.date_of_birth = patient_data.date_of_birth
        
        if patient_data.sex is not None:
            patient.sex = patient_data.sex
        
        if patient_data.phone_number is not None:
            phone = normalize_phone_number(patient_data.phone_number)
            is_valid, error = PatientValidator.validate_phone_number(phone)
            if not is_valid:
                raise ValidationError("INVALID_PHONE", error)
            
            # Check if phone is already used by another patient
            existing = db.query(Patient).filter(
                and_(
                    Patient.phone_number == phone,
                    Patient.patient_id != patient_id,
                    Patient.deleted_at.is_(None)
                )
            ).first()
            
            if existing:
                raise ValidationError("DUPLICATE_PHONE", f"Phone number {phone} is already in use.")
            
            patient.phone_number = phone
        
        if patient_data.street_address is not None:
            is_valid, error = PatientValidator.validate_street_address(patient_data.street_address)
            if not is_valid:
                raise ValidationError("INVALID_STREET_ADDRESS", error)
            patient.street_address = patient_data.street_address.strip()
        
        if patient_data.city is not None:
            is_valid, error = PatientValidator.validate_city(patient_data.city)
            if not is_valid:
                raise ValidationError("INVALID_CITY", error)
            patient.city = patient_data.city.strip()
        
        if patient_data.state is not None:
            state = patient_data.state.upper()
            is_valid, error = PatientValidator.validate_state(state)
            if not is_valid:
                raise ValidationError("INVALID_STATE", error)
            patient.state = state
        
        if patient_data.zip_code is not None:
            is_valid, error = PatientValidator.validate_zip_code(patient_data.zip_code)
            if not is_valid:
                raise ValidationError("INVALID_ZIP_CODE", error)
            patient.zip_code = patient_data.zip_code.strip()
        
        if patient_data.apartment_suite is not None:
            patient.apartment_suite = patient_data.apartment_suite.strip() if patient_data.apartment_suite else None
        
        if patient_data.email is not None:
            is_valid, error = PatientValidator.validate_email(patient_data.email)
            if not is_valid:
                raise ValidationError("INVALID_EMAIL", error)
            patient.email = patient_data.email
        
        if patient_data.insurance_provider is not None:
            patient.insurance_provider = patient_data.insurance_provider
        
        if patient_data.insurance_member_id is not None:
            patient.insurance_member_id = patient_data.insurance_member_id
        
        if patient_data.preferred_language is not None:
            patient.preferred_language = patient_data.preferred_language
        
        if patient_data.emergency_contact_name is not None:
            patient.emergency_contact_name = patient_data.emergency_contact_name
        
        if patient_data.emergency_contact_phone is not None:
            is_valid, error = PatientValidator.validate_emergency_contact_phone(patient_data.emergency_contact_phone)
            if not is_valid:
                raise ValidationError("INVALID_EMERGENCY_PHONE", error)
            patient.emergency_contact_phone = normalize_phone_number(patient_data.emergency_contact_phone) if patient_data.emergency_contact_phone else None
        
        patient.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(patient)
        
        return patient

    @staticmethod
    def soft_delete_patient(db: Session, patient_id: uuid.UUID) -> Optional[Patient]:
        """Soft delete a patient by setting deleted_at timestamp."""
        patient = PatientService.get_patient(db, patient_id)
        if not patient:
            return None
        
        patient.deleted_at = datetime.utcnow()
        db.commit()
        db.refresh(patient)
        
        return patient
