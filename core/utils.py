
import os
from typing import List
import pdfplumber
import pandas as pd
from PIL import Image
import pytesseract


def read_pdf(path: str) -> str:
    """Read text from a PDF file using pdfplumber."""
    text_pages = []
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            txt = page.extract_text()
            if txt:
                text_pages.append(txt)
    return "\n".join(text_pages)


def read_txt(path: str) -> str:
    with open(path, 'r', encoding='utf-8', errors='ignore') as f:
        return f.read()


def read_csv(path: str) -> str:
    """Read CSV file and convert to structured text representation."""
    try:
        df = pd.read_csv(path)
        
        # Create a structured text representation
        text_parts = []
        
        # Add header information
        text_parts.append(f"CSV File: {os.path.basename(path)}")
        text_parts.append(f"Columns: {', '.join(df.columns.tolist())}")
        text_parts.append(f"Number of rows: {len(df)}")
        text_parts.append("\n--- Data ---\n")
        
        # Add each row in a readable format
        for idx, row in df.iterrows():
            row_text = f"Row {idx + 1}:"
            for col in df.columns:
                value = row[col]
                row_text += f"\n  {col}: {value}"
            text_parts.append(row_text)
            text_parts.append("")  # Empty line between rows
        
        # Add summary statistics for numeric columns
        numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
        if numeric_cols:
            text_parts.append("\n--- Summary Statistics ---\n")
            for col in numeric_cols:
                text_parts.append(f"{col}:")
                text_parts.append(f"  Mean: {df[col].mean():.2f}")
                text_parts.append(f"  Min: {df[col].min():.2f}")
                text_parts.append(f"  Max: {df[col].max():.2f}")
                text_parts.append("")
        
        return "\n".join(text_parts)
    except Exception as e:
        return f"Error reading CSV file {path}: {str(e)}"


def read_image(path: str) -> str:
    """Extract text from image using Tesseract OCR."""
    try:
        # Open image using PIL
        img = Image.open(path)
        
        # Extract text using pytesseract
        text = pytesseract.image_to_string(img)
        
        if not text.strip():
            return f"Image file: {os.path.basename(path)}\nNo text detected in this image."
        
        # Add metadata
        result = f"Image file: {os.path.basename(path)}\n"
        result += f"Image size: {img.size[0]}x{img.size[1]} pixels\n"
        result += "\n--- Extracted Text ---\n\n"
        result += text
        
        return result
    except pytesseract.TesseractNotFoundError:
        return f"Error: Tesseract OCR is not installed. Please install it using: brew install tesseract"
    except Exception as e:
        return f"Error reading image file {path}: {str(e)}"


def load_documents_from_dir(directory: str, extensions=None) -> List[dict]:
    """Walk directory and return list of documents as dicts: {"id","text","meta"}

    extensions: list like ['.pdf', '.txt', '.csv', '.jpg', '.png']
    """
    if extensions is None:
        extensions = ['.pdf', '.txt', '.csv', '.jpg', '.jpeg', '.png', '.tiff', '.bmp']

    docs = []
    for root, _, files in os.walk(directory):
        for fname in files:
            _, ext = os.path.splitext(fname)
            if ext.lower() in extensions:
                path = os.path.join(root, fname)
                try:
                    if ext.lower() == '.pdf':
                        text = read_pdf(path)
                    elif ext.lower() == '.csv':
                        text = read_csv(path)
                    elif ext.lower() in ['.jpg', '.jpeg', '.png', '.tiff', '.bmp']:
                        text = read_image(path)
                    else:
                        text = read_txt(path)
                except Exception as e:
                    print(f"Failed to read {path}: {e}")
                    continue
                docs.append({
                    'id': os.path.relpath(path, directory),
                    'text': text,
                    'meta': {'source': path}
                })
    return docs


def chunk_text(text: str, chunk_size: int = 1000, overlap: int = 200):
    """Simple sliding window text chunking."""
    if not text:
        return []
    text = text.replace('\r', '')
    tokens = text.split()
    chunks = []
    start = 0
    while start < len(tokens):
        end = min(len(tokens), start + chunk_size)
        chunk = ' '.join(tokens[start:end])
        chunks.append(chunk)
        start = end - overlap
        if start < 0:
            start = 0
        if end == len(tokens):
            break
    return chunks
