import requests
import csv
import json

# URL of the OpenFlights airports dataset
url = "https://raw.githubusercontent.com/jpatokal/openflights/master/data/airports.dat"

# Fetch the CSV data
response = requests.get(url)

if response.status_code != 200:
    print("Error fetching the data!")
    exit()

# Split the CSV content into rows and columns
csv_content = response.text.splitlines()
csv_reader = csv.reader(csv_content)

# Skip the first row (headers) because it's just column names
header = next(csv_reader)

# Prepare a dictionary to store the parsed airports data
airports_data = {}

# Iterate through each row of the CSV data
for row in csv_reader:
    # ICAO code is in column 6 (index 5)
    icao_code = row[5]

    # IATA code is in column 5 (index 4)
    iata_code = row[4]

    # Airport name is in column 2 (index 1)
    airport_name = row[1] if row[1] != "\\N" else None

    # Latitude is in column 8 (index 7)
    latitude = row[6]

    # Longitude is in column 9 (index 8)
    longitude = row[7]

    # Country is in column 4 (index 3)
    country = row[3] if row[3] != "\\N" else None

    # Ensure the ICAO code is valid and not empty
    if icao_code != "\\N" and icao_code != "":
        airports_data[icao_code] = {
            "iata": iata_code if iata_code != "\\N" else None,
            "name": airport_name,
            "latitude": latitude,
            "longitude": longitude,
            "country": country
        }

# Output filename
output_filename = 'airports_data.json'

# Write the airports data to a JSON file
with open(output_filename, 'w', encoding='utf-8') as json_file:
    json.dump(airports_data, json_file, indent=4)

print(f"Airports data has been saved to {output_filename}")
