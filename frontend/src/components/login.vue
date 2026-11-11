
<script setup>
import { ref } from 'vue'

const username = ref('')
const password = ref('')

const message = ref('')
const error = ref(false)

const emit = defineEmits(['show-register', 'login-success'])

async function loginUser() {
    message.value = ''
    error.value = false

    try {
        const response = await fetch('http://127.0.0.1:5000/api/login', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                username: username.value,
                password: password.value
            })
        })

        const data = await response.json()

        if (!response.ok) {
            error.value = true
            message.value = data.message || 'Login failed'
            return
        }

        sessionStorage.setItem('access_token', data.access_token)
        sessionStorage.setItem('user_role', data.role)

        emit('login-success', data.role)

        message.value = 'Login successful!'

        console.log('Logged in as:', data.role)

    } catch (err) {
        error.value = true
        message.value = 'Unable to connect to server'

        console.error(err)
    }
}
</script>

<template>
    <div class="login-container">
        <h2>Trekking Management Application</h2>
        <h3>Login</h3>

        <form @submit.prevent="loginUser">
            <input
                type="text"
                v-model="username"
                placeholder="Enter Username"
                required
            />

            <input
                type="password"
                v-model="password"
                placeholder="Enter Password"
                required
            />

            <button type="submit">
                Login
            </button>
        </form>

        <p v-if="message" :class="{ error: error, success: !error }">
            {{ message }}
        </p>

        <p>
            Don't have an account?
            <button type="button" @click="emit('show-register')">
                Register
            </button>
        </p>
    </div>
</template>

<style scoped>
.login-container {
    width: 350px;
    margin: 80px auto;
    padding: 25px;
    text-align: center;
    border: 1px solid #ccc;
    border-radius: 10px;
}

input {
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