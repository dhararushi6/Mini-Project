
from pypdf import PdfReader
import os

# Folder paths
input_folder = "1_Legal_Documents"
output_folder = "2_Extracted_Text"

# Create output folder if it does not exist
os.makedirs(output_folder, exist_ok=True)

# Read all PDF files
for filename in os.listdir(input_folder):

    if filename.lower().endswith(".pdf"):

        pdf_path = os.path.join(input_folder, filename)

        reader = PdfReader(pdf_path)

        text = ""

        # Extract text from every page
        for page in reader.pages:
            text += page.extract_text() or ""

        # Save extracted text
        output_name = filename[:-4] + ".txt"

        output_path = os.path.join(output_folder, output_name)

        with open(output_path, "w", encoding="utf-8") as file:
            file.write(text)

        print(filename, "extracted successfully!")

print("All PDF documents processed!")
