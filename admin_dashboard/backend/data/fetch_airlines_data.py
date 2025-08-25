import requests
import csv
import json

# URL of the OpenFlights airlines dataset
url = "https://raw.githubusercontent.com/jpatokal/openflights/master/data/airlines.dat"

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

# Prepare a dictionary to store the parsed airlines data
airlines_data = {}

# Iterate through each row of the CSV data
for row in csv_reader:
    # ICAO code is in column 4 (index 3)
    icao_code = row[4]

    # IATA code is in column 3 (index 2)
    iata_code = row[3]

    # Airline name is in column 2 (index 1)
    airline_name = row[1] if row[1] != "\\N" else None

    # Country is in column 7 (index 6) - corrected column
    country = row[6] if row[6] != "\\N" else None

    # Ensure the ICAO code is valid and not empty
    if icao_code != "\\N":
        airlines_data[icao_code] = {
            "iata": iata_code if iata_code != "\\N" else None,
            "name": airline_name,
            "country": country
        }

# Output filename
output_filename = 'airlines_data.json'

# Write the airlines data to a JSON file
with open(output_filename, 'w', encoding='utf-8') as json_file:
    json.dump(airlines_data, json_file, indent=4)

print(f"Airlines data has been saved to {output_filename}")
