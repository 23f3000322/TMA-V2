
<script setup>
import { ref, onMounted, computed } from 'vue'

const section = ref('overview')
const treks = ref([])
const error = ref('')
const message = ref('')

const participants = ref([])
const selectedTrek = ref('')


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
                <a @click="section = 'overview'">Overview</a>
                <a @click="section = 'treks'">My Treks</a>
                <a @click="section = 'participants'">Participants</a>
            </nav>
        </aside>

        <main class="staff-main">

            <header class="staff-header">
                <div>
                    <h1>Staff Dashboard</h1>
                    <p>Manage your assigned treks and participants.</p>
                </div>
            </header>

<section v-if="section === 'overview'">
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

            <section v-if="section === 'treks'">
                <h2>My Assigned Treks</h2>

                <p v-if="error">{{ error }}</p>

                <div v-for="trek in treks" :key="trek.trek_id">
                    <h3>{{ trek.trek_name }}</h3>
                    <p>Location: {{ trek.location }}</p>
                    <p>Difficulty: {{ trek.difficulty }}</p>
                    <p>Duration: {{ trek.duration }} days</p>
                    <p>Available Slots: {{ trek.available_slots }}</p>

                    <input type="number" v-model.number="trek.available_slots" min="0">
                    <button @click="updateSlots(trek)">Update Slots</button>

                    <p>Registered Trekkers: {{ trek.registered_trekkers }}</p>
                    <p>Status: {{ trek.status }}</p>

                    <label>Trek Status:</label>
                    <select v-model="trek.status">
                        <option value="Open">Open</option>
                        <option value="Closed">Closed</option>
                    </select>

                    <button @click="updateStatus(trek)">Update Status</button>

<div>
    <label>Trek Progress:</label>

    <select v-model="trek.progress_status">
        <option value="Not Started">Not Started</option>
        <option value="Started">Started</option>
        <option value="Ongoing">Ongoing</option>
        <option value="Completed">Completed</option>
    </select>

    <button @click="updateProgress(trek)">Update Progress</button>
</div>

<p>{{ message }}</p>

                    <p>{{ message }}</p>
                </div>

                <p v-if="treks.length === 0 && !error">
                    No assigned treks found.
                </p>
            </section>


<section v-if="section === 'participants'">
    <h2>Participants</h2>

    <div v-for="trek in treks" :key="trek.trek_id">
        <h3>{{ trek.trek_name }}</h3>
        <button @click="getParticipants(trek.trek_id)">
            View Participants
        </button>
    </div>

    <div v-if="selectedTrek !== ''">
        <h3>Registered Trekkers</h3>

        <p v-if="participants.length === 0">
            No participants registered yet.
        </p>

        <div v-for="person in participants" :key="person.user_id">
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
