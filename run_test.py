# run_test.py
from custom_reader import CustomCSVReader
from custom_writer import CustomCSVWriter

# Read and print
print("READER OUTPUT:")
for row in CustomCSVReader("tests/test_in.csv"):
    print(repr(row))

# Create rows and write to file using writer
rows = [
    ["a", "b", "c"],
    ["one", "two,with,commas", "three"],
    ["line with\nnewline", 'embedded "quote" here', "simple"],
    ["empty_field", "", "end"],
    ["", "quoted empty", "end"]
]

w = CustomCSVWriter("tests/test_out.csv")
w.write_rows(rows)
w.close()

# Confirm Python's csv.reader can parse test_out.csv
import csv
print("\nPARSER OUTPUT using builtin csv.reader on test_out.csv:")
with open("tests/test_out.csv", newline="", encoding="utf-8") as f:
    r = csv.reader(f)
    for row in r:
        print(repr(row))
