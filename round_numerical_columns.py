import csv

input_file = 'mock_water_usage_data.csv'
output_file = 'rounded_water_usage_data.csv'

with open(input_file, mode='r') as infile, open(output_file, mode='w', newline='') as outfile:
    reader = csv.reader(infile)
    writer = csv.writer(outfile)
    
    header = next(reader)
    writer.writerow(header)
    
    for row in reader:
        rounded_row = [round(float(value)) if value.replace('.', '', 1).isdigit() else value for value in row]
        writer.writerow(rounded_row)
