
<script setup>
import { ref, onMounted, computed } from 'vue'

const emit = defineEmits(['logout'])

const section = ref('overview')
const treks = ref([])
const error = ref('')
const message = ref('')

const participants = ref([])
const selectedTrek = ref('')
const editingTrek = ref(null)


const totalTrekkers = computed(() => {
    return treks.value.reduce((total, trek) => total + trek.registered_trekkers, 0)
})

const openTreks = computed(() => {
    return treks.value.filter(trek => trek.status === 'Open').length
})

const completedTreks = computed(() => {
    return treks.value.filter(trek => trek.progress_status === 'Completed').length
})

async function getTreks() {
    const token = sessionStorage.getItem('access_token')

    try {
        const response = await fetch('http://127.0.0.1:5000/api/staff/treks', {
            headers: {
                'Authorization': 'Bearer ' + token
            }
        })

        const data = await response.json()

        if (!response.ok) {
            error.value = data.message || 'Failed to load treks'
            return
        }

        treks.value = data
    } catch {
        error.value = 'Unable to connect to server'
    }
}

async function updateSlots(trek) {
    const token = sessionStorage.getItem('access_token')

    try {
        const response = await fetch(`http://127.0.0.1:5000/api/staff/treks/${trek.trek_id}/slots`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': 'Bearer ' + token
            },
            body: JSON.stringify({
                available_slots: Number(trek.available_slots)
            })
        })

        const data = await response.json()

        if (!response.ok) {
            message.value = data.message || 'Failed to update slots'
            return
        }

        message.value = 'Available slots updated successfully!'
    } catch {
        message.value = 'Unable to connect to server'
    }
}

async function updateStatus(trek) {
    const token = sessionStorage.getItem('access_token')

    try {
        const response = await fetch(`http://127.0.0.1:5000/api/staff/treks/${trek.trek_id}/status`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': 'Bearer ' + token
            },
            body: JSON.stringify({
                status: trek.status
            })
        })

        const data = await response.json()

        if (!response.ok) {
            message.value = data.message || 'Failed to update status'
            return
        }

        message.value = 'Trek status updated successfully!'
    } catch {
        message.value = 'Unable to connect to server'
    }
}

onMounted(() => {
    getTreks()
})



async function updateProgress(trek) {
    const token = sessionStorage.getItem('access_token')

    try {
        const response = await fetch(`http://127.0.0.1:5000/api/staff/treks/${trek.trek_id}/progress`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': 'Bearer ' + token
            },
            body: JSON.stringify({
                progress_status: trek.progress_status
            })
        })

        const data = await response.json()

        if (!response.ok) {
            message.value = data.message || 'Failed to update progress'
            return
        }

        message.value = 'Trek progress updated successfully!'
    } catch {
        message.value = 'Unable to connect to server'
    }
}



async function getParticipants(trek_id) {
    const token = sessionStorage.getItem('access_token')

    try {
        const response = await fetch(`http://127.0.0.1:5000/api/staff/treks/${trek_id}/participants`, {
            headers: {
                'Authorization': 'Bearer ' + token
            }
        })

        const data = await response.json()

        if (!response.ok) {
            message.value = data.message || 'Failed to load participants'
            return
        }

        participants.value = data
        selectedTrek.value = trek_id
    } catch {
        message.value = 'Unable to connect to server'
    }
}


</script>


