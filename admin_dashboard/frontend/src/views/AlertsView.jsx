import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import './AlertsView.css';

export default function AlertsView() {
  const [alerts, setAlerts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [page, setPage] = useState(1);
  const [hasMore, setHasMore] = useState(true);
  const [flippedCards, setFlippedCards] = useState({});

  const apiUrl = `${import.meta.env.VITE_API_URL}/alerts/recent`;
  const token = localStorage.getItem('auth_token');

  useEffect(() => {
    let isMounted = true;
    const controller = new AbortController();

    const fetchAlerts = async () => {
      try {
        setLoading(true);
        const response = await fetch(`${apiUrl}?page=${page}&limit=10`, {
          headers: { Authorization: `Bearer ${token}` },
          signal: controller.signal,
        });

        if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);

        const { data: rawData, has_more } = await response.json();
        if (!Array.isArray(rawData)) throw new Error('Expected array data');

        const parsedData = parseAlertData(rawData);
        if (isMounted) {
          setAlerts((prev) => (page === 1 ? parsedData : [...prev, ...parsedData]));
          setHasMore(has_more);
        }
      } catch (err) {
        if (err.name !== 'AbortError' && isMounted) {
          console.error('Fetch error:', err);
          setError(err.message);
        }
      } finally {
        if (isMounted) setLoading(false);
      }
    };

    fetchAlerts();
    return () => {
      isMounted = false;
      controller.abort();
    };
  }, [page, apiUrl, token]);

  const parseAlertData = (rawData) => {
    return rawData.map((item) => ({
      id: item.id,
      flight_number: item.flight_number,
      iata_flight_number: item.iata_flight_number,
      airline_name: item.airline_name,
      flight_date: new Date(item.flight_date).toLocaleDateString(),
      origin: item.origin,
      origin_iata: item.origin_iata,
      origin_airport: item.origin_airport,
      origin_country: item.origin_country,
      destination: item.destination,
      destination_iata: item.destination_iata,
      destination_airport: item.destination_airport,
      destination_country: item.destination_country,
      reason: item.reason,
      cancelled_at: new Date(item.cancelled_at).toLocaleString(),
      source: item.source,
    }));
  };

  const handleLoadMore = () => setPage((prev) => prev + 1);
  const toggleCard = (id) => setFlippedCards((prev) => ({ ...prev, [id]: !prev[id] }));

  if (loading && page === 1) return <LoadingView />;
  if (error) return <ErrorView error={error} />;
  if (alerts.length === 0) return <EmptyView />;

  return (
    <div className="alerts-container">
      <Header />

      <div className="alerts-grid">
        {alerts.map((alert) => (
          <AlertCard
            key={alert.id}
            alert={alert}
            isFlipped={flippedCards[alert.id]}
            onToggle={() => toggleCard(alert.id)}
          />
        ))}
      </div>

      {hasMore && <LoadMoreButton loading={loading} onClick={handleLoadMore} />}
    </div>
  );
}

// Component Sub-parts
function LoadingView() {
  return (
    <div className="loading-view">
      <div>Loading alerts...</div>
    </div>
  );
}

function ErrorView({ error }) {
  return (
    <div className="error-view">
      <div>Error: {error}</div>
    </div>
  );
}

function EmptyView() {
  return (
    <div className="empty-view">
      <div>No alerts found</div>
      <Link to="/" className="back-link">
        ← Back to Home
      </Link>
    </div>
  );
}

function Header() {
  return (
    <div className="header">
      <Link to="/" className="back-link">
        ← Back to Home
      </Link>
      <div className="header-row">
        <h1>Recent Flight Cancellations</h1>
        <span className="click-hint-inline">Click card for details</span>
      </div>
    </div>
  );
}

function AlertCard({ alert, isFlipped, onToggle }) {
  return (
    <div className="card-container" onClick={onToggle}>
      <div className={`card-inner ${isFlipped ? 'flipped' : ''}`}>
        <CardFront alert={alert} />
        <CardBack alert={alert} />
      </div>
    </div>
  );
}

function CardFront({ alert }) {
  return (
    <div className="card-face card-front">
      <div className="card-header">
        <div>
          <div className="flight-number">{alert.iata_flight_number}</div>
          <div className="flight-date">{alert.flight_date}</div>
        </div>
        <div>
          <div className="status-badge">{alert.reason}</div>
          <div className="source-badge">[{alert.source}]</div>
        </div>
      </div>

      <div className="route">
        <AirportInfo code={alert.origin_iata} name={alert.origin_airport} country={alert.origin_country} />
        <div className="arrow">→</div>
        <AirportInfo
          code={alert.destination_iata}
          name={alert.destination_airport}
          country={alert.destination_country}
        />
      </div>

      <div className="cancelled-time">Airline: {alert.airline_name}</div>
      <div className="cancelled-time">Cancelled: {alert.cancelled_at}</div>
    </div>
  );
}

function CardBack({ alert }) {
  return (
    <div className="card-face card-back">
      <div className="card-header">
        <div>
          <div className="flight-number">{alert.flight_number}</div>
          <div className="flight-date">{alert.flight_date}</div>
        </div>
        <div>
          <div className="status-badge">{alert.reason}</div>
          <div className="source-badge">[{alert.source}]</div>
        </div>
      </div>

      <div className="route">
        <AirportInfo code={alert.origin} name={alert.origin_airport} country={alert.origin_country} />
        <div className="arrow">→</div>
        <AirportInfo code={alert.destination} name={alert.destination_airport} country={alert.destination_country} />
      </div>

      <div className="cancelled-time">Airline: {alert.airline_name}</div>
      <div className="cancelled-time">Cancelled: {alert.cancelled_at}</div>
    </div>
  );
}

function AirportInfo({ code, name, country }) {
  console.log('country data:', country);

  return (
    <div className="airport">
      <div className="code">{code}</div>
      <div className="name">{name}</div>
      <div className="country">
        {country}
      </div>
    </div>
  );
}

function DetailItem({ label, value }) {
  return (
    <div className="detail-item">
      <strong>{label}:</strong> {value}
    </div>
  );
}

function LoadMoreButton({ loading, onClick }) {
  return (
    <div className="load-more-container">
      <button onClick={onClick} disabled={loading} className={`load-more-btn ${loading ? 'loading' : ''}`}>
        {loading ? 'Loading...' : 'Load More'}
      </button>
    </div>
  );
}
