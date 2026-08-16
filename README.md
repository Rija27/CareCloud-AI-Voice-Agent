# CareCloud Voice AI Patient Registration System

A privacy-conscious patient registration system that combines a FastAPI backend, PostgreSQL persistence, a React dashboard, and a Vapi-powered voice assistant.

## Overview

This project enables a patient to register or update their information through a phone call handled by Vapi. The backend validates, normalizes, and stores patient data securely, while exposing a REST API for management and a Vapi webhook endpoint for voice-driven tool execution.

This project is designed for local development and assessment use, and it includes a secure caller-verification flow before updates to existing records are allowed.

## Key Features

- Voice-based registration through Vapi
- Returning patient detection using the caller's phone number
- Identity verification before update operations
- Confirmation gate before create/update writes
- Secure webhook authorization using Bearer token validation
- PostgreSQL database with SQLAlchemy ORM
- Pydantic-based validation and normalization
- Soft-delete support for patient records
- React + TypeScript frontend for monitoring and patient management
- FastAPI docs and health endpoint

## Architecture

```text
Vapi Caller
    |
    v
Vapi Assistant / Tool Calls
    |
    v
FastAPI webhook: /api/vapi/webhook
    |
    v
VapiService
    |
    v
PatientService
    |
    v
SQLAlchemy ORM
    |
    v
PostgreSQL Database
```

The frontend uses a separate React app that communicates to the backend REST API.

## Tech Stack

### Backend

- Python 3.12+
- FastAPI
- SQLAlchemy
- Pydantic
- Alembic
- Uvicorn
- PostgreSQL
- Pytest

### Frontend

- React 18
- TypeScript
- Vite
- Tailwind CSS
- Axios

### Voice AI

- Vapi

## Project Structure

```text
CareCloudTask/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── routes/
│   │   │       ├── patients.py
│   │   │       └── vapi.py
│   │   ├── core/
│   │   │   └── config.py
│   │   ├── db/
│   │   │   ├── database.py
│   │   │   └── models.py
│   │   ├── schemas/
│   │   │   └── patient.py
│   │   ├── services/
│   │   │   ├── patient_service.py
│   │   │   └── vapi_service.py
│   │   ├── utils/
│   │   │   ├── phone.py
│   │   │   └── validation.py
│   │   ├── __init__.py
│   │   └── main.py
│   ├── alembic/
│   ├── tests/
│   ├── .env.example
│   ├── alembic.ini
│   ├── requirements.txt
│   └── .venv
├── frontend/
│   ├── src/
│   ├── index.html
│   ├── package.json
│   ├── vite.config.ts
│   ├── tsconfig.json
│   ├── .env.example
│   └── public/
├── README.md
├── .gitignore
└── .env.example (optional at repo root if used)
```

## Prerequisites

Before running the project locally, install:

- Python 3.12+
- Node.js 18+
- PostgreSQL
- Git
- Optional: ngrok for exposing local webhook traffic to Vapi

## Environment Configuration

Create a `.env` file in the backend directory based on the example file.

### Backend `.env`

```env
DATABASE_URL=postgresql+psycopg://postgres:YOUR_PASSWORD@localhost:5432/CARECLOUD_DB_NAME
VAPI_ASSISTANT_ID=YOUR_VAPI_ASSISTANT_ID
VAPI_WEBHOOK_SECRET=YOUR_VAPI_WEBHOOK_SECRET
FRONTEND_ORIGIN=http://localhost:5173
APP_ENV=development
LOG_LEVEL=INFO
```

### Frontend `.env`

```env
VITE_API_BASE_URL=http://localhost:8000
```

### Placeholder values to fill

Replace the following before running the project:

- `YOUR_PASSWORD`
- `CARECLOUD_DB_NAME`
- `YOUR_VAPI_ASSISTANT_ID`
- `YOUR_VAPI_WEBHOOK_SECRET`
- `YOUR_VITE_API_BASE_URL` if different from localhost

## Database Setup

Create a PostgreSQL database and make sure the connection string matches the one in `.env`.

Example:

