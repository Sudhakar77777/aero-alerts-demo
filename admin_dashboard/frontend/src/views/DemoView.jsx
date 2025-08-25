import React, { useState, useEffect } from 'react';
import { generateBooking } from './DemoGenData';
import { Tabs, Tab, Button } from 'react-bootstrap';

export default function DemoView() {
  // Step 1: States
  const [activeTab, setActiveTab] = useState('step1');
  const [formData, setFormData] = useState(generateBooking());

  // Step 2: States
  const [cancelEventForm, setCancelEventForm] = useState({
    ident: '',
    flight_date: '',
    orig: '',
    dest: '',
    facility_name: '',
  });

  const [generatedCancelPayload, setGeneratedCancelPayload] = useState({});
  const [kafkaPayload, setKafkaPayload] = useState({});

  /* STEP 1 JS Block - Begins */
  // Step 1: Handlers
  // Handler for changing input data
  const handleChange = (e) => {
    const { name, value } = e.target;
    if (name.startsWith('customer.')) {
      const key = name.split('.')[1];
      setFormData((prev) => ({
        ...prev,
        customer: { ...prev.customer, [key]: value },
      }));
    } else {
      setFormData((prev) => ({ ...prev, [name]: value }));
    }
  };

  // Handler for selecting sample data
  const handleGenerateSample = () => {
    const newSample = generateBooking();
    setFormData(newSample);
  };

  // Submit booking API call
  const submitBooking = async (formData) => {
    try {
      const url_localhost = 'http://localhost:8003/bookings';
      //const url_container = "http://customer_inventory:8000/bookings";
      const response = await fetch(url_localhost, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          accept: 'application/json',
        },
        body: JSON.stringify(formData),
      });

      if (response.ok) {
        const data = await response.json();
        alert('Booking successfully submitted!');
      } else {
        alert('Failed to submit booking');
      }
    } catch (error) {
      console.error('Error submitting booking:', error);
      alert('An error occurred while submitting the booking');
    }
  };

  /* STEP 1 JS Block - Ends */

  /* STEP 2 JS Block - Begins */

  function toDateOnly(dateInput) {
    if (typeof dateInput === 'string' && /^\d{4}-\d{2}-\d{2}/.test(dateInput)) {
      return dateInput.slice(0, 10);
    }

    try {
      const date = new Date(dateInput);
      const year = date.getFullYear();
      const month = String(date.getMonth() + 1).padStart(2, '0');
      const day = String(date.getDate()).padStart(2, '0');
      return `${year}-${month}-${day}`;
    } catch {
      return '';
    }
  }

  const flightRoutes = {
    IGO2356: { orig: 'VISR', dest: 'VIDP' },
    AXM4321: { orig: 'VAAH', dest: 'VABB' },
    GOW1052: { orig: 'VOGO', dest: 'VABB' },
    IGO1987: { orig: 'VISR', dest: 'VIDP' },
    AXM3033: { orig: 'VAAH', dest: 'VABB' },
    GOW2205: { orig: 'VOGO', dest: 'VABB' },
    IGO3144: { orig: 'VISR', dest: 'VIDP' },
    AXM4550: { orig: 'VAAH', dest: 'VABB' },
    GOW1278: { orig: 'VOGO', dest: 'VABB' },
    IGO2765: { orig: 'VISR', dest: 'VIDP' },
  };

  const convertToKafkaCommand = (payload) => {
    const jsonString = JSON.stringify(payload);
    //echo '{"pitr":"1759458600","type":"cancellation","ident":"AIC2428","aircrafttype":"A320","dest":"VIDP","orig":"VABB","id":"AIC2428-1759372200-fa-0001","fdt":"1759458600","edt":"1759458600","eta":"1759458600","ete":"3600","facility_hash":"AB123456789XYZ99","facility_name":"IndiGo Ops Center","speed":"420","status":"X","trueCancel":"1"}' \
    // | docker exec -i kafka kafka-console-producer.sh --broker-list kafka:9092 --topic events
    return `echo '${jsonString}' | docker exec -i kafka kafka-console-producer.sh --broker-list kafka:9092 --topic events`;
  };

  //Populate default data from Tab1 to Tab2
  useEffect(() => {
    if (formData.flight_id && formData.flight_date) {
      const { orig, dest } = flightRoutes[formData.flight_id] || { orig: '', dest: '' };
      setCancelEventForm((prev) => ({
        ...prev,
        ident: formData.flight_id,
        flight_date: toDateOnly(formData.flight_date) || '',
        orig, // Set the origin ICAO code from flightRoutes
        dest, // Set the destination ICAO code from flightRoutes
        facility_name: `${formData.flight_id.slice(0, 2).toUpperCase()} Operations Center`,
      }));
    }
  }, [formData]);

  //Populate latest cancel event data based on Tab2 field values
  useEffect(() => {
    const { ident, flight_date, orig, dest, facility_name } = cancelEventForm;
    if (!ident || !flight_date) return;

    // Convert flight_date to epoch (seconds)
    const edt = Math.floor(new Date(flight_date).getTime() / 1000);

    // Generate a random value for fdt (±5 to 10 minutes from edt)
    const randomAdjustment = (Math.random() * (10 * 60) + 5 * 60) * (Math.random() < 0.5 ? -1 : 1); // Random adjustment between -10 and +10 minutes
    const fdt = edt + Math.floor(randomAdjustment);

    // Generate eta: Random value between 1-3 hours after edt
    const ete = Math.floor(Math.random() * (3 * 60 * 60 - 1 * 60 * 60 + 1) + 1 * 60 * 60); // Random value between 1-3 hours in seconds
    const eta = edt + ete;

    // Generate pitr (current epoch)
    const pitr = Math.floor(new Date().getTime() / 1000); // Current time in epoch format

    // Random tail for unique ID
    const randTail = Math.random().toString(36).substring(2, 6);
    const id = `${ident}-${edt}-fa-${randTail}`;

    // Create the payload
    const payload = {
      pitr: pitr.toString(),
      type: 'cancellation',
      ident,
      aircrafttype: 'A320',
      dest,
      orig,
      id,
      fdt: fdt.toString(),
      edt: edt.toString(),
      eta: eta.toString(),
      ete: ete.toString(),
      facility_hash: 'AB123456789XYZ99',
      facility_name,
      speed: '420',
      status: 'X',
      trueCancel: '1',
    };

    // Update the state with the generated payload
    setKafkaPayload(payload); // send to api
    setGeneratedCancelPayload(convertToKafkaCommand(payload)); // show in screen
  }, [cancelEventForm]);

  const submitCancellation = async () => {
    const token = localStorage.getItem('auth_token');
    const apiUrl = `${import.meta.env.VITE_API_URL}/services/test-cancel`;

    try {
      const response = await fetch(apiUrl, {
        method: 'POST',
        headers: {
          Authorization: `Bearer ${token}`,
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(kafkaPayload),
      });

      if (!response.ok) throw new Error('Failed to inject cancellation event');

      const result = await response.json();
      alert('Cancellation Event Submitted ✅');
      console.log(result);
    } catch (err) {
      alert(`❌ ${err.message}`);
    }
  };

  /* STEP 2 JS Block - Ends */

  // Main JSX block
  return (
    <div className="container mt-4">
      <Tabs activeKey={activeTab} onSelect={(k) => setActiveTab(k)} className="mb-3">
        <Tab eventKey="step1" title="Step 1: API Call">
          {/* Sample Buttons */}
          <div className="mb-3 d-flex gap-2">
            <button className="btn btn-outline-primary" onClick={handleGenerateSample}>
              Gen Sample Data
            </button>
          </div>

          {/* Booking Form */}
          <form className="row g-3">
            <div className="col-md-4">
              <label className="form-label">PNR</label>
              <input className="form-control" name="pnr" value={formData.pnr} onChange={handleChange} />
            </div>
            <div className="col-md-4">
              <label className="form-label">First Name</label>
              <input className="form-control" name="first_name" value={formData.first_name} onChange={handleChange} />
            </div>
            <div className="col-md-4">
              <label className="form-label">Last Name</label>
              <input className="form-control" name="last_name" value={formData.last_name} onChange={handleChange} />
            </div>

            <div className="col-md-4">
              <label className="form-label">Flight ID (ICAO)</label>
              <input className="form-control" name="flight_id" value={formData.flight_id} onChange={handleChange} />
            </div>
            <div className="col-md-4">
              <label className="form-label">Flight Date</label>
              <input
                type="date"
                className="form-control"
                name="flight_date"
                value={formData.flight_date}
                onChange={handleChange}
              />
            </div>

            <div className="col-md-4">
              <label className="form-label">Email</label>
              <input
                className="form-control"
                name="customer.email"
                value={formData.customer.email}
                onChange={handleChange}
              />
            </div>
            <div className="col-md-4">
              <label className="form-label">Phone</label>
              <input
                className="form-control"
                name="customer.phone"
                value={formData.customer.phone}
                onChange={handleChange}
              />
            </div>
            <div className="col-md-4">
              <label className="form-label">WhatsApp</label>
              <input
                className="form-control"
                name="customer.whatsapp"
                value={formData.customer.whatsapp}
                onChange={handleChange}
              />
            </div>
            <div className="col-md-4">
              <label className="form-label">Notify Via</label>
              <input
                className="form-control"
                name="customer.notify_via"
                value={formData.customer.notify_via.join(',')}
                onChange={(e) => {
                  handleChange({
                    target: {
                      name: 'customer.notify_via',
                      value: e.target.value.split(',').map((v) => v.trim()),
                    },
                  });
                }}
              />
            </div>
          </form>

          {/* Submit Booking Button */}
          <div>&nbsp;</div>
          <div className="mb-4">
            <button className="btn btn-primary w-100" onClick={() => submitBooking(formData)}>
              Submit Booking
            </button>
          </div>

          {/* Generated JSON */}
          <div className="mt-4">
            <label className="form-label">Generated JSON</label>
            <textarea className="form-control" rows={10} value={JSON.stringify(formData, null, 2)} readOnly />
          </div>
        </Tab>

        <Tab eventKey="step2" title="Step 2: Cancel Flight">
          <form className="row g-3 mt-3">
            <div className="col-md-6">
              <label className="form-label">Ident (Flight ID)</label>
              <input
                className="form-control"
                name="ident"
                value={cancelEventForm.ident || ''}
                onChange={(e) => setCancelEventForm({ ...cancelEventForm, ident: e.target.value })}
              />
            </div>
            <div className="col-md-6">
              <label className="form-label">Flight Date</label>
              <input
                type="date"
                className="form-control"
                name="flight_date"
                value={cancelEventForm.flight_date || ''}
                onChange={(e) => setCancelEventForm({ ...cancelEventForm, flight_date: e.target.value })}
              />
            </div>

            <div className="col-md-6">
              <label className="form-label">Origin</label>
              <input
                className="form-control"
                name="orig"
                value={cancelEventForm.orig || ''}
                onChange={(e) => setCancelEventForm({ ...cancelEventForm, orig: e.target.value })}
              />
            </div>
            <div className="col-md-6">
              <label className="form-label">Destination</label>
              <input
                className="form-control"
                name="dest"
                value={cancelEventForm.dest || ''}
                onChange={(e) => setCancelEventForm({ ...cancelEventForm, dest: e.target.value })}
              />
            </div>

            <div className="col-md-12">
              <label className="form-label">Facility Name</label>
              <input
                className="form-control"
                name="facility_name"
                value={cancelEventForm.facility_name || ''}
                onChange={(e) => setCancelEventForm({ ...cancelEventForm, facility_name: e.target.value })}
              />
            </div>

            <Button className="w-100 mt-3" onClick={submitCancellation}>
              Submit Cancellation Event
            </Button>

            <div className="mt-4">
              <label className="form-label">Generated Kafka Cancellation Event</label>
              <textarea
                className="form-control"
                rows={4}
                value={generatedCancelPayload}
                readOnly
                style={{ color: 'transparent', backgroundColor: 'transparent' }}
              />
            </div>
          </form>
        </Tab>
      </Tabs>
    </div>
  );
}
