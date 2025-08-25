import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import NotificationFilter from "./NotificationFilter.jsx"
import NotificationCard from "./NotificationCard.jsx";
import "./NotificationsView.css"; // New CSS file

export default function NotificationsView() {
  const [notifications, setNotifications] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [page, setPage] = useState(1);
  const [hasMore, setHasMore] = useState(true);
  const [flippedCards, setFlippedCards] = useState({}); // Optional: Add flip animation later
  const [statusFilter, setStatusFilter] = useState("all");
  const [channelFilter, setChannelFilter] = useState("all");

  const apiUrl = `${import.meta.env.VITE_API_URL}/notifications/sent`;
  const token = localStorage.getItem("auth_token");

  // Fetch logic (similar to AlertsView, with abort controller)
  useEffect(() => {
    let isMounted = true;
    const controller = new AbortController();

    const fetchNotifications = async () => {
      try {
        setLoading(true);
        const response = await fetch(`${apiUrl}?page=${page}&limit=10`, {
          headers: { Authorization: `Bearer ${token}` },
          signal: controller.signal,
        });

        if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);
        const { data: rawData, has_more } = await response.json();
        // console.log(rawData);
        if (isMounted) {
          setNotifications(prev => page === 1 ? rawData : [...prev, ...rawData]);
          setHasMore(has_more);
        }
      } catch (err) {
        if (err.name !== 'AbortError' && isMounted) {
          console.error("Fetch error:", err);
          setError(err.message);
        }
      } finally {
        if (isMounted) setLoading(false);
      }
    };

    fetchNotifications();
    return () => {
      isMounted = false;
      controller.abort();
    };
  }, [page, apiUrl, token]);

  const handleLoadMore = () => setPage(prev => prev + 1);
  const toggleCard = id => setFlippedCards(prev => ({ ...prev, [id]: !prev[id] })); // Optional

  if (loading && page === 1) return <LoadingView />;
  if (error) return <ErrorView error={error} />;
  if (notifications.length === 0) return <EmptyView />;

  return (
    <div className="notifications-container">
      <Header />
      <NotificationFilter 
        statusFilter={statusFilter} 
        setStatusFilter={setStatusFilter}
        channelFilter={channelFilter} 
        setChannelFilter={setChannelFilter}
      />
      <div className="notifications-grid">
        {notifications
          .filter(n => statusFilter === "all" || n.status.toLowerCase() === statusFilter)
          .filter(n => channelFilter === "all" || n.channel.toLowerCase() === channelFilter)
          .map(notification => (
          <NotificationCard 
            key={notification.id}
            notification={notification}
            isFlipped={flippedCards[notification.id]} // Optional
            onToggle={() => toggleCard(notification.id)} // Optional
          />
        ))}
      </div>
      {hasMore && <LoadMoreButton loading={loading} onClick={handleLoadMore} />}
    </div>
  );
}

// Component Sub-parts
function LoadingView() {
  return <div className="notifications-loading-view">Loading notifications...</div>;
}

function ErrorView({ error }) {
  return <div className="notifications-error-view">Error: {error}</div>;
}

function EmptyView() {
  return (
    <div className="notifications-empty-view">
      <div>No notifications found</div>
      <Link to="/" className="notifications-back-link">← Back to Home</Link>
    </div>
  );
}

function Header() {
  return (
    <div className="notifications-header">
      <Link to="/" className="notifications-back-link">← Back to Home</Link>
      <div className="notifications-header-row">
        <h1>Sent Notifications</h1>
        <span className="notifications-click-hint">Click card for details</span>
      </div>
    </div>
  );
}

// Reuse from AlertsView.jsx (or tweak slightly)
function DetailItem({ label, value }) {
  return (
    <div className="notifications-detail-item">
      <strong>{label}:</strong> {value}
    </div>
  );
}

function LoadMoreButton({ loading, onClick }) {
  return (
    <button 
      className="notifications-load-more-btn" 
      onClick={onClick} 
      disabled={loading}
    >
      {loading ? "Loading..." : "Load More"}
    </button>
  );
}