```sql
CREATE DATABASE carecloud;
```

Then run migrations:

```bash
cd backend
alembic upgrade head
```

## Backend Setup

### 1. Create and activate a virtual environment

```bash
cd backend
python -m venv .venv
```

Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

Mac/Linux:

```bash
source .venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Start the backend

```bash
cd backend
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Open the API docs here:

- http://localhost:8000/docs
- http://localhost:8000/redoc
- http://localhost:8000/health

## Frontend Setup

In a separate terminal:

```bash
cd frontend
npm install
npm run dev
```

Frontend usually runs here:

- http://localhost:5173

## Vapi Setup

### Public webhook URL

Because Vapi must reach the server over HTTPS, expose the local backend using a tunnel such as ngrok:

```bash
ngrok http 8000
```

Then use a URL similar to:

```text
https://YOUR_NGROK_SUBDOMAIN.ngrok-free.app/api/vapi/webhook
```

Set that URL as the Vapi Server URL and configure your assistant to send the correct secret in the Authorization header.

### Required Vapi values

Fill in these before production use:

- `YOUR_VAPI_ASSISTANT_ID`
- `YOUR_VAPI_WEBHOOK_SECRET`
- `YOUR_VAPI_PHONE_NUMBER`
- `https://YOUR_PUBLIC_WEBHOOK_URL/api/vapi/webhook`

## API Endpoints

### Health

```http
GET /health
```

### Patient routes

```http
GET /patients
GET /patients/{patient_id}
GET /patients/phone/{phone_number}
POST /patients
PUT /patients/{patient_id}
DELETE /patients/{patient_id}
```

### Vapi webhook route

```http
POST /api/vapi/webhook
```

The webhook expects a Bearer token in the Authorization header:

```http
Authorization: Bearer YOUR_VAPI_WEBHOOK_SECRET
```

## Vapi Webhook Contract

### Request format

```json
{
  "message": {
    "type": "tool-calls",
    "call": {
      "id": "test-call-001",
      "from": {
        "phoneNumber": "+15125550123"
      }
    },
    "toolCallList": [
      {
        "id": "tool-call-001",
        "name": "lookup_patient_by_phone",
        "parameters": {}
      }
    ]
  }
}
```

### Response format

```json
{
  "results": [
    {
      "toolCallId": "tool-call-001",
      "result": "{\"ok\":true,\"exists\":false}"
    }
  ]
}
```

Notes:

- `result` is returned as a single-line JSON string
- tool responses are wrapped in `results[]`
- successful tool execution returns HTTP 200

## Supported Vapi Tools

- `lookup_patient_by_phone`
- `verify_existing_patient`
- `create_patient`
- `update_patient`
- `restart_registration`

## Privacy and Security

This project follows a privacy-preserving approach:

- webhook requests must include a valid bearer secret
- caller phone is preferred from Vapi metadata
- returning patients must verify identity before updates
- create/update operations require explicit confirmation
- lookup operations do not expose patient demographics
- no secret values should be committed to git

## Patient Validation

Validation is enforced for:

- first name
- last name
- date of birth
- sex
- phone number
- street address
- city
- state
- ZIP code
- email (optional)
- emergency contact data (optional)

Phone numbers are normalized to a consistent format and validated before saving.

## Testing

Run the backend test suite:

```bash
cd backend
python -m pytest tests/ -v
```

This project includes tests for:

- phone normalization
- ZIP validation
- state validation
- patient validation
- patient service behavior
- Vapi tool behavior
- webhook contract and authorization behavior

## Database Migrations

Migrations are managed with Alembic.

```bash
cd backend
alembic upgrade head
```

To generate a new migration:

```bash
alembic revision --autogenerate -m "describe change"
```

## Notes for Production Use

This project is intended for assessment and local development. For a real production deployment, consider:

- secure secret management
- HTTPS everywhere
- persistent verification/session storage
- database backups and monitoring
- audit logging
- compliance review for patient data handling
- environment-specific deployment configuration

## Placeholder Checklist


