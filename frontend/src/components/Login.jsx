import React, { useState } from 'react';
import axios from 'axios';

const Login = ({ setToken }) => {
    const [username, setUsername] = useState('');
    const [password, setPassword] = useState('');
    const [error, setError] = useState('');

    const handleSubmit = async (e) => {
        e.preventDefault();
        setError('');
        console.log("Submitting with credentials:", { username, password });
        try {
            const response = await axios.post('http://127.0.0.1:8000/api-token-auth/', {
                username: username,
                password: password,
            });
            const token = response.data.token;
            setToken(token);
            localStorage.setItem('authToken', token); // Save token to local storage
        } catch (err) {
        // --- Replace your old catch block with this ---
        if (err.response) {
            // The request was made and the server responded with an error
            console.error("Login API Error:", err.response.data);
            
            // Try to create a user-friendly message from the server's response
            // Example server response: { "non_field_errors": ["Unable to log in..."] }
            const errorData = err.response.data;
            const errorMsg = Object.values(errorData).join(' ');
            setError(errorMsg || 'Login failed. Please check your credentials.');
        } else {
            // Something happened in setting up the request
            console.error("Axios Error:", err.message);
            setError('An unexpected error occurred. Please try again.');
        }}
    };

    return (
        <div className="login-container">
            <form onSubmit={handleSubmit}>
                <h2>Login</h2>
                {error && <p className="error-message">{error}</p>}
                <div>
                    <label>Username</label>
                    <input
                        type="text"
                        value={username}
                        onChange={(e) => setUsername(e.target.value)}
                        required
                    />
                </div>
                <div>
                    <label>Password</label>
                    <input
                        type="password"
                        value={password}
                        onChange={(e) => setPassword(e.target.value)}
                        required
                    />
                </div>
                <button type="submit">Login</button>
            </form>
        </div>
    );
};

export default Login;