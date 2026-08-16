"""Initial migration - create patients table

Revision ID: 001
Revises: 
Create Date: 2024-01-01 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '001_initial'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create the patients table
    op.create_table(
        'patients',
        sa.Column('patient_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('first_name', sa.String(255), nullable=False),
        sa.Column('last_name', sa.String(255), nullable=False),
        sa.Column('date_of_birth', sa.Date(), nullable=False),
        sa.Column('sex', sa.Enum('male', 'female', 'other', 'prefer_not_to_say', name='sexenum'), nullable=False),
        sa.Column('phone_number', sa.String(20), nullable=False),
        sa.Column('street_address', sa.String(255), nullable=False),
        sa.Column('city', sa.String(100), nullable=False),
        sa.Column('state', sa.String(2), nullable=False),
        sa.Column('zip_code', sa.String(10), nullable=False),
        sa.Column('apartment_suite', sa.String(50), nullable=True),
        sa.Column('email', sa.String(255), nullable=True),
        sa.Column('insurance_provider', sa.String(255), nullable=True),
        sa.Column('insurance_member_id', sa.String(255), nullable=True),
        sa.Column('preferred_language', sa.String(50), nullable=True),
        sa.Column('emergency_contact_name', sa.String(255), nullable=True),
        sa.Column('emergency_contact_phone', sa.String(20), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('deleted_at', sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint('patient_id'),
        sa.UniqueConstraint('patient_id'),
    )
    
    # Create indexes
    op.create_index('idx_patient_phone_number', 'patients', ['phone_number'])
    op.create_index('idx_patient_deleted_at', 'patients', ['deleted_at'])
    op.create_index('idx_patient_created_at', 'patients', ['created_at'])


def downgrade() -> None:
    # Drop indexes
    op.drop_index('idx_patient_created_at', table_name='patients')
    op.drop_index('idx_patient_deleted_at', table_name='patients')
    op.drop_index('idx_patient_phone_number', table_name='patients')
    
    # Drop table
    op.drop_table('patients')