```text
- Project repository URL: https://github.com/Rija27/CareCloud-AI-Voice-Agent.git
- Vapi assistant ID: "9c4b8576-0faf-4885-9504-1b34db764658"
- Vapi webhook secret: "bc2903f0e64a4be89e59114c8734ddd11d7e6ff7524a4ed3b1274eb615871db9"
- Vapi phone number: +19435009264
- Public webhook URL: https://https://unleveled-unzip-chain.ngrok-free.dev/api/vapi/webhook
- Database name: carecloud
- Database password: root
- Frontend API URL: http://localhost:8000
- Project owner / author: Rija Anwar
```

## Author

**RIJA ANWAR**

## License

This project currently does not include a final license declaration. Add a license before distribution or public sharing.

---

## Quick Start

```bash
cd backend
python -m venv .venv
# Windows
.\.venv\Scripts\Activate.ps1
# Mac/Linux
# source .venv/bin/activate
pip install -r requirements.txt
# configure .env
alembic upgrade head
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

In another terminal:

```bash
cd frontend
npm install
npm run dev
```

## Final reminder

Do not commit real secrets, patient data, or production webhook URLs to version control.

Creates a new patient record. Called after the user confirms all information.

**Input:**

```json
{
  "first_name": "John",
  "last_name": "Smith",
  "date_of_birth": "1995-01-15",
  "sex": "male",
  "phone_number": "2125551234",
  "street_address": "123 Main St",
  "city": "New York",
  "state": "NY",
  "zip_code": "10001",
  "email": "optional@example.com"
}
```

**Response (Success):**

```json
{
  "success": true,
  "patient_id": "550e8400-e29b-41d4-a716-446655440000",
  "message": "Patient registration saved successfully."
}
```

**Response (Failure):**

```json
{
  "success": false,
  "error_code": "INVALID_DOB",
  "message": "Date of birth cannot be in the future."
}
```

### 2. update_patient

Updates an existing patient record.

**Input:**

```json
{
  "patient_id": "550e8400-e29b-41d4-a716-446655440000",
  "email": "newemail@example.com",
  "phone_number": "2125559999"
}
```

**Response (Success):**

```json
{
  "success": true,
  "patient_id": "550e8400-e29b-41d4-a716-446655440000",
  "message": "Patient record updated successfully."
}
```

### 3. verify_existing_patient

Checks if a patient exists by phone number.

**Input:**

```json
{
  "phone_number": "2125551234"
}
```

**Response (Found):**

```json
{
  "success": true,
  "patient_exists": true,
  "patient_id": "550e8400-e29b-41d4-a716-446655440000",
  "first_name": "John",
  "last_name": "Smith",
  "message": "Existing patient found: John Smith."
}
```

**Response (Not Found):**

```json
{
  "success": true,
  "patient_exists": false,
  "message": "No existing patient found for this phone number."
}
```

### 4. lookup_patient_by_phone

Retrieves full patient details by phone number.

**Input:**

```json
{
  "phone_number": "2125551234"
}
```

**Response (Found):**

```json
{
  "success": true,
  "patient_found": true,
  "patient": {
    "patient_id": "550e8400-e29b-41d4-a716-446655440000",
    "first_name": "John",
    "last_name": "Smith",
    "phone_number": "+12125551234",
    "city": "New York",
    "state": "NY"
  },
  "message": "Patient found: John Smith."
}
```

### 5. restart_registration

Clears the registration state to start over. Does not delete persisted records.

**Input:**

```json
{}
```

**Response:**

```json
{
  "success": true,
  "message": "Registration restart initiated. Please start providing your information again."
}
```

## Database Schema

### Patient Table

| Column                  | Type         | Constraints         | Description                                             |
| ----------------------- | ------------ | ------------------- | ------------------------------------------------------- |
| patient_id              | UUID         | PRIMARY KEY, UNIQUE | Unique patient identifier                               |
| first_name              | VARCHAR(255) | NOT NULL            | Patient's first name                                    |
| last_name               | VARCHAR(255) | NOT NULL            | Patient's last name                                     |
| date_of_birth           | DATE         | NOT NULL            | Patient's date of birth                                 |
| sex                     | ENUM         | NOT NULL            | Biological sex (male, female, other, prefer_not_to_say) |
| phone_number            | VARCHAR(20)  | NOT NULL, INDEX     | Normalized phone number                                 |
| street_address          | VARCHAR(255) | NOT NULL            | Street address                                          |
| city                    | VARCHAR(100) | NOT NULL            | City name                                               |
| state                   | VARCHAR(2)   | NOT NULL            | 2-letter state code                                     |
| zip_code                | VARCHAR(10)  | NOT NULL            | ZIP or ZIP+4 code                                       |
| apartment_suite         | VARCHAR(50)  | NULL                | Apartment/suite number                                  |
| email                   | VARCHAR(255) | NULL                | Email address                                           |
| insurance_provider      | VARCHAR(255) | NULL                | Insurance provider name                                 |
| insurance_member_id     | VARCHAR(255) | NULL                | Insurance member ID                                     |
| preferred_language      | VARCHAR(50)  | NULL                | Preferred language                                      |
| emergency_contact_name  | VARCHAR(255) | NULL                | Emergency contact name                                  |
| emergency_contact_phone | VARCHAR(20)  | NULL                | Emergency contact phone                                 |
| created_at              | TIMESTAMP    | NOT NULL, INDEX     | Record creation time                                    |
| updated_at              | TIMESTAMP    | NOT NULL            | Last update time                                        |
| deleted_at              | TIMESTAMP    | NULL, INDEX         | Soft delete timestamp                                   |

### Indexes

- `idx_patient_phone_number`: ON phone_number
- `idx_patient_deleted_at`: ON deleted_at
- `idx_patient_created_at`: ON created_at

## End-to-End Test Procedure

### Call 1: Initial Registration

1. **Caller calls the phone number**
   - System receives call via Vapi
   - Vapi calls `lookup_patient_by_phone` to check for existing patient

2. **Agent greets and begins collection**
   - "Welcome to CareCloud. Let's get your registration started. What's your first name?"

3. **Collect required information:**
   - First name: "John"
   - Last name: "Smith"
   - Date of birth: "January 15, 1995"
   - Sex: "Male"
   - Phone: "(212) 555-1234"
   - Address: "123 Main Street"
   - City: "New York"
   - State: "New York"
   - ZIP: "10001"

4. **Offer optional information**
   - Agent asks if caller wants to provide email, insurance, emergency contact, etc.

5. **Read-back for confirmation**
   - Agent summarizes all information
   - Caller confirms: "Yes, that's all correct."

6. **System saves record**
   - Backend receives `create_patient` tool call
   - Validates all data
   - Stores in PostgreSQL
   - Returns success with patient_id

7. **Call ends gracefully**
   - Agent confirms: "Your registration is complete. Thank you for calling CareCloud."

### Call 2: Returning Patient

1. **Caller calls the same number**
   - System receives call via Vapi
   - Vapi calls `lookup_patient_by_phone` with caller's number

2. **Agent recognizes existing patient**
   - "Welcome back, John! I found an existing registration for this number. Would you like to review or update your information?"

3. **Caller opts to update one field**
   - "I need to update my email address."

4. **Update information**
   - Agent collects new email: "john.smith@newdomain.com"
   - Reads back confirmation
   - Caller confirms

5. **System updates record**
   - Backend receives `update_patient` tool call
   - Validates new data
   - Updates only the changed field
   - Returns success

6. **Verify via API**

   ```bash
   curl http://localhost:8000/patients/phone/2125551234
   ```

   - Response includes updated email

### Call 3: Invalid Input Handling

1. **Caller provides future date of birth**
   - Caller: "My birthday is January 1st, 2025."
   - Agent: "That date is in the future. I don't think I heard that correctly. Could you please give me your date of birth again?"
   - Backend validation rejects the date

2. **Caller provides invalid phone**
   - Caller: "My phone is 123."
   - Agent: "Could you repeat the phone number, please? I want to make sure I have it right."
   - Backend validation rejects the format

3. **Caller provides invalid state**
   - Caller: "I'm in USA."
   - Agent: "Could you give me your two-letter state abbreviation or full state name?"

### Call 4: Restart Scenario

1. **Caller requests restart**
   - Caller: "Let's start over."
   - Agent: "Sure, let's restart. What's your first name?"

2. **System clears conversation state**
   - Vapi calls `restart_registration` tool
   - Backend acknowledges restart
   - Persisted patient record is NOT deleted

3. **New registration flow starts**
   - Collected information is cleared
   - Previous database record remains untouched

## Soft Delete Behavior

### Active Query

```python
# Excluded from normal queries
db.query(Patient).filter(Patient.deleted_at.is_(None))
```

### Verify Soft Delete

```bash
# Delete a patient
curl -X DELETE http://localhost:8000/patients/{patient_id}

