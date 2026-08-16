import pytest
from datetime import date, datetime, timedelta
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool
from uuid import uuid4
import json

from fastapi.testclient import TestClient
from app.db.models import Base, Patient, SexEnum
from app.db.database import get_db_session
from app.main import app
from app.core.config import settings
from app.schemas.patient import PatientCreate, PatientUpdate, SexEnum as SchemaSexEnum
from app.services.patient_service import PatientService
from app.services.vapi_service import VapiService
from app.utils.phone import normalize_phone_number, validate_phone_number, is_valid_us_state, is_valid_zip_code, state_full_to_abbrev
from app.utils.validation import PatientValidator, ValidationError


@pytest.fixture
def test_db():
    """Create a test database in memory."""
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    
    db = TestingSessionLocal()
    yield db
    db.close()


# Phone normalization tests
class TestPhoneNormalization:
    def test_normalize_10_digit(self):
        assert normalize_phone_number("2125551234") == "+12125551234"
    
    def test_normalize_with_dashes(self):
        assert normalize_phone_number("212-555-1234") == "+12125551234"
    
    def test_normalize_with_parens(self):
        assert normalize_phone_number("(212) 555-1234") == "+12125551234"
    
    def test_normalize_with_plus(self):
        assert normalize_phone_number("+1 212 555 1234") == "+12125551234"
    
    def test_validate_valid_phone(self):
        assert validate_phone_number("2125551234") is True
        assert validate_phone_number("(212) 555-1234") is True
        assert validate_phone_number("+12125551234") is True
    
    def test_validate_invalid_phone(self):
        assert validate_phone_number("123") is False
        assert validate_phone_number("") is False
        assert validate_phone_number(None) is False


# State validation tests
class TestStateValidation:
    def test_valid_states(self):
        assert is_valid_us_state("NY") is True
        assert is_valid_us_state("ca") is True
        assert is_valid_us_state("TX") is True
    
    def test_invalid_states(self):
        assert is_valid_us_state("XX") is False
        assert is_valid_us_state("USA") is False
    
    def test_state_full_to_abbrev(self):
        assert state_full_to_abbrev("New York") == "NY"
        assert state_full_to_abbrev("california") == "CA"
        assert state_full_to_abbrev("Texas") == "TX"
        assert state_full_to_abbrev("Invalid") is None


# ZIP code tests
class TestZipCodeValidation:
    def test_valid_zip5(self):
        assert is_valid_zip_code("10001") is True
        assert is_valid_zip_code("90210") is True
    
    def test_valid_zip_plus_4(self):
        assert is_valid_zip_code("10001-1234") is True
        assert is_valid_zip_code("90210-5678") is True
    
    def test_invalid_zip(self):
        assert is_valid_zip_code("1000") is False
        assert is_valid_zip_code("100011234") is False
        assert is_valid_zip_code("") is False


# Patient validator tests
class TestPatientValidator:
    def test_validate_first_name_valid(self):
        is_valid, error = PatientValidator.validate_first_name("John")
        assert is_valid is True
        assert error is None
    
    def test_validate_first_name_empty(self):
        is_valid, error = PatientValidator.validate_first_name("")
        assert is_valid is False
        assert error is not None
    
    def test_validate_dob_valid(self):
        is_valid, error = PatientValidator.validate_date_of_birth(date(1995, 1, 15))
        assert is_valid is True
        assert error is None
    
    def test_validate_dob_future(self):
        future_date = date.today() + timedelta(days=1)
        is_valid, error = PatientValidator.validate_date_of_birth(future_date)
        assert is_valid is False
        assert "future" in error.lower()
    
    def test_validate_dob_too_old(self):
        old_date = date(1800, 1, 1)
        is_valid, error = PatientValidator.validate_date_of_birth(old_date)
        assert is_valid is False
        assert "invalid" in error.lower()


