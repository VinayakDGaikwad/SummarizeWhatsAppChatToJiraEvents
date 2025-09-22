import openai
import time
import json


# Function to read the text file
def read_text_file(file_path):
    print(f"Reading the text file from {file_path}...")
    with open(file_path, 'r', encoding='utf-8') as file:
        content = file.read()
    print("Text file read successfully.")
    return content


# Function to split text into chunks of specified size
def split_text_into_chunks(text, max_chunk_size=3000):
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


# Function to call OpenAI GPT-4 API for summarization with retry on rate limit
def summarize_chunk_with_retry(chunk, api_key, max_retries=5):
    openai.api_key = api_key
    retries = 0

    print("Starting to summarize a chunk of text...")

    while retries < max_retries:
        try:
            print(f"Attempting to summarize the chunk (try {retries + 1})...")
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a helpful assistant that summarizes text."},
                    {"role": "user", "content": f"Summarize the following text in bullet points so that I can make Jira timeline entries:\n\n{chunk}"}
                ],
                max_tokens=300  # Adjust depending on the desired length of each summary
            )
            print("Chunk summarized successfully.")
            return response['choices'][0]['message']['content']
        except openai.error.RateLimitError as e:
            retry_delay = float(e.headers.get("Retry-After", 1))  # Get retry delay from headers or default to 1s
            print(f"Rate limit reached: {str(e)}. Retrying in {retry_delay} seconds.")
            time.sleep(retry_delay)
            retries += 1
        except Exception as e:
            print(f"Error summarizing chunk: {e}")
            return None
    print("Max retries reached. Skipping this chunk.")
    return None


# Function to save summaries to a JSON file (to keep progress)
def save_summaries_to_file(summaries, output_file_path):
    print(f"Saving progress to {output_file_path}...")
    with open(output_file_path, 'w', encoding='utf-8') as f:
        json.dump(summaries, f, ensure_ascii=False, indent=4)
    print("Progress saved.")


# Function to load previously saved summaries (if resuming)
def load_saved_summaries(output_file_path):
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
def summarize_text_file(file_path, api_key, output_file_path='summaries.json'):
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
        summary = summarize_chunk_with_retry(chunk, api_key)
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
    # Specify the path to the txt file and your OpenAI API key
    txt_file_path = "summaries.json"  # Replace with your file path
    api_key = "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"  # Replace with your actual OpenAI API key

    output_file_path = "summaries2.md"  # File to store progress

    # Get the summarized text
    summary = summarize_text_file(txt_file_path, api_key, output_file_path)

    # Print or save the summary
    print("Final Summary:\n", summary)