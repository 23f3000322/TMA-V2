
<script setup>
import { ref, onMounted } from 'vue'

const stats = ref({
    total_treks: 0,
    total_users: 0,
    total_staff: 0,
    total_bookings: 0
})

const error = ref('')
const activeSection = ref('Dashboard')

const sections = [
    'Dashboard',
    'Manage Treks',
    'Manage Staff',
    'Assign Staff',
    'Manage Users',
    'Bookings',
    'Reports'
]

  /* manage treks*/

const treks = ref([])
const trekError = ref('')

const newTrek = ref({
    trek_name: '',
    location: '',
    difficulty: '',
    trek_description: '',
    duration: '',
    available_slots: '',
    start_date: '',
    end_date: ''
})

const trekMessage = ref('')

const staffMessage = ref('')
const staffError = ref('')

const staff = ref([])
const selectedStaff = ref({})
const assignMessage = ref('')
const assignError = ref('')
const staffListError = ref('')

// Manage Users
const users = ref([])
const usersError = ref('')
const usersMessage = ref('')

const newStaff = ref({
    username: '',
    user_name: '',
    user_email: '',
    password: '',
    user_phone: '',
    age: '',
    gender: ''
})


const bookings = ref([])
const bookingsError = ref('')


const editingTrek = ref(false)
const editTrekId = ref(null)

const editTrekData = ref({
    trek_name: '',
    location: '',
    difficulty: '',
    trek_description: '',
    duration: '',
    available_slots: '',
    start_date: '',
    end_date: ''
})



async function getTreks() {
    const token = sessionStorage.getItem('access_token')

    try {
        const response = await fetch('http://127.0.0.1:5000/api/admin/treks', {
            headers: {
                'Authorization': 'Bearer ' + token
            }
        })

        const data = await response.json()

        if (!response.ok) {
            trekError.value = data.message || 'Unable to load treks'
            return
        }

        treks.value = data
        trekError.value = ''

    } catch (err) {
        trekError.value = 'Cannot connect to Flask backend'
    }
}

async function addTrek() {
    const token = sessionStorage.getItem('access_token')

    try {
        const response = await fetch('http://127.0.0.1:5000/api/admin/treks', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': 'Bearer ' + token
            },
            body: JSON.stringify(newTrek.value)
        })

        const data = await response.json()

        if (!response.ok) {
            trekError.value = data.message || 'Unable to add trek'
            return
        }

        trekMessage.value = 'Trek added successfully!'
        trekError.value = ''

        newTrek.value = {
            trek_name: '',
            location: '',
            difficulty: '',
            trek_description: '',
            duration: '',
            available_slots: '',
            start_date: '',
            end_date: ''
        }

        getTreks()

    } catch (err) {
        trekError.value = 'Cannot connect to Flask backend'
    }
}


function startEdit(trek) {
    editingTrek.value = true
    editTrekId.value = trek.trek_id

    editTrekData.value = {
        trek_name: trek.trek_name,
        location: trek.location,
        difficulty: trek.difficulty,
        trek_description: trek.trek_description,
        duration: trek.duration,
        available_slots: trek.available_slots,
        start_date: trek.start_date.slice(0, 10),
        end_date: trek.end_date.slice(0, 10)
    }
}

async function updateTrek() {
    const token = sessionStorage.getItem('access_token')

    try {
        const response = await fetch(
            `http://127.0.0.1:5000/api/admin/treks/${editTrekId.value}`,
            {
                method: 'PUT',
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': 'Bearer ' + token
                },
                body: JSON.stringify(editTrekData.value)
            }
        )

        const data = await response.json()

        if (!response.ok) {
            trekError.value = data.message || 'Unable to update trek'
            return
        }

        trekMessage.value = 'Trek updated successfully!'
        trekError.value = ''
        editingTrek.value = false
        editTrekId.value = null

        await getTreks()

    } catch (err) {
        trekError.value = 'Cannot connect to Flask backend'
    }
}

