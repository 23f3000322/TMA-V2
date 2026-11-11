
<script setup>
import { ref } from 'vue'

const username = ref('')
const name = ref('')
const email = ref('')
const password = ref('')
const phone = ref('')
const age = ref('')
const gender = ref('')

const message = ref('')
const error = ref(false)

const emit = defineEmits(['show-login'])

async function registerUser() {
    message.value = ''
    error.value = false

    try {
        const response = await fetch('http://127.0.0.1:5000/api/register', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                username: username.value,
                user_name: name.value,
                user_email: email.value,
                password: password.value,
                user_phone: phone.value,
                age: age.value ? Number(age.value) : null,
                gender: gender.value || null
            })
        })

        const data = await response.json()

        if (!response.ok) {
            error.value = true
            message.value = data.message || 'Registration failed'
            return
        }

        message.value = data.message || 'Registration successful!'

        username.value = ''
        name.value = ''
        email.value = ''
        password.value = ''
        phone.value = ''
        age.value = ''
        gender.value = ''

    } catch (err) {
        error.value = true
        message.value = 'Unable to connect to server'
    }
}
</script>

<template>
    <div class="register-container">
        <h2>Trekking Management Application</h2>
        <h3>Trekker Registration</h3>

        <form @submit.prevent="registerUser">
            <input
                type="text"
                v-model="username"
                placeholder="Enter Username"
                required
            />

            <input
                type="text"
                v-model="name"
                placeholder="Enter Full Name"
                required
            />

            <input
                type="email"
                v-model="email"
                placeholder="Enter Email"
                required
            />

            <input
                type="password"
                v-model="password"
                placeholder="Enter Password"
                required
            />

            <input
                type="tel"
                v-model="phone"
                placeholder="Enter Phone Number"
                required
            />

            <input
                type="number"
                v-model="age"
                placeholder="Enter Age"
                min="1"
            />

            <select v-model="gender">
                <option value="">Select Gender (Optional)</option>
                <option value="Male">Male</option>
                <option value="Female">Female</option>
                <option value="Other">Other</option>
            </select>

            <button type="submit">Register</button>
        </form>

        <p v-if="message" :class="{ error: error, success: !error }">
            {{ message }}
        </p>

        <p>
            Already have an account?
            <button type="button" @click="emit('show-login')">
                Back to Login
            </button>
        </p>
    </div>
</template>

<style scoped>
.register-container {
    width: 350px;
    margin: 50px auto;
    padding: 25px;
    text-align: center;
    border: 1px solid #ccc;
    border-radius: 10px;
}

input, select {
    width: 100%;
    padding: 10px;
    margin: 10px 0;
    box-sizing: border-box;
}

button {
    padding: 10px 20px;
    cursor: pointer;
}

.error {
    color: red;
}

.success {
    color: green;
}
</style>