# Attempt to retrieve
curl http://localhost:8000/patients/{patient_id}
# Returns 404

# List patients
curl http://localhost:8000/patients
# Patient not in list
```

### Database Query

```sql
-- All active patients
SELECT * FROM patients WHERE deleted_at IS NULL;

-- All deleted patients
SELECT * FROM patients WHERE deleted_at IS NOT NULL;
```

## Validation Rules

### Phone Number

- **Format**: E.164 (+12125551234)
- **Accepted Inputs**: Various formats automatically normalized
- **Examples**: (212)555-1234, 212-555-1234, 2125551234, +1-212-555-1234
- **Validation**: Must be valid US phone number (10 digits)

### Date of Birth

- **Format**: ISO 8601 (YYYY-MM-DD)
- **Validation**: Cannot be in future, age cannot exceed 150
- **Examples**: 1995-01-15

### State

- **Format**: 2-letter code (NY, CA, TX)
- **Accepted Formats**: Full state names (New York) auto-converted to NY
- **Validation**: Must be valid US state abbreviation

### ZIP Code

- **Format**: XXXXX or XXXXX-XXXX
- **Examples**: 10001, 10001-1234
- **Validation**: Standard US ZIP format

### Email

- **Format**: Standard email format
- **Validation**: Must contain @ and domain
- **Optional**: Can be omitted

## Important Design Decisions

### 1. Phone Number Normalization

- All phone numbers normalized to E.164 format (+1XXXXXXXXXX)
- Single, reusable utility prevents inconsistencies
- Enables reliable phone-based patient lookup

### 2. Soft Deletion

- Records marked with `deleted_at` timestamp instead of removal
- Maintains referential integrity
- Enables audit trail
- Accidentally deleted records recoverable by developers

### 3. Server-Side Validation

- Validation logic independent of AI prompt
- All data validated before database persistence
- Clear error messages returned to AI for user communication
- Prevents invalid data storage

### 4. Transactional Safety

- Patient creation uses database transactions
- Rollback on any validation failure
- No partial records created
- Duplicate phone prevention at database level

### 5. Separation of Concerns

- Service layer handles business logic
- API routes handle HTTP concerns
- Validation utilities reusable across services
- Clear error handling with custom ValidationError

### 6. Existing Patient Detection

- Phone lookup happens first in call flow
- Distinguishes existing updates from new registrations
- Prevents accidental duplicate creation
- Supports second-call recognition seamlessly

## Trade-offs and Limitations

### Trade-offs Made

1. **Synchronous Processing**
   - ✓ Simpler architecture
   - ✗ Limits scalability for very high call volumes
   - Reasoning: Sufficient for take-home assessment, easier to test

2. **Single Database Server**
   - ✓ Simpler operations
   - ✗ No high availability
   - Reasoning: Appropriate for demonstration

3. **Basic Auth (Webhook Secret)**
   - ✓ Secure against common attacks
   - ✗ Not HIPAA-compliant
   - Reasoning: Take-home assessment, not production healthcare deployment

4. **No Message Queue**
   - ✓ Simpler architecture
   - ✗ No retry mechanism for failed operations
   - Reasoning: Synchronous flow appropriate here

### Known Limitations

1. **No Call Recording**
   - System does not record or store audio
   - Only structured data stored

2. **No Multi-Language Support**
   - Preferred language stored but not used by system
   - AI assistant handles language via Vapi configuration

3. **No Rate Limiting**
   - API not rate-limited
   - Appropriate for internal use

4. **No HIPAA Compliance**
   - System is a demonstration, not HIPAA-certified
   - No encryption at rest or in transit
   - Do not use with real patient PHI without additional security

5. **Single Ngrok Tunnel**
   - Only one tunnel configured per session
   - Multiple deployments need separate ngrok instances

## Logging

The application logs important events:

- **INFO**: Patient creation, updates, lookups
- **WARNING**: Validation failures, webhook errors
- **ERROR**: Database failures, unexpected exceptions

Sensitive data (secrets, tokens) never logged.

To adjust logging:

```env
LOG_LEVEL=DEBUG  # More verbose
LOG_LEVEL=WARNING  # Less verbose
```

## Security Considerations

### Secrets Management

- ✓ All secrets in `.env` (not committed)
- ✓ Environment variables used throughout
- ✓ Example file provided without actual secrets
- ✓ No secrets in frontend code

### Input Validation

- ✓ Pydantic schemas validate all inputs
- ✓ Server-side validation on critical fields
- ✓ Phone normalization prevents format attacks
- ✓ SQL injection prevented by SQLAlchemy ORM

### Database Safety

- ✓ Transactional operations prevent partial writes
- ✓ Soft deletion maintains audit trail
- ✓ Indexes on frequently queried fields
- ✓ UUID primary keys prevent enumeration

### API Security

- ✓ CORS configured to specific origin
- ✓ Webhook authentication via VAPI_WEBHOOK_SECRET
- ✓ No sensitive data in API responses
- ✓ Proper HTTP status codes

## Troubleshooting

### Database Connection Error

```
psycopg.OperationalError: connection failed
```

- Ensure PostgreSQL is running
- Check DATABASE_URL in .env
- Verify database exists: `psql -U postgres -l | grep carecloud`

### Migration Error

```
alembic.exc.CommandError: Can't locate revision identified by
```

- Reset migrations: `alembic downgrade base` (caution: deletes data)
- Run migrations again: `alembic upgrade head`

### API Connection Error (Frontend)

```
Failed to connect to http://localhost:8000
```

- Check backend is running: `python -m uvicorn app.main:app --reload`
- Verify VITE_API_BASE_URL in frontend .env
- Check CORS_ORIGINS in backend config

### Vapi Webhook Not Reaching Backend

```
Webhook request failed / timeout
```

- Ensure ngrok is running: `ngrok http 8000`
- Update Vapi webhook URL with new ngrok URL
- Check ngrok status: `http://127.0.0.1:4040`
- Verify backend is accessible: `curl -I https://<ngrok-url>/health`

### Test Failures

```
pytest fails with database errors
```

- Ensure test database is clean
- Check PostgreSQL is running
- Run migrations: `alembic upgrade head`

## Next Steps / Future Enhancements

1. **HIPAA Compliance**
   - Implement encryption at rest
   - Add audit logging
   - Implement access controls
   - Conduct compliance audit

2. **High Availability**
   - PostgreSQL replication
   - Multiple backend instances
   - Load balancer configuration
   - Connection pooling

3. **Advanced Features**
   - Medication tracking
   - Appointment scheduling
   - Insurance verification
   - Document storage (medical records)

4. **Monitoring**
   - Application performance monitoring (APM)
   - Error tracking (Sentry)
   - Health metrics (Prometheus)
   - Distributed tracing

5. **Mobile App**
   - iOS/Android native apps
   - Offline capabilities
   - Push notifications

## Contributing

Contributions are welcome. Please ensure:

- Code passes linting and tests
- New features include tests
- Documentation is updated
- No secrets are committed

## License

[Specify your license here]

## Support

For issues or questions:

1. Check the Troubleshooting section
2. Review the API documentation at `/docs`
3. Check test files for usage examples
4. Review design decision section for architectural context

---
