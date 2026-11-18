

<script setup>
import { ref } from 'vue'
import Login from './components/login.vue'
import Register from './components/register.vue'
import AdminDashboard from './components/admindashboard.vue'
import StaffDashboard from './components/staffdashboard.vue'
import TrekkerDashboard from './components/trekkerdashboard.vue'

const currentPage = ref('login')

function handleLogin(role) {
    if (role === 'Admin') {
        currentPage.value = 'admin'
    } else if (role === 'Trek Staff') {
        currentPage.value = 'staff'
    } else if (role === 'Trekker') {
        currentPage.value = 'trekker'
    }
}

function handleLogout() {
    currentPage.value = 'login'
}
</script>

<template>
    <Login
        v-if="currentPage === 'login'"
        @show-register="currentPage = 'register'"
        @login-success="handleLogin"
    />

    <Register
        v-else-if="currentPage === 'register'"
        @show-login="currentPage = 'login'"
    />

<AdminDashboard
    v-else-if="currentPage === 'admin'"
    @logout="handleLogout"
/>

<StaffDashboard
    v-else-if="currentPage === 'staff'"
    @logout="handleLogout"
/>

<TrekkerDashboard
    v-else-if="currentPage === 'trekker'"
    @logout="handleLogout"
/>
</template>