async function deleteTrek(trekId) {
    if (!confirm('Are you sure you want to delete this trek?')) {
        return
    }

    const token = sessionStorage.getItem('access_token')

    try {
        const response = await fetch(
            `http://127.0.0.1:5000/api/admin/treks/${trekId}`,
            {
                method: 'DELETE',
                headers: {
                    'Authorization': 'Bearer ' + token
                }
            }
        )

        const data = await response.json()

        if (!response.ok) {
            trekError.value = data.message || 'Unable to delete trek'
            return
        }

        trekMessage.value = data.message || 'Trek deleted successfully!'
        trekError.value = ''

        await getTreks()

    } catch (err) {
        trekError.value = 'Cannot connect to Flask backend'
    }
}

async function addStaff() {
    const token = sessionStorage.getItem('access_token')

    try {
        const response = await fetch('http://127.0.0.1:5000/api/create-staff', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': 'Bearer ' + token
            },
            body: JSON.stringify(newStaff.value)
        })

        const data = await response.json()

        if (!response.ok) {
            staffError.value = data.message || 'Unable to create staff'
            return
        }

        staffMessage.value = 'Staff created successfully!'
        staffError.value = ''

        newStaff.value = {
            username: '',
            user_name: '',
            user_email: '',
            password: '',
            user_phone: '',
            age: '',
            gender: ''
        }

    } catch (err) {
        staffError.value = 'Cannot connect to Flask backend'
    }
}


async function getStaff() {
    const token = sessionStorage.getItem('access_token')

    try {
        const response = await fetch('http://127.0.0.1:5000/api/admin/staff', {
            headers: {
                'Authorization': 'Bearer ' + token
            }
        })

        const data = await response.json()

        if (!response.ok) {
            staffListError.value = data.message || 'Unable to load staff'
            return
        }

        staff.value = data.staff || data
        staffListError.value = ''

    } catch (err) {
        staffListError.value = 'Cannot connect to Flask backend'
    }
}


async function updateStaffStatus(member, status) {
    const token = sessionStorage.getItem('access_token')

    try {
        const response = await fetch(
            `http://127.0.0.1:5000/api/admin/users/${member.user_id}/status`,
            {
                method: 'PUT',
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': 'Bearer ' + token
                },
                body: JSON.stringify({ status: status })
            }
        )

        const data = await response.json()

        if (!response.ok) {
            alert(data.message || 'Unable to update status')
            return
        }

        await getStaff()
        alert('Staff status updated successfully!')

    } catch (err) {
        alert('Cannot connect to Flask backend')
    }
}

async function assignStaff(trek) {
    const token = sessionStorage.getItem('access_token')
    const staffId = selectedStaff.value[trek.trek_id]

    if (!staffId) {
        assignError.value = 'Please select a staff member'
        return
    }

    try {
        const response = await fetch(
            `http://127.0.0.1:5000/api/admin/assign-staff/${trek.trek_id}`,
            {
                method: 'PUT',
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': 'Bearer ' + token
                },
                body: JSON.stringify({ staff_id: Number(staffId) })
            }
        )

        const data = await response.json()

        if (!response.ok) {
            assignError.value = data.message || 'Assignment failed'
            return
        }

        assignMessage.value = 'Staff assigned successfully!'
        assignError.value = ''

        await getTreks()

    } catch (err) {
        assignError.value = 'Cannot connect to Flask backend'
    }
}




async function getUsers() {
    const token = sessionStorage.getItem('access_token')

    try {
        const response = await fetch(
            'http://127.0.0.1:5000/api/admin/users',
            {
                headers: {
                    'Authorization': 'Bearer ' + token
                }
            }
        )

        const data = await response.json()

        if (!response.ok) {
            usersError.value = data.message || 'Unable to load users'
            return
        }

        users.value = data.filter(user => user.role === 'Trekker')
        usersError.value = ''

    } catch (err) {
        usersError.value = 'Cannot connect to Flask backend'
    }
}



async function updateUserStatus(user, status) {
    const token = sessionStorage.getItem('access_token')

    try {
        const response = await fetch(
            `http://127.0.0.1:5000/api/admin/users/${user.user_id}/status`,
            {
                method: 'PUT',
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': 'Bearer ' + token
                },
                body: JSON.stringify({ status: status })
            }
        )

        const data = await response.json()

        if (!response.ok) {
            alert(data.message || 'Unable to update user status')
            return
        }

        usersMessage.value = 'User status updated successfully!'
        usersError.value = ''

        await getUsers()

    } catch (err) {
        usersError.value = 'Cannot connect to Flask backend'
    }
}






