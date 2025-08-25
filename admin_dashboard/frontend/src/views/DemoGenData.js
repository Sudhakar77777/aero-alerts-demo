// Function to generate booking data
export function generateBooking() {
  const bookings = [
    {
      pnr: '9X2CJB',
      first_name: 'Virat',
      last_name: 'Kohli',
      flight_id: 'IGO2356',
      flight_date: '2025-08-12',
      customer: {
        email: 'viratk@crickmail.com',
        phone: '+919812345678',
        whatsapp: '+919812345678',
        notify_via: ['whatsapp', 'email'],
      },
    },
    {
      pnr: '5PLNVC',
      first_name: 'Rohit',
      last_name: 'Sharma',
      flight_id: 'AXM4321',
      flight_date: '2025-08-17',
      customer: {
        email: 'rohitsh@fastmail.in',
        phone: '+919833445566',
        whatsapp: '+919833445566',
        notify_via: ['whatsapp', 'email'],
      },
    },
    {
      pnr: '3ZREVB',
      first_name: 'KL',
      last_name: 'Rahul',
      flight_id: 'GOW1052',
      flight_date: '2025-08-19',
      customer: {
        email: 'klrahul@zippymail.net',
        phone: '+919844556677',
        whatsapp: '+919844556677',
        notify_via: ['whatsapp', 'email'],
      },
    },
    {
      pnr: '8MDKLW',
      first_name: 'Hardik',
      last_name: 'Pandya',
      flight_id: 'IGO1987',
      flight_date: '2025-08-21',
      customer: {
        email: 'hardik.pandya@fandomail.org',
        phone: '+919822233344',
        whatsapp: '+919822233344',
        notify_via: ['whatsapp', 'email'],
      },
    },
    {
      pnr: '2BRHMC',
      first_name: 'Ravindra',
      last_name: 'Jadeja',
      flight_id: 'AXM3033',
      flight_date: '2025-08-23',
      customer: {
        email: 'ravindra.j@cricketer.io',
        phone: '+919877665544',
        whatsapp: '+919877665544',
        notify_via: ['whatsapp', 'email'],
      },
    },
    {
      pnr: '6NYTAV',
      first_name: 'Shubman',
      last_name: 'Gill',
      flight_id: 'GOW2205',
      flight_date: '2025-08-25',
      customer: {
        email: 'shubgill@indiacricket.org',
        phone: '+919899887766',
        whatsapp: '+919899887766',
        notify_via: ['whatsapp', 'email'],
      },
    },
    {
      pnr: '7CZMXD',
      first_name: 'Sanju',
      last_name: 'Samson',
      flight_id: 'IGO3144',
      flight_date: '2025-08-27',
      customer: {
        email: 'sanjusamson@flymail.com',
        phone: '+919844556688',
        whatsapp: '+919844556688',
        notify_via: ['whatsapp', 'email'],
      },
    },
    {
      pnr: '4HXLYT',
      first_name: 'Ruturaj',
      last_name: 'Gaikwad',
      flight_id: 'AXM4550',
      flight_date: '2025-08-29',
      customer: {
        email: 'rutu.gaikwad@travelbuzz.co',
        phone: '+919800998877',
        whatsapp: '+919800998877',
        notify_via: ['whatsapp', 'email'],
      },
    },
    {
      pnr: '1MGQLC',
      first_name: 'Suryakumar',
      last_name: 'Yadav',
      flight_id: 'GOW1278',
      flight_date: '2025-08-30',
      customer: {
        email: 'skyadav@skyfly.net',
        phone: '+919866554433',
        whatsapp: '+919866554433',
        notify_via: ['whatsapp', 'email'],
      },
    },
    {
      pnr: '0DLQFR',
      first_name: 'Mohammed',
      last_name: 'Siraj',
      flight_id: 'IGO2765',
      flight_date: '2025-08-31',
      customer: {
        email: 'sirajm@fastjet.in',
        phone: '+919833222111',
        whatsapp: '+919833222111',
        notify_via: ['whatsapp', 'email'],
      },
    },
  ];

  const randomIndex = Math.floor(Math.random() * bookings.length);
  return bookings[randomIndex];
}