<template>
    <div class="staff-dashboard">

        <aside class="staff-sidebar">
            <h2>Trek Manager</h2>

            <nav>
                <a class="nav-link" @click="section = 'overview'">Overview</a>
                <a class="nav-link" @click="section = 'treks'">My Treks</a>
                <a class="nav-link" @click="section = 'participants'">Participants</a>
            </nav>
        </aside>

        <main class="staff-main">

            <header class="staff-header d-flex justify-content-between align-items-center">
                <div>
                    <h1>Staff Dashboard</h1>
                    <p>Manage your assigned treks and participants.</p>
                </div>
                <button class="btn btn-danger" @click="emit('logout')">Logout</button>
            </header>

            <section v-if="section === 'overview'" class="card p-4 mb-4">

                <h2>Overview</h2>
                <p>Welcome to your Trek Staff Dashboard!</p>

                <div class="staff-stats">

                    <div class="staff-stat-card">
                        <h3>Assigned Treks</h3>
                        <h1>{{ treks.length }}</h1>
                    </div>

                    <div class="staff-stat-card">
                        <h3>Registered Trekkers</h3>
                        <h1>{{ totalTrekkers }}</h1>
                    </div>

                    <div class="staff-stat-card">
                        <h3>Open Treks</h3>
                        <h1>{{ openTreks }}</h1>
                    </div>

                    <div class="staff-stat-card">
                        <h3>Completed Treks</h3>
                        <h1>{{ completedTreks }}</h1>
                    </div>

                </div>
            </section>

            <section v-if="section === 'treks'" class="card p-4 mb-4">

                <h2>My Assigned Treks</h2>

                <p v-if="error" class="text-danger">{{ error }}</p>

                <div class="table-responsive">
                    <table class="table table-striped table-bordered table-hover align-middle">
                        <thead class="table-dark">
                            <tr>
                                <th>Trek Name</th>
                                <th>Location</th>
                                <th>Difficulty</th>
                                <th>Duration</th>
                                <th>Available Slots</th>
                                <th>Registered Trekkers</th>
                                <th>Status</th>
                                <th>Progress</th>
                                <th>Action</th>
                            </tr>
                        </thead>
                        <tbody>
                            <template v-for="trek in treks" :key="trek.trek_id">
                                <tr>
                                    <td>{{ trek.trek_name }}</td>
                                    <td>{{ trek.location }}</td>
                                    <td>{{ trek.difficulty }}</td>
                                    <td>{{ trek.duration }} days</td>
                                    <td>{{ trek.available_slots }}</td>
                                    <td>{{ trek.registered_trekkers }}</td>
                                    <td>{{ trek.status }}</td>
                                    <td>{{ trek.progress_status }}</td>
                                    <td>
                                        <button class="btn btn-primary btn-sm" @click="editingTrek = editingTrek === trek.trek_id ? null : trek.trek_id">
                                            {{ editingTrek === trek.trek_id ? 'Close' : 'Edit' }}
                                        </button>
                                    </td>
                                </tr>
                                <tr v-if="editingTrek === trek.trek_id">
                                    <td colspan="9">
                                        <div class="row g-3">
                                            <div class="col-md-4">
                                                <label class="form-label">Available Slots</label>
                                                <input type="number" v-model.number="trek.available_slots" min="0" class="form-control">
                                                <button class="btn btn-success btn-sm mt-2" @click="updateSlots(trek)">Update Slots</button>
                                            </div>
                                            <div class="col-md-4">
                                                <label class="form-label">Trek Status</label>
                                                <select v-model="trek.status" class="form-select">
                                                    <option value="Open">Open</option>
                                                    <option value="Closed">Closed</option>
                                                </select>
                                                <button class="btn btn-primary btn-sm mt-2" @click="updateStatus(trek)">Update Status</button>
                                            </div>
                                            <div class="col-md-4">
                                                <label class="form-label">Trek Progress</label>
                                                <select v-model="trek.progress_status" class="form-select">
                                                    <option value="Not Started">Not Started</option>
                                                    <option value="Started">Started</option>
                                                    <option value="Ongoing">Ongoing</option>
                                                    <option value="Completed">Completed</option>
                                                </select>
                                                <button class="btn btn-primary btn-sm mt-2" @click="updateProgress(trek)">Update Progress</button>
                                            </div>
                                        </div>
                                        <p class="mt-3 mb-0">{{ message }}</p>
                                    </td>
                                </tr>
                            </template>
                        </tbody>
                    </table>
                </div>

                <p v-if="treks.length === 0 && !error" class="text-muted">
                    No assigned treks found.
                </p>
            </section>

            <section v-if="section === 'participants'" class="card p-4 mb-4">

                <h2>Participants</h2>

                <div class="table-responsive">
                    <table class="table table-striped table-bordered table-hover align-middle">
                        <thead class="table-dark">
                            <tr>
                                <th>Trek ID</th>
                                <th>Trek Name</th>
                                <th>Location</th>
                                <th>Participants</th>
                                <th>Action</th>
                            </tr>
                        </thead>
                        <tbody>
                            <tr v-for="trek in treks" :key="trek.trek_id">
                                <td>{{ trek.trek_id }}</td>
                                <td>{{ trek.trek_name }}</td>
                                <td>{{ trek.location }}</td>
                                <td>{{ trek.registered_trekkers }}</td>
                                <td>
                                    <button class="btn btn-primary btn-sm" @click="getParticipants(trek.trek_id)">
                                        View Participants
                                    </button>
                                </td>
                            </tr>
                        </tbody>
                    </table>
                </div>

                <div v-if="selectedTrek !== ''" class="card p-4 mt-3">

                    <h3>Registered Trekkers</h3>

                    <p v-if="participants.length === 0" class="text-muted">
                        No participants registered yet.
                    </p>

                    <div v-for="person in participants" :key="person.user_id" class="border rounded p-3 mb-3">
                        <p>Name: {{ person.name }}</p>
                        <p>Email: {{ person.email }}</p>
                        <p>Booking Date: {{ person.booking_date }}</p>
                        <p>Booking Status: {{ person.booking_status }}</p>
                        <hr>
                    </div>
                </div>
            </section>

        </main>

    </div>
</template>