function selectSection(section) {
    activeSection.value = section

    if (section === 'Manage Treks') {
        getTreks()
    }
    else if (section === 'Manage Staff') {
        getStaff()
    }
    else if (section === 'Assign Staff') {
        getTreks()
        getStaff()
    }
    else if (section === 'Manage Users') {
        getUsers()
    }
    else if (section === 'Bookings') {
    getBookings()
    }
}

async function getStats() {
    const token = sessionStorage.getItem('access_token')

    try {
        const response = await fetch('http://127.0.0.1:5000/api/admin/dashboard-stats', {
            headers: {
                'Authorization': 'Bearer ' + token
            }
        })

        const data = await response.json()

        if (!response.ok) {
            error.value = data.message || 'Unable to load dashboard statistics'
            return
        }

        stats.value = data

    } catch (err) {
        error.value = 'Cannot connect to Flask backend'
    }
}

onMounted(() => {
    getStats()
})

async function getBookings() {
    const token = sessionStorage.getItem('access_token')

    try {
        const response = await fetch(
            'http://127.0.0.1:5000/api/admin/bookings',
            {
                headers: {
                    'Authorization': 'Bearer ' + token
                }
            }
        )

        const data = await response.json()

        if (!response.ok) {
            bookingsError.value = data.message || 'Unable to load bookings'
            return
        }

        bookings.value = data
        bookingsError.value = ''

    } catch (err) {
        bookingsError.value = 'Cannot connect to Flask backend'
    }
}

</script>

<template>
    <div class="admin-layout">

        <aside class="sidebar">
            <h2>TMA V2</h2>
            <p>Admin Panel</p>

            <div
                v-for="section in sections"
                :key="section"
                class="nav-item"
                :class="{ active: activeSection === section }"
                @click="selectSection(section)"
            >
                {{ section }}
            </div>
        </aside>

        <main class="main-content">

            <div class="top-bar">
                <h2>{{ activeSection }}</h2>
                <span>Administrator</span>
            </div>

            <div v-if="activeSection === 'Dashboard'">
                <h1>Welcome, Admin!</h1>
                <p>Trekking Management Application</p>

                <p v-if="error" class="error">{{ error }}</p>

                <div class="stats-container">
                    <div class="stat-card">
                        <h3>Total Treks</h3>
                        <h2>{{ stats.total_treks }}</h2>
                    </div>

                    <div class="stat-card">
                        <h3>Total Trekkers</h3>
                        <h2>{{ stats.total_users }}</h2>
                    </div>

                    <div class="stat-card">
                        <h3>Total Staff</h3>
                        <h2>{{ stats.total_staff }}</h2>
                    </div>

                    <div class="stat-card">
                        <h3>Total Bookings</h3>
                        <h2>{{ stats.total_bookings }}</h2>
                    </div>
                </div>
            </div>

<div v-else-if="activeSection === 'Manage Treks'" class="section-content">

    <h1>Manage Treks</h1>

    <p v-if="trekMessage" class="success">{{ trekMessage }}</p>

<h2>Add New Trek</h2>

<form class="trek-form" @submit.prevent="addTrek">

    <input v-model="newTrek.trek_name" placeholder="Trek Name" required>

    <input v-model="newTrek.location" placeholder="Location" required>

    <select v-model="newTrek.difficulty" required>
        <option value="" disabled>Select Difficulty</option>
        <option>Easy</option>
        <option>Moderate</option>
        <option>Hard</option>
    </select>
    <input v-model="newTrek.duration" type="number" min="1" placeholder="Duration (days)" required>
    <input v-model="newTrek.available_slots" type="number" min="1" placeholder="Available Slots" required>
    <input v-model="newTrek.start_date" type="date" required>
    <input v-model="newTrek.end_date" type="date" required>
    <textarea v-model="newTrek.trek_description" placeholder="Trek Description" required></textarea>
    <button type="submit">Add Trek</button>

</form>

