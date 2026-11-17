
<script setup>
import { ref, onMounted, computed } from 'vue'

const section = ref('overview')
const profile = ref(null)
const error = ref('')
const message = ref('')
const loading = ref(false)


const treks = ref([])

const searchQuery = ref('')
const searchDifficulty = ref('')
const searchLocation = ref('')
const searchDuration = ref('')


const bookingMessage = ref('')

const bookings = ref([])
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
                <li @click="section = 'overview'; getBookings()">Overview</li>
                <li @click="section = 'profile'">My Profile</li>
                <li @click="section = 'treks'; getTreks()">Browse Treks</li>
                <li @click="section = 'bookings'; getBookings()">My Bookings</li>
                <li @click="section = 'history'; getBookings()">Booking History</li>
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

    <div>
        <h3>Total Bookings</h3>
        <h2>{{ totalBookings }}</h2>
    </div>

    <div>
        <h3>Active Bookings</h3>
        <h2>{{ activeBookings.length }}</h2>
    </div>

    <div>
        <h3>Cancelled Bookings</h3>
        <h2>{{ cancelledBookings }}</h2>
    </div>

    <div>
        <h3>Completed Bookings</h3>
        <h2>{{ completedBookings }}</h2>
    </div>
</div>

                <div v-if="section === 'profile'">
                    <h2>My Profile</h2>

                    <p v-if="error" class="error">{{ error }}</p>
                    <p v-if="message" class="success">{{ message }}</p>

                    <div v-if="profile" class="profile-form">

                        <label>Username</label>
                        <input v-model="profile.username" disabled>

                        <label>Name</label>
                        <input v-model="profile.name" type="text">

                        <label>Email</label>
                        <input v-model="profile.email" type="email">

                        <label>Phone</label>
                        <input v-model="profile.phone" type="text">

                        <label>Age</label>
                        <input v-model.number="profile.age" type="number">

                        <label>Gender</label>
                        <select v-model="profile.gender">
                            <option value="Male">Male</option>
                            <option value="Female">Female</option>
                            <option value="Other">Other</option>
                        </select>

                        <label>Role</label>
                        <input v-model="profile.role" disabled>

                        <button @click="updateProfile" :disabled="loading">
                            {{ loading ? 'Updating...' : 'Update Profile' }}
                        </button>

                    </div>
                </div>
<div v-if="section === 'treks'">
    <h2>Browse Treks</h2>

    <p v-if="error" class="error">{{ error }}</p>

    <div>
        <input v-model="searchQuery" placeholder="Search trek name">

        <select v-model="searchDifficulty">
            <option value="">All Difficulties</option>
            <option value="Easy">Easy</option>
            <option value="Moderate">Moderate</option>
            <option value="Hard">Hard</option>
        </select>

        <input v-model="searchLocation" placeholder="Enter location">

        <input v-model="searchDuration" type="number" placeholder="Duration in days">

        <button @click="searchTreks">Search</button>
        <button @click="getTreks">Show All Treks</button>
        <p v-if="bookingMessage" class="success">{{ bookingMessage }}</p>
<p v-if="error" class="error">{{ error }}</p>
    </div>

    <div v-for="trek in treks" :key="trek.trek_id" class="trek-card">
        <h3>{{ trek.trek_name }}</h3>
        <p>Location: {{ trek.location }}</p>
        <p>Difficulty: {{ trek.difficulty }}</p>
        <p>Duration: {{ trek.duration }} days</p>
        <p>Available Slots: {{ trek.available_slots }}</p>
        <p>Start Date: {{ trek.start_date }}</p>
        <p>End Date: {{ trek.end_date }}</p>
        <p>Description: {{ trek.trek_description }}</p>
        <button @click="bookTrek(trek.trek_id)">
    Book Trek
</button>
    </div>

    <p v-if="treks.length === 0 && !error">No matching treks found.</p>
</div>

                <div v-if="section === 'bookings'">
    <h2>My Bookings</h2>

    <p v-if="error" class="error">{{ error }}</p>

    <div v-for="booking in activeBookings" :key="booking.booking_id">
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
    @click="cancelBooking(booking.booking_id)"
>
    Cancel Booking
</button>
    </div>

  <p v-if="activeBookings.length === 0 && !error">
    You have no active bookings.
</p>
</div>

                <div v-if="section === 'history'">
    <h2>Booking History</h2>

    <p v-if="error" class="error">{{ error }}</p>

    <div v-for="booking in bookings" :key="booking.booking_id">
        <h3>{{ booking.trek_name }}</h3>

        <p>Booking ID: {{ booking.booking_id }}</p>
        <p>Location: {{ booking.location }}</p>
        <p>Booking Date: {{ booking.booking_date }}</p>
        <p>Booking Status: {{ booking.booking_status }}</p>
        <p>Trek Status: {{ booking.trek_status }}</p>
        <p>Progress: {{ booking.progress_status }}</p>
    </div>

    <p v-if="bookings.length === 0 && !error">
        No booking history available.
    </p>
</div>

            </div>
        </main>
    </div>
</template>
