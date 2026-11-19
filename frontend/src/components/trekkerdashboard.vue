
<script setup>
import { ref, onMounted, computed } from 'vue'

const section = ref('overview')
const profile = ref(null)
const error = ref('')
const message = ref('')
const loading = ref(false)

const emit = defineEmits(['logout'])


const treks = ref([])
const selectedTrek = ref(null)

const searchQuery = ref('')
const searchDifficulty = ref('')
const searchLocation = ref('')
const searchDuration = ref('')


const bookingMessage = ref('')

const bookings = ref([])
const exportMessage = ref('')
const exportError = ref('')
const exportLoading = ref(false)
const activeBookings = computed(() => {
    return bookings.value.filter(booking => booking.booking_status === 'Booked')
})

const totalBookings = computed(() => bookings.value.length)

const cancelledBookings = computed(() => {
    return bookings.value.filter(booking => booking.booking_status === 'Cancelled').length
})

const completedBookings = computed(() => {
    return bookings.value.filter(booking => booking.booking_status === 'Completed').length
})

async function getTreks() {
    error.value = ''

    const token = sessionStorage.getItem('access_token')

    try {
        const response = await fetch('http://127.0.0.1:5000/api/trekker/treks', {
            headers: {
                'Authorization': 'Bearer ' + token
            }
        })

        const data = await response.json()

        if (!response.ok) {
            error.value = data.message || 'Unable to load treks'
            return
        }

        treks.value = data

    } catch (err) {
        error.value = 'Unable to connect to server'
    }
}

async function searchTreks() {
    error.value = ''

    const token = sessionStorage.getItem('access_token')

    let url = 'http://127.0.0.1:5000/api/trekker/search?'

    url += 'q=' + encodeURIComponent(searchQuery.value)
    url += '&difficulty=' + encodeURIComponent(searchDifficulty.value)
    url += '&location=' + encodeURIComponent(searchLocation.value)
    url += '&duration=' + encodeURIComponent(searchDuration.value)

    try {
        const response = await fetch(url, {
            headers: {
                'Authorization': 'Bearer ' + token
            }
        })

        const data = await response.json()

        if (!response.ok) {
            error.value = data.message || 'Unable to search treks'
            return
        }

        treks.value = data

    } catch (err) {
        error.value = 'Unable to connect to server'
    }
}


function viewTrekDetails(trek) {
    selectedTrek.value = trek
}

function backToTrekList() {
    selectedTrek.value = null
}


async function bookTrek(trek_id) {
    error.value = ''
    bookingMessage.value = ''

    const token = sessionStorage.getItem('access_token')

    try {
        const response = await fetch('http://127.0.0.1:5000/api/trekker/book/' + trek_id, {
            method: 'POST',
            headers: {
                'Authorization': 'Bearer ' + token
            }
        })

        const data = await response.json()

        if (!response.ok) {
            error.value = data.message || 'Unable to book trek'
            return
        }

        bookingMessage.value = data.message || 'Trek booked successfully'

        await searchTreks()

    } catch (err) {
        error.value = 'Unable to connect to server'
    }
}



async function getBookings() {
    error.value = ''

    const token = sessionStorage.getItem('access_token')

    try {
        const response = await fetch('http://127.0.0.1:5000/api/trekker/bookings', {
            headers: {
                'Authorization': 'Bearer ' + token
            }
        })

        const data = await response.json()

        if (!response.ok) {
            error.value = data.message || 'Unable to load bookings'
            return
        }

        bookings.value = data

    } catch (err) {
        error.value = 'Unable to connect to server'
    }
}




async function exportHistory() {
    exportMessage.value = ''
    exportError.value = ''
    exportLoading.value = true

    const token = sessionStorage.getItem('access_token')

    try {
        const response = await fetch('http://127.0.0.1:5000/api/trekker/export-history', {
            method: 'POST',
            headers: {
                'Authorization': 'Bearer ' + token
            }
        })

        const data = await response.json()

        if (!response.ok) {
            exportError.value = data.message || 'Unable to request history export'
            return
        }

        exportMessage.value = data.message || 'Export requested. You will receive the CSV by email when it is ready.'

    } catch (err) {
        exportError.value = 'Unable to connect to server'
    } finally {
        exportLoading.value = false
    }
}


async function cancelBooking(booking_id) {
    error.value = ''
    message.value = ''

    const token = sessionStorage.getItem('access_token')

    try {
        const response = await fetch('http://127.0.0.1:5000/api/trekker/bookings/' + booking_id + '/cancel', {
            method: 'PUT',
            headers: {
                'Authorization': 'Bearer ' + token
            }
        })

        const data = await response.json()

        if (!response.ok) {
            error.value = data.message || 'Unable to cancel booking'
            return
        }

        message.value = data.message || 'Booking cancelled successfully'

        await getBookings()

    } catch (err) {
        error.value = 'Unable to connect to server'
    }
}