<div v-if="editingTrek" class="edit-form">

    <h2>Edit Trek</h2>

    <form class="trek-form" @submit.prevent="updateTrek">

        <input v-model="editTrekData.trek_name" placeholder="Trek Name" required>

        <input v-model="editTrekData.location" placeholder="Location" required>

        <select v-model="editTrekData.difficulty" required>
            <option>Easy</option>
            <option>Moderate</option>
            <option>Hard</option>
        </select>

        <input v-model="editTrekData.duration" type="number" min="1" placeholder="Duration" required>

        <input v-model="editTrekData.available_slots" type="number" min="1" placeholder="Available Slots" required>

        <input v-model="editTrekData.start_date" type="date" required>

        <input v-model="editTrekData.end_date" type="date" required>

        <textarea v-model="editTrekData.trek_description" placeholder="Description" required></textarea>

        <button type="submit">Update Trek</button>

        <button type="button" @click="editingTrek = false">Cancel</button>

    </form>
</div>



    <p v-if="trekError" class="error">{{ trekError }}</p>

    <div class="table-container">
        <table>
            <thead>
                <tr>
                    <th>ID</th>
                    <th>Trek Name</th>
                    <th>Location</th>
                    <th>Difficulty</th>
                    <th>Duration</th>
                    <th>Available Slots</th>
                    <th>Status</th>
                    <th>Staff ID</th>
                    <th>Actions</th>
                </tr>
            </thead>

            <tbody>
                <tr v-for="trek in treks" :key="trek.trek_id">
                    <td>{{ trek.trek_id }}</td>
                    <td>{{ trek.trek_name }}</td>
                    <td>{{ trek.location }}</td>
                    <td>{{ trek.difficulty }}</td>
                    <td>{{ trek.duration }} days</td>
                    <td>{{ trek.available_slots }}</td>
                    <td>{{ trek.status }}</td>
                    <td>{{ trek.staff_id || 'Not Assigned' }}</td>
                    <td>
    <button @click="startEdit(trek)">Edit</button>
    <button @click="deleteTrek(trek.trek_id)">Delete</button>
    </td>
                </tr>

                <tr v-if="treks.length === 0">
                    <td colspan="9">No treks found.</td>
                </tr>
            </tbody>
        </table>
    </div>

</div>

<div v-else-if="activeSection === 'Manage Staff'" class="section-content">

    <h1>Manage Staff</h1>

    <p v-if="staffMessage" class="success">{{ staffMessage }}</p>
    <p v-if="staffError" class="error">{{ staffError }}</p>

    <h2>Add New Staff</h2>

    <form class="staff-form" @submit.prevent="addStaff">

        <input v-model="newStaff.username" placeholder="Username" required>
        <input v-model="newStaff.user_name" placeholder="Full Name" required>
        <input v-model="newStaff.user_email" type="email" placeholder="Email" required>
        <input v-model="newStaff.password" type="password" placeholder="Password" required>
        <input v-model="newStaff.user_phone" placeholder="Phone Number" required>
        <input v-model="newStaff.age" type="number" min="1" placeholder="Age">

        <select v-model="newStaff.gender">
            <option value="">Select Gender</option>
            <option>Male</option>
            <option>Female</option>
            <option>Other</option>
        </select>

        <button type="submit">Create Staff</button>
    </form>

<h2>Staff Members</h2>

<p v-if="staffListError" class="error">
    {{ staffListError }}
</p>

<table v-if="staff.length > 0" class="data-table">

<thead>
    <tr>
        <th>Staff ID</th>
        <th>Name</th>
        <th>Username</th>
        <th>Email</th>
        <th>Phone</th>
        <th>Status</th>
        <th>Action</th>
    </tr>
</thead>

<tbody>
    <tr v-for="member in staff" :key="member.user_id">
        <td>{{ member.user_id }}</td>
        <td>{{ member.name }}</td>
        <td>{{ member.username }}</td>
        <td>{{ member.email }}</td>
        <td>{{ member.phone }}</td>
        <td>{{ member.status }}</td>

<td>
    <button
        v-if="member.status === 'active'"
        @click="updateStaffStatus(member, 'inactive')">
        Block
    </button>

    <button
        v-else
        @click="updateStaffStatus(member, 'active')">
        Unblock
    </button>
</td>
    </tr>
</tbody>

</table>

<p v-else-if="!staffListError">
    No staff members found.
</p>

</div>

