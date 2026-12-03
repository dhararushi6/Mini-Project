
import os
import re

# Get the main project folder
base_folder = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

input_folder = os.path.join(base_folder, "2_Extracted_Text")
output_folder = os.path.join(base_folder, "3_Cleaned_Text")

os.makedirs(output_folder, exist_ok=True)

# Process all extracted text files
for filename in os.listdir(input_folder):

    if filename.endswith(".txt"):

        input_path = os.path.join(input_folder, filename)

        with open(input_path, "r", encoding="utf-8") as file:
            text = file.read()

        # Remove unwanted null characters and page breaks
        text = text.replace("\x00", "")
        text = text.replace("\f", "\n")

        # Remove extra spaces and tabs
        text = re.sub(r"[ \t]+", " ", text)

        # Remove unnecessary spaces at line beginnings and endings
        lines = [line.strip() for line in text.splitlines()]
        text = "\n".join(lines)

        # Reduce multiple blank lines
        text = re.sub(r"\n{3,}", "\n\n", text)

        # Save cleaned text
        output_path = os.path.join(output_folder, filename)

        with open(output_path, "w", encoding="utf-8") as file:
            file.write(text)

        print(filename, "cleaned successfully!")

print("All documents cleaned successfully!")
