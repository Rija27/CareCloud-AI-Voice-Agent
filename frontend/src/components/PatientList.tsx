import { useEffect, useState } from "react";
import apiClient, { Patient } from "@/api/client";

interface PatientListProps {
  onSelectPatient?: (patient: Patient) => void;
}

export const PatientList: React.FC<PatientListProps> = ({
  onSelectPatient,
}) => {
  const [patients, setPatients] = useState<Patient[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const fetchPatients = async () => {
    try {
      setLoading(true);
      setError(null);
      const response = await apiClient.getPatients(0, 100);
      if (response.success) {
        setPatients(response.data || []);
      } else {
        setError(response.message || "Failed to load patients");
      }
    } catch (err: any) {
      setError(err.message || "An error occurred");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchPatients();
  }, []);

  if (loading) {
    return <div className="text-center py-8">Loading patients...</div>;
  }

  if (error) {
    return (
      <div className="bg-red-50 border border-red-200 rounded p-4">
        <p className="text-red-800">Error: {error}</p>
        <button onClick={fetchPatients} className="btn-primary mt-2">
          Retry
        </button>
      </div>
    );
  }

  if (patients.length === 0) {
    return (
      <div className="text-center py-8">
        <p className="text-gray-500">
          No patients found. Create your first patient!
        </p>
      </div>
    );
  }

  return (
    <div className="overflow-x-auto">
      <table className="min-w-full bg-white rounded-lg shadow">
        <thead className="bg-gray-100">
          <tr>
            <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">
              Name
            </th>
            <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">
              DOB
            </th>
            <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">
              Sex
            </th>
            <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">
              Phone
            </th>
            <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">
              City
            </th>
            <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">
              State
            </th>
            <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">
              Created
            </th>
            <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">
              Action
            </th>
          </tr>
        </thead>
        <tbody>
          {patients.map((patient) => (
            <tr key={patient.patient_id} className="border-t hover:bg-gray-50">
              <td className="px-6 py-4 text-sm">
                <button
                  onClick={() => onSelectPatient?.(patient)}
                  className="text-blue-600 hover:underline"
                >
                  {patient.first_name} {patient.last_name}
                </button>
              </td>
              <td className="px-6 py-4 text-sm">{patient.date_of_birth}</td>
              <td className="px-6 py-4 text-sm">{patient.sex}</td>
              <td className="px-6 py-4 text-sm">{patient.phone_number}</td>
              <td className="px-6 py-4 text-sm">{patient.city}</td>
              <td className="px-6 py-4 text-sm">{patient.state}</td>
              <td className="px-6 py-4 text-sm text-gray-500">
                {new Date(patient.created_at).toLocaleDateString()}
              </td>
              <td className="px-6 py-4 text-sm">
                <button
                  onClick={() => onSelectPatient?.(patient)}
                  className="text-blue-600 hover:underline"
                >
                  View
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
};
