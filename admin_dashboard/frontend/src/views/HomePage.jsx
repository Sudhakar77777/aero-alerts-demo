import React, { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";

function HomePage({ handleLogin, handleLogout }) {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const navigate = useNavigate();
  const token = localStorage.getItem("auth_token");

  // Handle login submission
  const submitLogin = () => {
    handleLogin(username, password);
  };

  // Handle logout
  const submitLogout = () => {
    handleLogout();
    navigate("/"); // Redirect to login page
  };

  // If token exists, show Home page with buttons
  if (token) {
    return (
      <div className="container text-center mt-5">
        <h1 className="display-4 fw-bold mb-4">Welcome to AeroAlert</h1>
        <p className="lead mb-4">
          AeroAlert is your one-stop solution to monitor and manage alerts,
          notifications, and more! Get started by
          navigating to one of the following sections:
        </p>

        <div className="btn-group-vertical" role="group">
          <button
            className="btn btn-outline-primary mb-3"
            onClick={() => navigate("/search")}
          >
            Search / Explore
          </button>
          <button
            className="btn btn-outline-primary mb-3"
            onClick={() => navigate("/alerts")}
          >
            View Alerts
          </button>
          <button
            className="btn btn-outline-primary mb-3"
            onClick={() => navigate("/notifications")}
          >
            View Notifications
          </button>
        </div>

        {/* Logout Button */}
        <div className="btn-group-horizontal" role="group">
          <button className="btn btn-danger mt-3" onClick={submitLogout}>
            Logout
          </button>
        </div>
      </div>
    );
  }

  // If not authenticated, show login form
  return (
    <div className="container text-center mt-5">
      <h1 className="display-4 fw-bold mb-4">Login to AeroAlert</h1>
      <div className="mb-3">
        <input
          type="text"
          className="form-control"
          placeholder="Username"
          value={username}
          onChange={(e) => setUsername(e.target.value)}
        />
      </div>
      <div className="mb-3">
        <input
          type="password"
          className="form-control"
          placeholder="Password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
        />
      </div>
      <button className="btn btn-primary" onClick={submitLogin}>
        Login
      </button>
    </div>
  );
}

export default HomePage;