# Patient service tests
class TestPatientService:
    def test_create_patient_valid(self, test_db: Session):
        patient_data = PatientCreate(
            first_name="John",
            last_name="Smith",
            date_of_birth=date(1995, 1, 15),
            sex=SchemaSexEnum.MALE,
            phone_number="2125551234",
            street_address="123 Main St",
            city="New York",
            state="NY",
            zip_code="10001"
        )
        
        patient = PatientService.create_patient(test_db, patient_data)
        assert patient.first_name == "John"
        assert patient.last_name == "Smith"
        assert patient.phone_number == "+12125551234"
    
    def test_create_patient_invalid_dob(self, test_db: Session):
        patient_data = PatientCreate(
            first_name="John",
            last_name="Smith",
            date_of_birth=date.today() + timedelta(days=1),  # Future date
            sex=SchemaSexEnum.MALE,
            phone_number="2125551234",
            street_address="123 Main St",
            city="New York",
            state="NY",
            zip_code="10001"
        )
        
        with pytest.raises(ValidationError) as exc_info:
            PatientService.create_patient(test_db, patient_data)
        assert exc_info.value.code == "INVALID_DOB"
    
    def test_get_patient_not_found(self, test_db: Session):
        patient_id = uuid4()
        patient = PatientService.get_patient(test_db, patient_id)
        assert patient is None
    
    def test_list_patients(self, test_db: Session):
        # Create a patient
        patient_data = PatientCreate(
            first_name="John",
            last_name="Smith",
            date_of_birth=date(1995, 1, 15),
            sex=SchemaSexEnum.MALE,
            phone_number="2125551234",
            street_address="123 Main St",
            city="New York",
            state="NY",
            zip_code="10001"
        )
        PatientService.create_patient(test_db, patient_data)
        
        # List patients
        patients = PatientService.list_patients(test_db)
        assert len(patients) == 1
        assert patients[0].first_name == "John"
    
    def test_soft_delete_patient(self, test_db: Session):
        # Create a patient
        patient_data = PatientCreate(
            first_name="John",
            last_name="Smith",
            date_of_birth=date(1995, 1, 15),
            sex=SchemaSexEnum.MALE,
            phone_number="2125551234",
            street_address="123 Main St",
            city="New York",
            state="NY",
            zip_code="10001"
        )
        patient = PatientService.create_patient(test_db, patient_data)
        patient_id = patient.patient_id
        
        # Soft delete
        deleted_patient = PatientService.soft_delete_patient(test_db, patient_id)
        assert deleted_patient.deleted_at is not None
        
        # Verify it's not retrieved in normal queries
        retrieved = PatientService.get_patient(test_db, patient_id)
        assert retrieved is None


# Vapi service tests
class TestVapiService:
    def test_create_patient_tool_valid(self, test_db: Session):
        tool_input = {
            "first_name": "John",
            "last_name": "Smith",
            "date_of_birth": "1995-01-15",
            "sex": "male",
            "phone_number": "2125551234",
            "street_address": "123 Main St",
            "city": "New York",
            "state": "NY",
            "zip_code": "10001"
        }
        
        tool_input["confirmed"] = True
        result = VapiService.create_patient_tool(test_db, tool_input)
        assert result["ok"] is True
        assert "patient_id" in result
    
    def test_verify_existing_patient_found(self, test_db: Session):
        # Create a patient first
        patient_data = PatientCreate(
            first_name="John",
            last_name="Smith",
            date_of_birth=date(1995, 1, 15),
            sex=SchemaSexEnum.MALE,
            phone_number="2125551234",
            street_address="123 Main St",
            city="New York",
            state="NY",
            zip_code="10001"
        )
        PatientService.create_patient(test_db, patient_data)
        
        # Verify existing patient
        tool_input = {"first_name": "John", "date_of_birth": "1995-01-15"}
        result = VapiService.verify_existing_patient_tool(
            test_db, tool_input, call_id="call-verify", trusted_caller_phone="2125551234"
        )
        assert result["ok"] is True
        assert result["verified"] is True
    
    def test_lookup_patient_by_phone(self, test_db: Session):
        # Create a patient first
        patient_data = PatientCreate(
            first_name="John",
            last_name="Smith",
            date_of_birth=date(1995, 1, 15),
            sex=SchemaSexEnum.MALE,
            phone_number="2125551234",
            street_address="123 Main St",
            city="New York",
            state="NY",
            zip_code="10001"
        )
        PatientService.create_patient(test_db, patient_data)
        
        # Lookup
        result = VapiService.lookup_patient_by_phone_tool(test_db, {"phone_number": "2125551234"})
        assert result == {"ok": True, "exists": True}


@pytest.fixture(autouse=True)
def clear_vapi_state():
    VapiService._verified_patients.clear()
    yield
    VapiService._verified_patients.clear()


@pytest.fixture
def vapi_client(test_db: Session):
    previous_secret = settings.vapi_webhook_secret
    settings.vapi_webhook_secret = "bc2903f0e64a4be89e59114c8734ddd11d7e6ff7524a4ed3b1274eb615871db9"

    def override_db():
        yield test_db

    app.dependency_overrides[get_db_session] = override_db
    with TestClient(app) as client:
        yield client
    app.dependency_overrides.clear()
    settings.vapi_webhook_secret = previous_secret


def seed_patient(db: Session, phone="2125551234"):
    return PatientService.create_patient(db, PatientCreate(
        first_name="John", last_name="Smith", date_of_birth=date(1995, 1, 15),
        sex=SchemaSexEnum.MALE, phone_number=phone, street_address="123 Main St",
        city="New York", state="NY", zip_code="10001"
    ))


