from sqlalchemy import Column, String, Date, DateTime, Index, func, Enum, Uuid
from sqlalchemy.orm import declarative_base
import uuid
from datetime import datetime
import enum

Base = declarative_base()


class SexEnum(str, enum.Enum):
    """Enumeration for biological sex."""
    MALE = "male"
    FEMALE = "female"
    OTHER = "other"
    PREFER_NOT_TO_SAY = "prefer_not_to_say"


class Patient(Base):
    """Patient model for voice registration system."""
    __tablename__ = "patients"

    # Primary identifier
    patient_id = Column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4, nullable=False, unique=True)

    # Required fields
    first_name = Column(String(255), nullable=False)
    last_name = Column(String(255), nullable=False)
    date_of_birth = Column(Date, nullable=False)
    sex = Column(
        Enum(
            SexEnum,
            name="sexenum",
            values_callable=lambda enum_cls: [member.value for member in enum_cls],
        ),
        nullable=False,
    )
    phone_number = Column(String(20), nullable=False)  # Normalized phone number
    street_address = Column(String(255), nullable=False)
    city = Column(String(100), nullable=False)
    state = Column(String(2), nullable=False)  # Two-letter state code
    zip_code = Column(String(10), nullable=False)  # Supports ZIP and ZIP+4

    # Optional fields
    apartment_suite = Column(String(50), nullable=True)
    email = Column(String(255), nullable=True)
    insurance_provider = Column(String(255), nullable=True)
    insurance_member_id = Column(String(255), nullable=True)
    preferred_language = Column(String(50), nullable=True)
    emergency_contact_name = Column(String(255), nullable=True)
    emergency_contact_phone = Column(String(20), nullable=True)

    # System fields
    created_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.utcnow())
    updated_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.utcnow(), onupdate=lambda: datetime.utcnow())
    deleted_at = Column(DateTime(timezone=True), nullable=True)

    # Create indexes for performance
    __table_args__ = (
        Index('idx_patient_phone_number', 'phone_number'),
        Index('idx_patient_deleted_at', 'deleted_at'),
        Index('idx_patient_created_at', 'created_at'),
    )

    def __repr__(self):
        return f"<Patient(patient_id={self.patient_id}, first_name={self.first_name}, last_name={self.last_name})>"
