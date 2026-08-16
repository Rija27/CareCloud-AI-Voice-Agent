import { useState } from "react";
import apiClient, { Patient } from "@/api/client";

interface PatientDetailProps {
  patient: Patient;
  onBack: () => void;
  onUpdate: () => void;
}

export const PatientDetail: React.FC<PatientDetailProps> = ({
  patient,
  onBack,
  onUpdate,
}) => {
  const [isEditing, setIsEditing] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [formData, setFormData] = useState({ ...patient });

  const handleInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const { name, value } = e.target;
    setFormData((prev: Patient) => ({
      ...prev,
      [name]: value,
    }));
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      setError(null);
      const updatedFields = Object.keys(formData).reduce((acc: any, key) => {
        if (formData[key as keyof Patient] !== patient[key as keyof Patient]) {
          acc[key] = formData[key as keyof Patient];
        }
        return acc;
      }, {});

      if (Object.keys(updatedFields).length === 0) {
        setIsEditing(false);
        return;
      }

      const response = await apiClient.updatePatient(
        patient.patient_id,
        updatedFields,
      );
      if (response.success) {
        onUpdate();
        setIsEditing(false);
      } else {
        setError(response.message || "Failed to update patient");
      }
    } catch (err: any) {
      setError(err.message || "An error occurred");
    }
  };

  const handleDelete = async () => {
    if (!window.confirm("Are you sure you want to delete this patient?")) {
      return;
    }

    try {
      setError(null);
      const response = await apiClient.deletePatient(patient.patient_id);
      if (response.success) {
        onBack();
      } else {
        setError(response.message || "Failed to delete patient");
      }
    } catch (err: any) {
      setError(err.message || "An error occurred");
    }
  };

  return (
    <div className="card max-w-2xl mx-auto">
      <div className="flex justify-between items-center mb-6">
        <h2 className="text-2xl font-bold">
          {patient.first_name} {patient.last_name}
        </h2>
        <button onClick={onBack} className="btn-secondary">
          Back
        </button>
      </div>

      {error && (
        <div className="bg-red-50 border border-red-200 rounded p-4 mb-6">
          <p className="text-red-800">{error}</p>
        </div>
      )}

      {isEditing ? (
        <form onSubmit={handleSubmit}>
          <div className="grid grid-cols-2 gap-4 mb-6">
            <div>
              <label className="form-label">First Name</label>
              <input
                type="text"
                name="first_name"
                value={formData.first_name}
                onChange={handleInputChange}
                className="form-input"
              />
            </div>
            <div>
              <label className="form-label">Last Name</label>
              <input
                type="text"
                name="last_name"
                value={formData.last_name}
                onChange={handleInputChange}
                className="form-input"
              />
            </div>
            <div>
              <label className="form-label">Date of Birth</label>
              <input
                type="date"
                name="date_of_birth"
                value={formData.date_of_birth}
                onChange={handleInputChange}
                className="form-input"
              />
            </div>
            <div>
              <label className="form-label">Sex</label>
              <input
                type="text"
                name="sex"
                value={formData.sex}
                onChange={handleInputChange}
                className="form-input"
              />
            </div>
            <div>
              <label className="form-label">Phone Number</label>
              <input
                type="tel"
                name="phone_number"
                value={formData.phone_number}
                onChange={handleInputChange}
                className="form-input"
              />
            </div>
            <div>
              <label className="form-label">Email</label>
              <input
                type="email"
                name="email"
                value={formData.email || ""}
                onChange={handleInputChange}
                className="form-input"
              />
            </div>
            <div>
              <label className="form-label">Street Address</label>
              <input
                type="text"
                name="street_address"
                value={formData.street_address}
                onChange={handleInputChange}
                className="form-input"
              />
            </div>
            <div>
              <label className="form-label">City</label>
              <input
                type="text"
                name="city"
                value={formData.city}
                onChange={handleInputChange}
                className="form-input"
              />
            </div>
            <div>
              <label className="form-label">State</label>
              <input
                type="text"
                name="state"
                value={formData.state}
                onChange={handleInputChange}
                className="form-input"
              />
            </div>
            <div>
              <label className="form-label">ZIP Code</label>
              <input
                type="text"
                name="zip_code"
                value={formData.zip_code}
                onChange={handleInputChange}
                className="form-input"
              />
            </div>
          </div>

          <div className="flex gap-2">
            <button type="submit" className="btn-primary">
              Save Changes
            </button>
            <button
              type="button"
              onClick={() => {
                setIsEditing(false);
                setFormData(patient);
              }}
              className="btn-secondary"
            >
              Cancel
            </button>
          </div>
        </form>
      ) : (
        <div>
          <div className="grid grid-cols-2 gap-4 mb-6">
            <div>
              <p className="text-sm text-gray-500">First Name</p>
              <p className="font-medium">{patient.first_name}</p>
            </div>
            <div>
              <p className="text-sm text-gray-500">Last Name</p>
              <p className="font-medium">{patient.last_name}</p>
            </div>
            <div>
              <p className="text-sm text-gray-500">Date of Birth</p>
              <p className="font-medium">{patient.date_of_birth}</p>
            </div>
            <div>
              <p className="text-sm text-gray-500">Sex</p>
              <p className="font-medium">{patient.sex}</p>
            </div>
            <div>
              <p className="text-sm text-gray-500">Phone Number</p>
              <p className="font-medium">{patient.phone_number}</p>
            </div>
            <div>
              <p className="text-sm text-gray-500">Email</p>
              <p className="font-medium">{patient.email || "Not provided"}</p>
            </div>
            <div>
              <p className="text-sm text-gray-500">Street Address</p>
              <p className="font-medium">{patient.street_address}</p>
            </div>
            <div>
              <p className="text-sm text-gray-500">City</p>
              <p className="font-medium">{patient.city}</p>
            </div>
            <div>
              <p className="text-sm text-gray-500">State</p>
              <p className="font-medium">{patient.state}</p>
            </div>
            <div>
              <p className="text-sm text-gray-500">ZIP Code</p>
              <p className="font-medium">{patient.zip_code}</p>
            </div>
            {patient.insurance_provider && (
              <div>
                <p className="text-sm text-gray-500">Insurance Provider</p>
                <p className="font-medium">{patient.insurance_provider}</p>
              </div>
            )}
            {patient.emergency_contact_name && (
              <div>
                <p className="text-sm text-gray-500">Emergency Contact</p>
                <p className="font-medium">{patient.emergency_contact_name}</p>
              </div>
            )}
          </div>

          <p className="text-xs text-gray-500 mb-6">
            Created: {new Date(patient.created_at).toLocaleString()} | Updated:{" "}
            {new Date(patient.updated_at).toLocaleString()}
          </p>

          <div className="flex gap-2">
            <button onClick={() => setIsEditing(true)} className="btn-primary">
              Edit
            </button>
            <button onClick={handleDelete} className="btn-danger">
              Delete
            </button>
          </div>
        </div>
      )}
    </div>
  );
};
