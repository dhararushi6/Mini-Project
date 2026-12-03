
import os
import json
from langchain_text_splitters import RecursiveCharacterTextSplitter

# Get main project folder
base_folder = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

input_folder = os.path.join(base_folder, "3_Cleaned_Text")
output_folder = os.path.join(base_folder, "4_Chunks")

os.makedirs(output_folder, exist_ok=True)

# Define chunking method
splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=50
)

# Process all cleaned text files
for filename in os.listdir(input_folder):

    if filename.endswith(".txt"):

        file_path = os.path.join(input_folder, filename)

        with open(file_path, "r", encoding="utf-8") as file:
            text = file.read()

        # Split text into chunks
        chunks = splitter.split_text(text)

        chunk_data = []

        for i, chunk in enumerate(chunks):

            chunk_data.append({
                "chunk_id": f"{filename}_{i+1}",
                "source_file": filename,
                "chunk_text": chunk
            })

        # Save chunks as JSON
        output_name = filename.replace(".txt", ".json")
        output_path = os.path.join(output_folder, output_name)

        with open(output_path, "w", encoding="utf-8") as file:
            json.dump(chunk_data, file, indent=4, ensure_ascii=False)

        print(filename, "split into", len(chunks), "chunks!")

print("All documents chunked successfully!")
