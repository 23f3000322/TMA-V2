
<script setup>
import { ref, computed, onMounted } from 'vue'

const emit = defineEmits(['logout'])

const stats = ref({
    total_treks: 0,
    total_users: 0,
    total_staff: 0,
    total_bookings: 0
})

const error = ref('')
const activeSection = ref('Dashboard')

const trekSearch = ref('')

const filteredTreks = computed(() => {
    const search = trekSearch.value.toLowerCase().trim()

    return treks.value.filter(trek =>
        String(trek.trek_name || '').toLowerCase().includes(search) ||
        String(trek.location || '').toLowerCase().includes(search) ||
        String(trek.difficulty || '').toLowerCase().includes(search)
    )
})

const sections = [
    'Dashboard',
    'Manage Treks',
    'Manage Staff',
    'Assign Staff',
    'Manage Users',
    'Bookings',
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
const showAddTrekForm = ref(false)

const staffMessage = ref('')
const staffError = ref('')

const staff = ref([])
const selectedStaff = ref({})
const assignMessage = ref('')
const assignError = ref('')
const staffListError = ref('')
const staffSearch = ref('')
const showAddStaffForm = ref(false)

const filteredStaff = computed(() => {
    const search = staffSearch.value.toLowerCase().trim()

    return staff.value.filter(member =>
        String(member.name || '').toLowerCase().includes(search) ||
        String(member.username || '').toLowerCase().includes(search) ||
        String(member.email || '').toLowerCase().includes(search) ||
        String(member.phone || '').toLowerCase().includes(search) ||
        String(member.user_id || '').toLowerCase().includes(search)
    )
})

// Manage Users
const users = ref([])
const usersError = ref('')
const usersMessage = ref('')
const usersSearch = ref('')

const filteredUsers = computed(() => {
    const search = usersSearch.value.toLowerCase().trim()

    return users.value.filter(user =>
        String(user.name || '').toLowerCase().includes(search) ||
        String(user.username || '').toLowerCase().includes(search) ||
        String(user.email || '').toLowerCase().includes(search) ||
        String(user.phone || '').toLowerCase().includes(search) ||
        String(user.user_id || '').toLowerCase().includes(search) ||
        String(user.status || '').toLowerCase().includes(search)
    )
})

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
            <h2>Trekker's Spot</h2>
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

        <main class="main-content container-fluid">

            <div class="top-bar d-flex justify-content-between align-items-center flex-wrap gap-3">
                <h2 class="mb-0">{{ activeSection }}</h2>

                <div class="top-bar-right d-flex align-items-center gap-3">
                    <span>Administrator</span>
                    <button class="logout-btn btn btn-danger" @click="emit('logout')">
                        Logout
                    </button>
                </div>
            </div>

            <div v-if="activeSection === 'Dashboard'" class="section-content">

                <h1 class="mb-2">Welcome, Admin!</h1>
                <p class="text-muted mb-4">Trekking Management Application</p>

                <p v-if="error" class="error alert alert-danger">{{ error }}</p>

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


    <p v-if="trekMessage" class="success">{{ trekMessage }}</p>

    <div class="d-flex justify-content-between align-items-center flex-wrap gap-3 mb-3">

        <input
            v-model="trekSearch"
            type="text"
            class="form-control"
            placeholder="Search by trek name, location or difficulty..."
            style="max-width: 350px;"
        >

        <button
            type="button"
            class="btn btn-success"
            @click="showAddTrekForm = !showAddTrekForm"
        >
            {{ showAddTrekForm ? 'Close Form' : '+ Add Trek' }}
        </button>
    </div>

    <form
        v-if="showAddTrekForm"
        class="trek-form p-4 rounded border bg-light mb-4"
        @submit.prevent="addTrek"
    >

        <input v-model="newTrek.trek_name" class="form-control mb-3" placeholder="Trek Name" required>
        <input v-model="newTrek.location" class="form-control mb-3" placeholder="Location" required>

        <select v-model="newTrek.difficulty" class="form-select mb-3" required>
            <option value="" disabled>Select Difficulty</option>
            <option>Easy</option>
            <option>Moderate</option>
            <option>Hard</option>
        </select>

        <input v-model="newTrek.duration" type="number" min="1" class="form-control mb-3" placeholder="Duration (days)" required>
        <input v-model="newTrek.available_slots" type="number" min="1" class="form-control mb-3" placeholder="Available Slots" required>
        <input v-model="newTrek.start_date" type="date" class="form-control mb-3" required>
        <input v-model="newTrek.end_date" type="date" class="form-control mb-3" required>

        <textarea v-model="newTrek.trek_description" class="form-control mb-3" placeholder="Trek Description" required></textarea>

        <button type="submit" class="btn btn-success me-2">Add Trek</button>

        <button
            type="button"
            class="btn btn-secondary"
            @click="showAddTrekForm = false"
        >
            Cancel
        </button>

    </form>

    <div v-if="editingTrek" class="edit-form">

        <h2>Edit Trek</h2>

        <form class="trek-form" @submit.prevent="updateTrek">

            <input class="form-control mb-3" v-model="editTrekData.trek_name" placeholder="Trek Name" required>
            <input class="form-control mb-3" v-model="editTrekData.location" placeholder="Location" required>

            <select class="form-select mb-3" v-model="editTrekData.difficulty" required>
                <option>Easy</option>
                <option>Moderate</option>
                <option>Hard</option>
            </select>

            <input class="form-control mb-3" v-model="editTrekData.duration" type="number" min="1" placeholder="Duration" required>
            <input class="form-control mb-3" v-model="editTrekData.available_slots" type="number" min="1" placeholder="Available Slots" required>
            <input class="form-control mb-3" v-model="editTrekData.start_date" type="date" required>
            <input class="form-control mb-3" v-model="editTrekData.end_date" type="date" required>

            <textarea class="form-control mb-3" v-model="editTrekData.trek_description" placeholder="Description" required></textarea>

            <button type="submit" class="btn btn-primary">Update Trek</button>
            <button type="button" class="btn btn-secondary" @click="editingTrek = false">Cancel</button>

        </form>
    </div>

    <p v-if="trekError" class="error">{{ trekError }}</p>

    <div class="table-container table-responsive">
        <table class="table table-striped table-hover table-bordered align-middle">

            <thead class="table-dark">
                <tr>
                    <th>ID</th>
                    <th>Trek Name</th>
                    <th>Description</th>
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
                <tr v-for="trek in filteredTreks" :key="trek.trek_id">
                    <td>{{ trek.trek_id }}</td>
                    <td>{{ trek.trek_name }}</td>
                    <td>{{ trek.trek_description }}</td>
                    <td>{{ trek.location }}</td>
                    <td>{{ trek.difficulty }}</td>
                    <td>{{ trek.duration }} days</td>
                    <td>{{ trek.available_slots }}</td>
                    <td>{{ trek.status }}</td>
                    <td>{{ trek.staff_id || 'Not Assigned' }}</td>

                    <td>
                        <button class="btn btn-warning btn-sm me-2" @click="startEdit(trek)">Edit</button>
                        <button class="btn btn-danger btn-sm" @click="deleteTrek(trek.trek_id)">Delete</button>
                    </td>
                </tr>

                <tr v-if="filteredTreks.length === 0">
                    <td colspan="10" class="text-center text-muted py-3">No matching treks found.</td>
                </tr>
            </tbody>

        </table>
    </div>

</div>


            <div v-else-if="activeSection === 'Manage Staff'" class="section-content">


                <p v-if="staffMessage" class="success alert alert-success">{{ staffMessage }}</p>
                <p v-if="staffError" class="error alert alert-danger">{{ staffError }}</p>

                <div class="d-flex justify-content-end mb-3">
                    <button
                        type="button"
                        class="btn btn-success"
                        @click="showAddStaffForm = !showAddStaffForm"
                    >
                        {{ showAddStaffForm ? 'Close Form' : '+ Add Staff' }}
                    </button>
                </div>

                <form v-if="showAddStaffForm" class="staff-form p-3 rounded border bg-light">

                    <input v-model="newStaff.username" class="form-control mb-3" placeholder="Username" required>

                    <input v-model="newStaff.user_name" class="form-control mb-3" placeholder="Full Name" required>

                    <input v-model="newStaff.user_email" type="email" class="form-control mb-3" placeholder="Email" required>

                    <input v-model="newStaff.password" type="password" class="form-control mb-3" placeholder="Password" required>

                    <input v-model="newStaff.user_phone" class="form-control mb-3" placeholder="Phone Number" required>

                    <input v-model="newStaff.age" type="number" min="1" class="form-control mb-3" placeholder="Age">

                    <select v-model="newStaff.gender" class="form-select mb-3">
                        <option value="">Select Gender</option>
                        <option>Male</option>
                        <option>Female</option>
                        <option>Other</option>
                    </select>

                    <button type="submit" class="btn btn-success">Create Staff</button>
                </form>

                <div class="d-flex justify-content-between align-items-center flex-wrap gap-3 mt-4 mb-3">
                    <h5 class="mb-0">Staff Members</h5>
                    <input
                        v-model="staffSearch"
                        type="text"
                        class="form-control"
                        placeholder="Search staff by name, username, email or phone..."
                        style="max-width: 350px;"
                    >
                </div>

                <p v-if="staffListError" class="error alert alert-danger">
                    {{ staffListError }}
                </p>

                <div class="table-responsive mt-3">
                    <table v-if="filteredStaff.length > 0" class="table table-striped table-hover table-bordered align-middle">

                        <thead class="table-dark">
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
                            <tr v-for="member in filteredStaff" :key="member.user_id">
                                <td>{{ member.user_id }}</td>
                                <td>{{ member.name }}</td>
                                <td>{{ member.username }}</td>
                                <td>{{ member.email }}</td>
                                <td>{{ member.phone }}</td>
                                <td>{{ member.status }}</td>

                                <td>
                                    <button
                                        v-if="member.status === 'active'"
                                        class="btn btn-danger btn-sm"
                                        @click="updateStaffStatus(member, 'inactive')">
                                        Block
                                    </button>

                                    <button
                                        v-else
                                        class="btn btn-success btn-sm"
                                        @click="updateStaffStatus(member, 'active')">
                                        Unblock
                                    </button>
                                </td>
                            </tr>
                        </tbody>

                    </table>
                </div>

                <p v-if="filteredStaff.length === 0 && !staffListError" class="text-muted text-center py-3">
                    No matching staff members found.
                </p>

            </div>

            <div v-else-if="activeSection === 'Assign Staff'" class="section-content">

                <p v-if="assignMessage" class="success alert alert-success">
                    {{ assignMessage }}
                </p>

                <p v-if="assignError" class="error alert alert-danger">
                    {{ assignError }}
                </p>


                <div class="table-responsive">
                    <table class="table table-striped table-hover table-bordered align-middle">

                        <thead class="table-dark">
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
                                    <select v-model="selectedStaff[trek.trek_id]" class="form-select">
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
                                    <button class="btn btn-primary btn-sm" @click="assignStaff(trek)">Assign</button>
                                </td>

                            </tr>

                            <tr v-if="treks.length === 0">
                                <td colspan="5" class="text-center text-muted py-3">No treks found.</td>
                            </tr>

                        </tbody>
                    </table>
                </div>
            </div>

            <div v-else-if="activeSection === 'Manage Users'" class="section-content">

                <p v-if="usersMessage" class="success alert alert-success">
                    {{ usersMessage }}
                </p>

                <p v-if="usersError" class="error alert alert-danger">
                    {{ usersError }}
                </p>

                <div class="d-flex justify-content-end mb-3">
                    <input
                        v-model="usersSearch"
                        type="text"
                        class="form-control"
                        placeholder="Search users by name, username, email or phone..."
                        style="max-width: 350px;"
                    >
                </div>

                <div class="table-responsive">
                    <table v-if="filteredUsers.length > 0" class="table table-striped table-hover table-bordered align-middle">

                        <thead class="table-dark">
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
                            <tr v-for="user in filteredUsers" :key="user.user_id">
                                <td>{{ user.user_id }}</td>
                                <td>{{ user.name }}</td>
                                <td>{{ user.username }}</td>
                                <td>{{ user.email }}</td>
                                <td>{{ user.phone }}</td>
                                <td>{{ user.status }}</td>

                                <td>
                                    <button v-if="user.status === 'active'" class="btn btn-danger btn-sm me-2" @click="updateUserStatus(user, 'inactive')">Deactivate</button>

                                    <button v-if="user.status === 'inactive'" class="btn btn-success btn-sm me-2" @click="updateUserStatus(user, 'active')">Activate</button>

                                    <button v-if="user.status !== 'blacklisted'" class="btn btn-warning btn-sm me-2" @click="updateUserStatus(user, 'blacklisted')">Blacklist</button>

                                    <button v-if="user.status === 'blacklisted'" class="btn btn-success btn-sm" @click="updateUserStatus(user, 'active')">Unblock</button>

                                </td>
                            </tr>
                        </tbody>

                    </table>
                </div>

                <p v-if="filteredUsers.length === 0 && !usersError" class="text-muted text-center py-3">
                    No matching Trekker users found.
                </p>

            </div>

            <div v-else-if="activeSection === 'Bookings'" class="section-content">

                <h3 class="mb-4">All Booking Records</h3>

                <p v-if="bookingsError" class="error alert alert-danger">
                    {{ bookingsError }}
                </p>

                <div class="table-responsive">
                    <table v-if="bookings.length > 0" class="table table-striped table-hover table-bordered align-middle">

                        <thead class="table-dark">
                            <tr>
                                <th>Booking ID</th>
                                <th>User ID</th>
                                <th>Username</th>
                                <th>Trek ID</th>
                                <th>Trek Name</th>
                                <th>Booking Date</th>
                                <th>Booking Status</th>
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
                            </tr>
                        </tbody>
                    </table>
                </div>

                <p v-if="bookings.length === 0 && !bookingsError" class="text-muted text-center py-3">
                    No booking records found.
                </p>

            </div>

        </main>
    </div>
</template>
