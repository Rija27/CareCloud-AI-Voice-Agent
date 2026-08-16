from datetime import date, datetime
from typing import Optional, Tuple
from app.utils.phone import is_valid_us_state, is_valid_zip_code, validate_phone_number


class ValidationError(Exception):
    """Base validation error."""
    def __init__(self, code: str, message: str):
        self.code = code
        self.message = message
        super().__init__(message)


class PatientValidator:
    """Comprehensive patient data validator."""

    @staticmethod
    def validate_first_name(name: Optional[str]) -> Tuple[bool, Optional[str]]:
        """
        Validate first name.
        
        Returns: (is_valid, error_message)
        """
        if not name or not name.strip():
            return False, "First name is required."
        
        if len(name.strip()) > 255:
            return False, "First name must be 255 characters or less."
        
        return True, None

    @staticmethod
    def validate_last_name(name: Optional[str]) -> Tuple[bool, Optional[str]]:
        """
        Validate last name.
        
        Returns: (is_valid, error_message)
        """
        if not name or not name.strip():
            return False, "Last name is required."
        
        if len(name.strip()) > 255:
            return False, "Last name must be 255 characters or less."
        
        return True, None

    @staticmethod
    def validate_date_of_birth(dob: Optional[date]) -> Tuple[bool, Optional[str]]:
        """
        Validate date of birth.
        
        Returns: (is_valid, error_message)
        """
        if not dob:
            return False, "Date of birth is required."
        
        # Check if date is in the future
        today = date.today()
        if dob > today:
            return False, "Date of birth cannot be in the future."
        
        # Check for reasonable age boundaries
        # Allow ages 0-150
        age = (today - dob).days // 365
        if age > 150:
            return False, "Date of birth appears to be invalid (age would exceed 150)."
        
        return True, None

    @staticmethod
    def validate_phone_number(phone: Optional[str]) -> Tuple[bool, Optional[str]]:
        """
        Validate phone number.
        
        Returns: (is_valid, error_message)
        """
        if not phone or not phone.strip():
            return False, "Phone number is required."
        
        if not validate_phone_number(phone):
            return False, "Phone number format is invalid."
        
        return True, None

    @staticmethod
    def validate_street_address(address: Optional[str]) -> Tuple[bool, Optional[str]]:
        """
        Validate street address.
        
        Returns: (is_valid, error_message)
        """
        if not address or not address.strip():
            return False, "Street address is required."
        
        if len(address.strip()) > 255:
            return False, "Street address must be 255 characters or less."
        
        return True, None

    @staticmethod
    def validate_city(city: Optional[str]) -> Tuple[bool, Optional[str]]:
        """
        Validate city.
        
        Returns: (is_valid, error_message)
        """
        if not city or not city.strip():
            return False, "City is required."
        
        if len(city.strip()) > 100:
            return False, "City name must be 100 characters or less."
        
        return True, None

    @staticmethod
    def validate_state(state: Optional[str]) -> Tuple[bool, Optional[str]]:
        """
        Validate state.
        
        Returns: (is_valid, error_message)
        """
        if not state or not state.strip():
            return False, "State is required."
        
        state = state.strip().upper()
        
        if not is_valid_us_state(state):
            return False, f"'{state}' is not a valid US state code."
        
        return True, None

    @staticmethod
    def validate_zip_code(zip_code: Optional[str]) -> Tuple[bool, Optional[str]]:
        """
        Validate ZIP code.
        
        Returns: (is_valid, error_message)
        """
        if not zip_code or not zip_code.strip():
            return False, "ZIP code is required."
        
        if not is_valid_zip_code(zip_code.strip()):
            return False, "ZIP code format is invalid. Use XXXXX or XXXXX-XXXX format."
        
        return True, None

    @staticmethod
    def validate_email(email: Optional[str]) -> Tuple[bool, Optional[str]]:
        """
        Validate email address if provided.
        
        Returns: (is_valid, error_message)
        """
        if not email:
            return True, None
        
        # Simple email validation
        if '@' not in email or '.' not in email:
            return False, "Email format is invalid."
        
        if len(email) > 255:
            return False, "Email must be 255 characters or less."
        
        return True, None

    @staticmethod
    def validate_emergency_contact_phone(phone: Optional[str]) -> Tuple[bool, Optional[str]]:
        """
        Validate emergency contact phone if provided.
        
        Returns: (is_valid, error_message)
        """
        if not phone:
            return True, None
        
        if not validate_phone_number(phone):
            return False, "Emergency contact phone number format is invalid."
        
        return True, None