<div v-else-if="activeSection === 'Assign Staff'" class="section-content">

    <h1>Assign Staff to Treks</h1>

    <p v-if="assignMessage" class="success">
        {{ assignMessage }}
    </p>

    <p v-if="assignError" class="error">
        {{ assignError }}
    </p>

    <h2>Assign Staff to Treks</h2>

<table class="data-table">

    <thead>
        <tr>
            <th>Trek ID</th>
            <th>Trek Name</th>
            <th>Current Staff ID</th>
            <th>Select Staff</th>
            <th>Action</th>
        </tr>
    </thead>

    <tbody>
        <tr v-for="trek in treks" :key="trek.trek_id">

            <td>{{ trek.trek_id }}</td>

            <td>{{ trek.trek_name }}</td>

            <td>{{ trek.staff_id || 'Not Assigned' }}</td>

            <td>
                <select v-model="selectedStaff[trek.trek_id]">
                    <option value="">Select Staff</option>

                    <option
                        v-for="member in staff.filter(s => s.status === 'active')"
                        :key="member.user_id"
                        :value="member.user_id">

                        {{ member.name }} (ID: {{ member.user_id }})

                    </option>
                </select>
            </td>

            <td>
                <button @click="assignStaff(trek)">
                    Assign
                </button>
            </td>

        </tr>

        <tr v-if="treks.length === 0">
            <td colspan="5">No treks found.</td>
        </tr>

    </tbody>
</table>

</div>

<div v-else-if="activeSection === 'Manage Users'" class="section-content">

    <h1>Manage Trekker Users</h1>

    <p v-if="usersMessage" class="success">
        {{ usersMessage }}
    </p>

    <p v-if="usersError" class="error">
        {{ usersError }}
    </p>

    <table v-if="users.length > 0" class="data-table">

        <thead>
            <tr>
                <th>User ID</th>
                <th>Name</th>
                <th>Username</th>
                <th>Email</th>
                <th>Phone</th>
                <th>Status</th>
                <th>Action</th>
            </tr>
        </thead>

        <tbody>
            <tr v-for="user in users" :key="user.user_id">
                <td>{{ user.user_id }}</td>
                <td>{{ user.name }}</td>
                <td>{{ user.username }}</td>
                <td>{{ user.email }}</td>
                <td>{{ user.phone }}</td>
                <td>{{ user.status }}</td>
                <td>
    <button
        v-if="user.status === 'active'"
        @click="updateUserStatus(user, 'inactive')">
        Deactivate
    </button>

    <button
        v-if="user.status === 'inactive'"
        @click="updateUserStatus(user, 'active')">
        Activate
    </button>

    <button
        v-if="user.status !== 'blacklisted'"
        @click="updateUserStatus(user, 'blacklisted')">
        Blacklist
    </button>

 <button
    v-if="user.status === 'blacklisted'"
    @click="updateUserStatus(user, 'active')">
    Unblock
</button>
</td>
            </tr>
        </tbody>

    </table>

    <p v-else-if="!usersError">
        No Trekker users found.
    </p>

</div>

<div v-else-if="activeSection === 'Bookings'" class="section-content">

    <h1>All Booking Records</h1>

    <p v-if="bookingsError" class="error">
        {{ bookingsError }}
    </p>

    <table v-if="bookings.length > 0" class="data-table">

        <thead>
            <tr>
                <th>Booking ID</th>
                <th>User ID</th>
                <th>Username</th>
                <th>Trek ID</th>
                <th>Trek Name</th>
                <th>Booking Date</th>
                <th>Booking Status</th>
                <th>Payment Status</th>
            </tr>
        </thead>

        <tbody>
            <tr v-for="booking in bookings" :key="booking.booking_id">
                <td>{{ booking.booking_id }}</td>
                <td>{{ booking.user_id }}</td>
                <td>{{ booking.username }}</td>
                <td>{{ booking.trek_id }}</td>
                <td>{{ booking.trek_name }}</td>
                <td>{{ booking.booking_date }}</td>
                <td>{{ booking.booking_status }}</td>
                <td>{{ booking.payment_status || 'N/A' }}</td>
            </tr>
        </tbody>

    </table>

    <p v-else-if="!bookingsError">
        No booking records found.
    </p>

</div>

<div v-else class="section-content">
    <h1>{{ activeSection }}</h1>
    <p>This section will be implemented next.</p>
</div>

        </main>
    </div>
</template>
