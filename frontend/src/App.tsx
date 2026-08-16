import { useState, useEffect } from "react";
import { Header } from "@/components/Header";
import { PatientList } from "@/components/PatientList";
import { PatientDetail } from "@/components/PatientDetail";
import { PatientForm } from "@/components/PatientForm";
import apiClient, { Patient } from "@/api/client";

type AppView = "list" | "detail" | "create";

function App() {
  const [view, setView] = useState<AppView>("list");
  const [selectedPatient, setSelectedPatient] = useState<Patient | null>(null);
  const [refreshTrigger, setRefreshTrigger] = useState(0);
  const [appHealthy, setAppHealthy] = useState(false);
  const [healthChecking, setHealthChecking] = useState(true);

  // Check API health on mount
  useEffect(() => {
    const checkHealth = async () => {
      try {
        const response = await apiClient.getHealth();
        setAppHealthy(response.success);
      } catch (err) {
        setAppHealthy(false);
      } finally {
        setHealthChecking(false);
      }
    };

    checkHealth();
  }, []);

  const handleSelectPatient = (patient: Patient) => {
    setSelectedPatient(patient);
    setView("detail");
  };

  const handleBack = () => {
    setSelectedPatient(null);
    setView("list");
    setRefreshTrigger((prev) => prev + 1);
  };

  const handleCreateSuccess = () => {
    setView("list");
    setRefreshTrigger((prev) => prev + 1);
  };

  const handleUpdate = async () => {
    // Refresh the patient data
    if (selectedPatient) {
      try {
        const response = await apiClient.getPatient(selectedPatient.patient_id);
        if (response.success && response.data) {
          setSelectedPatient(response.data);
        }
      } catch (err) {
        console.error("Failed to refresh patient", err);
      }
    }
  };

  if (healthChecking) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <p className="text-lg text-gray-600">Checking API connection...</p>
        </div>
      </div>
    );
  }

  if (!appHealthy) {
    return (
      <div className="min-h-screen bg-red-50">
        <Header title="CareCloud - Connection Error" />
        <div className="max-w-7xl mx-auto px-4 py-12">
          <div className="card bg-red-50 border border-red-200">
            <p className="text-red-800 mb-4">
              Unable to connect to the backend API. Please ensure:
            </p>
            <ul className="list-disc list-inside text-red-700 mb-6">
              <li>PostgreSQL is running</li>
              <li>The FastAPI backend is running on http://localhost:8000</li>
              <li>Database migrations have been executed</li>
            </ul>
            <button
              onClick={() => window.location.reload()}
              className="btn-primary"
            >
              Retry
            </button>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <Header />

      <div className="max-w-7xl mx-auto px-4 py-12">
        {view === "list" && (
          <div>
            <div className="flex justify-between items-center mb-6">
              <h2 className="text-2xl font-bold text-gray-900">Patients</h2>
              <button onClick={() => setView("create")} className="btn-primary">
                + New Patient
              </button>
            </div>
            <PatientList
              key={refreshTrigger}
              onSelectPatient={handleSelectPatient}
            />
          </div>
        )}

        {view === "detail" && selectedPatient && (
          <PatientDetail
            patient={selectedPatient}
            onBack={handleBack}
            onUpdate={handleUpdate}
          />
        )}

        {view === "create" && (
          <PatientForm onSuccess={handleCreateSuccess} onCancel={handleBack} />
        )}
      </div>

      <footer className="bg-gray-100 border-t mt-12 py-6">
        <div className="max-w-7xl mx-auto px-4 text-center text-sm text-gray-600">
          <p>CareCloud Patient Registration System</p>
          <p className="text-xs mt-2">
            API Documentation available at:{" "}
            <a
              href="/docs"
              target="_blank"
              className="text-blue-600 hover:underline"
            >
              /docs
            </a>
          </p>
        </div>
      </footer>
    </div>
  );
}

export default App;
