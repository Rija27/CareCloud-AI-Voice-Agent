import axios, { AxiosInstance } from 'axios'

interface Patient {
    patient_id: string
    first_name: string
    last_name: string
    date_of_birth: string
    sex: string
    phone_number: string
    street_address: string
    city: string
    state: string
    zip_code: string
    apartment_suite?: string
    email?: string
    insurance_provider?: string
    insurance_member_id?: string
    preferred_language?: string
    emergency_contact_name?: string
    emergency_contact_phone?: string
    created_at: string
    updated_at: string
}

interface PatientCreateRequest {
    first_name: string
    last_name: string
    date_of_birth: string
    sex: string
    phone_number: string
    street_address: string
    city: string
    state: string
    zip_code: string
    apartment_suite?: string
    email?: string
    insurance_provider?: string
    insurance_member_id?: string
    preferred_language?: string
    emergency_contact_name?: string
    emergency_contact_phone?: string
}

interface PatientUpdateRequest {
    [key: string]: any
}

interface APIResponse<T> {
    success: boolean
    data?: T
    message?: string
    error?: { code: string }
}

interface PatientsListResponse {
    success: boolean
    data: Patient[]
    message?: string
    total: number
}

class ApiClient {
    private client: AxiosInstance

    constructor() {
        const baseURL = (import.meta.env.VITE_API_BASE_URL as string) || 'http://localhost:8000'
        this.client = axios.create({
            baseURL,
            headers: {
                'Content-Type': 'application/json',
            },
        })
    }

    async getHealth(): Promise<APIResponse<any>> {
        const response = await this.client.get('/health')
        return response.data
    }

    async getPatients(skip: number = 0, limit: number = 100): Promise<PatientsListResponse> {
        const response = await this.client.get('/patients', {
            params: { skip, limit },
        })
        return response.data
    }

    async getPatient(patientId: string): Promise<APIResponse<Patient>> {
        const response = await this.client.get(`/patients/${patientId}`)
        return response.data
    }

    async getPatientByPhone(phoneNumber: string): Promise<APIResponse<Patient>> {
        const response = await this.client.get(`/patients/phone/${phoneNumber}`)
        return response.data
    }

    async createPatient(data: PatientCreateRequest): Promise<APIResponse<Patient>> {
        const response = await this.client.post('/patients', data)
        return response.data
    }

    async updatePatient(patientId: string, data: PatientUpdateRequest): Promise<APIResponse<Patient>> {
        const response = await this.client.put(`/patients/${patientId}`, data)
        return response.data
    }

    async deletePatient(patientId: string): Promise<APIResponse<any>> {
        const response = await this.client.delete(`/patients/${patientId}`)
        return response.data
    }
}

export default new ApiClient()
export type { Patient, PatientCreateRequest, PatientUpdateRequest, APIResponse, PatientsListResponse }
