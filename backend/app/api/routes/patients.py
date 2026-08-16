from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Optional
import uuid
import logging

from app.db.database import get_db_session
from app.schemas.patient import PatientCreate, PatientUpdate, PatientResponse, APIResponse, PatientsListResponse, PatientDetailResponse
from app.services.patient_service import PatientService
from app.utils.validation import ValidationError


router = APIRouter(prefix="/patients", tags=["patients"])
logger = logging.getLogger(__name__)

@router.get("", response_model=PatientsListResponse)
def list_patients(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db_session)
):
    """
    List all active patients.
    
    Returns paginated list of patients (soft-deleted patients excluded).
    """
    patients = PatientService.list_patients(db, skip=skip, limit=limit)
    total = PatientService.count_patients(db)
    
    return PatientsListResponse(
        success=True,
        data=[PatientResponse.model_validate(p) for p in patients],
        message="Patients retrieved successfully.",
        total=total
    )


@router.get("/phone/{phone_number}", response_model=PatientDetailResponse)
def get_patient_by_phone(
    phone_number: str,
    db: Session = Depends(get_db_session)
):
    """
    Look up a patient by phone number.
    
    Normalizes the phone number before lookup.
    Returns 404 if patient not found.
    """
    patient = PatientService.get_patient_by_phone(db, phone_number)
    
    if not patient:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Patient not found"
        )
    
    return PatientDetailResponse(
        success=True,
        data=PatientResponse.model_validate(patient),
        message="Patient retrieved successfully."
    )


@router.get("/{patient_id}", response_model=PatientDetailResponse)
def get_patient(
    patient_id: uuid.UUID,
    db: Session = Depends(get_db_session)
):
    """
    Get a patient by ID.
    
    Returns 404 if patient not found or is soft-deleted.
    """
    patient = PatientService.get_patient(db, patient_id)
    
    if not patient:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Patient not found"
        )
    
    return PatientDetailResponse(
        success=True,
        data=PatientResponse.model_validate(patient),
        message="Patient retrieved successfully."
    )


@router.post("", response_model=PatientDetailResponse, status_code=status.HTTP_201_CREATED)
def create_patient(
    patient_data: PatientCreate,
    db: Session = Depends(get_db_session)
):
    """
    Create a new patient record.
    
    Validates all required fields.
    Returns 422 if validation fails.
    Returns 409 if patient with same phone already exists.
    """
    try:
        patient = PatientService.create_patient(db, patient_data)
        return PatientDetailResponse(
            success=True,
            data=PatientResponse.model_validate(patient),
            message="Patient created successfully."
        )
    except ValidationError as e:
        if e.code == "DUPLICATE_PHONE":
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=e.message
            )
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=e.message
        )
    except Exception as e:
        logger.exception("Error creating patient")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An error occurred while creating the patient: {str(e)}"
        )


@router.put("/{patient_id}", response_model=PatientDetailResponse)
def update_patient(
    patient_id: uuid.UUID,
    patient_data: PatientUpdate,
    db: Session = Depends(get_db_session)
):
    """
    Update an existing patient record.
    
    Only provided fields are updated.
    Returns 404 if patient not found.
    Returns 422 if validation fails.
    """
    try:
        patient = PatientService.update_patient(db, patient_id, patient_data)
        
        if not patient:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Patient not found"
            )
        
        return PatientDetailResponse(
            success=True,
            data=PatientResponse.model_validate(patient),
            message="Patient updated successfully."
        )
    except ValidationError as e:
        if e.code == "DUPLICATE_PHONE":
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=e.message
            )
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=e.message
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An error occurred while updating the patient."
        )


@router.delete("/{patient_id}", response_model=APIResponse, status_code=status.HTTP_200_OK)
def delete_patient(
    patient_id: uuid.UUID,
    db: Session = Depends(get_db_session)
):
    """
    Soft delete a patient.
    
    Sets deleted_at timestamp instead of removing the record.
    Returns 404 if patient not found.
    """
    patient = PatientService.soft_delete_patient(db, patient_id)
    
    if not patient:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Patient not found"
        )
    
    return APIResponse(
        success=True,
        message="Patient deleted successfully."
    )