class TestVapiWebhookContract:
    auth = {"Authorization": "Bearer test-webhook-secret"}

    @staticmethod
    def payload(tool_calls, phone="+12125551234"):
        return {"message": {"type": "tool-calls", "call": {"id": "call-1", "from": {"phoneNumber": phone}}, "toolCallList": tool_calls}}

    def test_valid_payload_preserves_id_and_single_line_result(self, vapi_client, test_db):
        seed_patient(test_db)
        response = vapi_client.post("/api/vapi/webhook", headers=self.auth, json=self.payload([
            {"id": "tool-1", "name": "lookup_patient_by_phone", "parameters": {"phone_number": "+19999999999"}}
        ]))
        assert response.status_code == 200
        result = response.json()["results"][0]
        assert result["toolCallId"] == "tool-1"
        assert "\n" not in result["result"] and "\r" not in result["result"]
        assert json.loads(result["result"]) == {"ok": True, "exists": True}

    def test_multiple_tool_calls_and_arguments_are_supported(self, vapi_client, test_db):
        response = vapi_client.post("/api/vapi/webhook", headers=self.auth, json=self.payload([
            {"id": "one", "name": "lookup_patient_by_phone", "arguments": {}},
            {"id": "two", "name": "restart_registration", "parameters": {}},
        ]))
        assert response.status_code == 200
        assert [item["toolCallId"] for item in response.json()["results"]] == ["one", "two"]
        assert json.loads(response.json()["results"][1]["result"])["ok"] is True

    def test_lookup_never_exposes_demographics_and_handles_missing_patient(self, vapi_client, test_db):
        response = vapi_client.post("/api/vapi/webhook", headers=self.auth, json=self.payload([
            {"id": "lookup", "name": "lookup_patient_by_phone", "parameters": {}}
        ], phone="+19995550000"))
        result = json.loads(response.json()["results"][0]["result"])
        assert result == {"ok": True, "exists": False}
        assert "first_name" not in response.text and "patient_id" not in response.text

    def test_verification_failure_clears_state_and_update_requires_verification(self, test_db):
        patient = seed_patient(test_db)
        assert VapiService.verify_existing_patient_tool(test_db, {"first_name": "John", "date_of_birth": "1995-01-15"}, call_id="call-1", trusted_caller_phone="2125551234")["ok"]
        failed = VapiService.verify_existing_patient_tool(test_db, {"first_name": "Wrong", "date_of_birth": "1995-01-15"}, call_id="call-1", trusted_caller_phone="2125551234")
        assert failed["code"] == "VERIFICATION_FAILED"
        update = VapiService.update_patient_tool(test_db, {"confirmed": True, "patient_id": str(patient.patient_id), "city": "Boston"}, call_id="call-1", trusted_caller_phone="2125551234")
        assert update["code"] == "VERIFICATION_REQUIRED"

    def test_arbitrary_patient_id_cannot_bypass_verified_identity(self, test_db):
        patient = seed_patient(test_db)
        other = seed_patient(test_db, "2125556789")
        VapiService.verify_existing_patient_tool(test_db, {"first_name": "John", "date_of_birth": "1995-01-15"}, call_id="call-1", trusted_caller_phone="2125551234")
        result = VapiService.update_patient_tool(test_db, {"confirmed": True, "patient_id": str(other.patient_id), "city": "Boston"}, call_id="call-1", trusted_caller_phone="2125551234")
        assert result["ok"] is True and result["patient_id"] == str(patient.patient_id)
        assert PatientService.get_patient(test_db, other.patient_id).city == "New York"

    def test_create_and_update_require_confirmation(self, test_db):
        create = VapiService.create_patient_tool(test_db, {})
        update = VapiService.update_patient_tool(test_db, {}, call_id="call-1")
        assert create["code"] == update["code"] == "CONFIRMATION_REQUIRED"

    def test_authorization_is_required_and_fails_closed(self, vapi_client, monkeypatch):
        payload = self.payload([])
        assert vapi_client.post("/api/vapi/webhook", json=payload).status_code == 401
        assert vapi_client.post("/api/vapi/webhook", headers={"Authorization": "Bearer wrong"}, json=payload).status_code == 401
        assert vapi_client.post("/api/vapi/webhook", headers=self.auth, json=payload).status_code == 200
        monkeypatch.setattr(settings, "vapi_webhook_secret", None)
        assert vapi_client.post("/api/vapi/webhook", headers=self.auth, json=payload).status_code == 401

    def test_restart_only_clears_state_not_patient(self, test_db):
        patient = seed_patient(test_db)
        VapiService.verify_existing_patient_tool(test_db, {"first_name": "John", "date_of_birth": "1995-01-15"}, call_id="call-1", trusted_caller_phone="2125551234")
        assert VapiService.restart_registration_tool(call_id="call-1")["ok"]
        assert PatientService.get_patient(test_db, patient.patient_id) is not None
        assert VapiService.update_patient_tool(test_db, {"confirmed": True, "city": "Boston"}, call_id="call-1", trusted_caller_phone="2125551234")["code"] == "VERIFICATION_REQUIRED"