async function getProfile() {
    error.value = ''

    const token = sessionStorage.getItem('access_token')

    try {
        const response = await fetch('http://127.0.0.1:5000/api/trekker/profile', {
            headers: {
                'Authorization': 'Bearer ' + token
            }
        })

        const data = await response.json()

        if (!response.ok) {
            error.value = data.message || 'Unable to load profile'
            return
        }

        profile.value = data
    } catch (err) {
        error.value = 'Unable to connect to server'
    }
}

async function updateProfile() {
    error.value = ''
    message.value = ''

    const token = sessionStorage.getItem('access_token')

    loading.value = true

    try {
        const response = await fetch('http://127.0.0.1:5000/api/trekker/profile', {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': 'Bearer ' + token
            },
            body: JSON.stringify({
                name: profile.value.name,
                email: profile.value.email,
                phone: profile.value.phone,
                age: profile.value.age,
                gender: profile.value.gender
            })
        })

        const data = await response.json()

        if (!response.ok) {
            error.value = data.message || 'Unable to update profile'
            return
        }

        await getProfile()
        message.value = data.message || 'Profile updated successfully'

    } catch (err) {
        error.value = 'Unable to connect to server'
    } finally {
        loading.value = false
    }
}

onMounted(getProfile)
</script>

<template>
    <div class="trekker-layout">
        <aside class="trekker-sidebar">
            <h2>Trek Manager</h2>

            <ul>
                <li class="nav-item" @click="section = 'overview'; getBookings()">Overview</li>
                <li class="nav-item" @click="section = 'profile'">My Profile</li>
                <li class="nav-item" @click="section = 'treks'; getTreks()">Browse Treks</li>
                <li class="nav-item" @click="section = 'bookings'; getBookings()">My Bookings</li>
                <li class="nav-item" @click="section = 'history'; getBookings()">Booking History</li>
            </ul>
        </aside>

        <main class="trekker-main">
            <div class="trekker-header">
                <h1>Trekker Dashboard</h1>
                <p>Explore treks and manage your bookings.</p>
            </div>

            <div class="trekker-content">

                <div v-if="section === 'overview'">
                    <h2>Overview</h2>

                    <p>Welcome to your Trekker Dashboard!</p>

                    <div class="card">
                        <h3>Total Bookings</h3>
                        <h2>{{ totalBookings }}</h2>
                    </div>

                    <div class="card">
                        <h3>Active Bookings</h3>
                        <h2>{{ activeBookings.length }}</h2>
                    </div>

                    <div class="card">
                        <h3>Cancelled Bookings</h3>
                        <h2>{{ cancelledBookings }}</h2>
                    </div>

                    <div class="card">
                        <h3>Completed Bookings</h3>
                        <h2>{{ completedBookings }}</h2>
                    </div>
                </div>

                <div v-if="section === 'profile'" class="profile-section">
                    <h2>My Profile</h2>

                    <p v-if="error" class="error text-danger">{{ error }}</p>
                    <p v-if="message" class="success text-success">{{ message }}</p>

                    <div v-if="profile" class="profile-form">

                        <label class="form-label">Username</label>
                        <input v-model="profile.username" class="form-control" disabled>

                        <label class="form-label">Name</label>
                        <input v-model="profile.name" class="form-control" type="text">

                        <label class="form-label">Email</label>
                        <input v-model="profile.email" class="form-control" type="email">

                        <label class="form-label">Phone</label>
                        <input v-model="profile.phone" class="form-control" type="text">

                        <label class="form-label">Age</label>
                        <input v-model.number="profile.age" class="form-control" type="number">

                        <label class="form-label">Gender</label>
                        <select v-model="profile.gender" class="form-select">
                            <option value="Male">Male</option>
                            <option value="Female">Female</option>
                            <option value="Other">Other</option>
                        </select>

                        <label class="form-label">Role</label>
                        <input v-model="profile.role" class="form-control" disabled>

                        <button class="btn btn-success" @click="updateProfile" :disabled="loading">
                            {{ loading ? 'Updating...' : 'Update Profile' }}
                        </button>

                    </div>
                </div>

                <div v-if="section === 'treks'" class="browse-treks-section">
                    <h2>Browse Treks</h2>

                    <p v-if="error" class="error text-danger">{{ error }}</p>

                    <div class="mb-3">
                        <input v-model="searchQuery" class="form-control mb-2" placeholder="Search trek name">

                        <select v-model="searchDifficulty" class="form-select mb-2">
                            <option value="">All Difficulties</option>
                            <option value="Easy">Easy</option>
                            <option value="Moderate">Moderate</option>
                            <option value="Hard">Hard</option>
                        </select>

                        <input v-model="searchLocation" class="form-control mb-2" placeholder="Enter location">

                        <input v-model="searchDuration" class="form-control mb-2" type="number" placeholder="Duration in days">

                        <button class="btn btn-primary me-2 mb-2" @click="searchTreks">Search</button>
                        <button class="btn btn-secondary mb-2" @click="getTreks">Show All Treks</button>

                        <p v-if="bookingMessage" class="success text-success">{{ bookingMessage }}</p>
                        <p v-if="error" class="error text-danger">{{ error }}</p>
                    </div>

                    <div v-if="!selectedTrek" class="table-responsive">
                        <table class="table table-bordered table-hover align-middle">
                            <thead>
                                <tr>
                                    <th>Trek Name</th>
                                    <th>Action</th>
                                </tr>
                            </thead>
                            <tbody>
                                <tr v-for="trek in treks" :key="trek.trek_id">
                                    <td>{{ trek.trek_name }}</td>
                                    <td>
                                        <button class="btn btn-primary btn-sm" @click="viewTrekDetails(trek)">
                                            View Details
                                        </button>
                                    </td>
                                </tr>
                            </tbody>
                        </table>
                    </div>

                    <div v-if="selectedTrek" class="card p-4 mb-3">
                        <h3>{{ selectedTrek.trek_name }}</h3>
                        <p>Location: {{ selectedTrek.location }}</p>
                        <p>Difficulty: {{ selectedTrek.difficulty }}</p>
                        <p>Duration: {{ selectedTrek.duration }} days</p>
                        <p>Available Slots: {{ selectedTrek.available_slots }}</p>
                        <p>Start Date: {{ selectedTrek.start_date }}</p>
                        <p>End Date: {{ selectedTrek.end_date }}</p>
                        <p>Description: {{ selectedTrek.trek_description }}</p>

                        <div class="d-flex gap-2">
                            <button class="btn btn-success" @click="bookTrek(selectedTrek.trek_id)">
                                Book Trek
                            </button>
                            <button class="btn btn-secondary" @click="backToTrekList">
                                Back
                            </button>
                        </div>
                    </div>

                    <p v-if="treks.length === 0 && !error && !selectedTrek" class="text-muted">No matching treks found.</p>
                </div>

                <div v-if="section === 'bookings'">
                    <h2>My Bookings</h2>

                    <p v-if="error" class="error text-danger">{{ error }}</p>

                    <div v-for="booking in activeBookings" :key="booking.booking_id" class="card p-3 mb-3">
                        <h3>{{ booking.trek_name }}</h3>

                        <p>Booking ID: {{ booking.booking_id }}</p>
                        <p>Location: {{ booking.location }}</p>
                        <p>Difficulty: {{ booking.difficulty }}</p>
                        <p>Duration: {{ booking.duration }} days</p>
                        <p>Booking Date: {{ booking.booking_date }}</p>
                        <p>Booking Status: {{ booking.booking_status }}</p>
                        <p>Trek Status: {{ booking.trek_status }}</p>
                        <p>Progress: {{ booking.progress_status }}</p>

                        <button
                            v-if="booking.booking_status === 'Booked'"
                            class="btn btn-danger btn-sm"
                            @click="cancelBooking(booking.booking_id)"
                        >
                            Cancel Booking
                        </button>
                    </div>

                    <p v-if="activeBookings.length === 0 && !error" class="text-muted">
                        You have no active bookings.
                    </p>
                </div>

                <div v-if="section === 'history'">
                    <h2>Booking History</h2>

                    <button class="btn btn-primary mb-3" @click="exportHistory" :disabled="exportLoading">
                        {{ exportLoading ? 'Preparing Export...' : 'Export History (CSV)' }}
                    </button>

                    <p v-if="exportMessage" class="text-success">{{ exportMessage }}</p>
                    <p v-if="exportError" class="text-danger">{{ exportError }}</p>
                    <p v-if="error" class="error text-danger">{{ error }}</p>

                    <div v-for="booking in bookings" :key="booking.booking_id" class="card p-3 mb-3">
                        <h3>{{ booking.trek_name }}</h3>

                        <p>Booking ID: {{ booking.booking_id }}</p>
                        <p>Location: {{ booking.location }}</p>
                        <p>Booking Date: {{ booking.booking_date }}</p>
                        <p>Booking Status: {{ booking.booking_status }}</p>
                        <p>Trek Status: {{ booking.trek_status }}</p>
                        <p>Progress: {{ booking.progress_status }}</p>
                    </div>

                    <p v-if="bookings.length === 0 && !error" class="text-muted">
                        No booking history available.
                    </p>
                </div>

            </div>
        </main>
    </div>
</template>
