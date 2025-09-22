import time
import json
from ollama import chat
from typing import List, Optional


# Function to read the text file
def read_text_file(file_path: str) -> str:
    print(f"Reading the text file from {file_path}...")
    with open(file_path, 'r', encoding='utf-8') as file:
        content = file.read()
    print("Text file read successfully.")
    return content


# Function to split text into chunks of specified size
def split_text_into_chunks(text: str, max_chunk_size: int = 3000) -> List[str]:
    print("Splitting the text into manageable chunks...")
    chunks = []
    start = 0
    while start < len(text):
        end = min(start + max_chunk_size, len(text))
        # Ensure not to split a sentence in the middle
        if end < len(text):
            while end > start and text[end] not in ['.', '!', '?']:
                end -= 1
        chunks.append(text[start:end + 1].strip())
        start = end + 1
    print(f"Text split into {len(chunks)} chunks.")
    return chunks


# Function to call Ollama for summarization with retry on errors
def summarize_chunk_with_retry(chunk: str, model: str, max_retries: int = 5) -> Optional[str]:
    retries = 0
    print("Starting to summarize a chunk of text...")

    while retries < max_retries:
        try:
            print(f"Attempting to summarize the chunk (try {retries + 1})...")
            response = chat(
                model=model,
                messages=[
                    {"role": "system",
                     "content": "You are a helpful assistant that summarizes text. "
                                "example: "},
                    {"role": "user",
                     "content": f"Summarize the following text in bullet points so that I can make Jira timeline entries:\n\n{chunk}"}
                ]
            )
            print("Chunk summarized successfully.")
            return response.message.content
        except Exception as e:
            print(f"Error summarizing chunk: {e}")
            retry_delay = 2 ** retries  # Exponential backoff
            print(f"Retrying in {retry_delay} seconds...")
            time.sleep(retry_delay)
            retries += 1

    print("Max retries reached. Skipping this chunk.")
    return None


# Function to save summaries to a JSON file (to keep progress)
def save_summaries_to_file(summaries: List[str], output_file_path: str) -> None:
    print(f"Saving progress to {output_file_path}...")
    with open(output_file_path, 'w', encoding='utf-8') as f:
        json.dump(summaries, f, ensure_ascii=False, indent=4)
    print("Progress saved.")


# Function to load previously saved summaries (if resuming)
def load_saved_summaries(output_file_path: str) -> List[str]:
    try:
        print(f"Loading previous summaries from {output_file_path}...")
        with open(output_file_path, 'r', encoding='utf-8') as f:
            summaries = json.load(f)
        print(f"Loaded {len(summaries)} summaries from the file.")
        return summaries
    except FileNotFoundError:
        print("No previous summaries found. Starting fresh.")
        return []


# Main function to process the file and summarize it
def summarize_text_file(file_path: str, model: str, output_file_path: str = 'summaries.json') -> str:
    print("Starting the summarization process...")

    # Read the file
    text = read_text_file(file_path)

    # Split text into smaller chunks
    chunks = split_text_into_chunks(text, max_chunk_size=3000)

    # Load saved summaries to avoid redoing work
    summaries = load_saved_summaries(output_file_path)

    # Start summarizing each chunk, skipping already summarized chunks
    for i, chunk in enumerate(chunks):
        if i < len(summaries):
            print(f"Skipping chunk {i + 1} (already summarized).")
            continue
        print(f"Summarizing chunk {i + 1}/{len(chunks)}...")
        summary = summarize_chunk_with_retry(chunk, model)
        if summary:
            summaries.append(summary)
            save_summaries_to_file(summaries, output_file_path)  # Save after each successful summary
            print(f"Successfully summarized chunk {i + 1}.")
        else:
            print(f"Failed to summarize chunk {i + 1}. Moving to the next one.")

    # Combine all summaries into one full summary
    full_summary = "\n".join(summaries)
    print("Summarization process completed.")

    return full_summary


# Example usage
if __name__ == "__main__":
    # Specify the path to the input txt file
    input_file_path = "summaries.json"  # Replace with your input file path

    # Specify the Ollama model to use
    ollama_model = "gemma3"  # Replace with your preferred Ollama model

    # Specify output file for storing progress
    output_file_path = "summaries2.md"

    # Get the summarized text
    summary = summarize_text_file(input_file_path, ollama_model, output_file_path)

    # Print or save the final summary
    print("Final Summary:\n", summary)

    # Optionally save the final summary to a separate file
    with open("final_summary.txt", 'w', encoding='utf-8') as f:
        f.write(summary)
    print("Final summary saved to final_summary.txt")