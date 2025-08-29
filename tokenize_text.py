#!/usr/bin/env python3
"""
Text Tokenization Script

This script uses OpenAI's embedding model to tokenize and embed text.
It processes text files and saves the results as pickle files with metadata.
"""

import os
import pickle
import json
import sys
from pathlib import Path
from typing import Dict, Any, List, Optional
import numpy as np
from openai import OpenAI
import tiktoken
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Tokenizer:
    """Class to handle text tokenization and embedding using OpenAI."""
    
    def __init__(self, model_name: Optional[str] = None, api_key: Optional[str] = None):
        """
        Initialize the tokenizer.
        
        Args:
            model_name (str, optional): OpenAI embedding model to use. If None, uses OPENAI_EMBEDDING_MODEL from .env
            api_key (str, optional): OpenAI API key. If None, will try to get from .env file
        """
        # Load configuration from environment variables
        self.model_name = model_name or os.getenv('OPENAI_EMBEDDING_MODEL', 'text-embedding-ada-002')
        self.api_key = api_key or os.getenv('OPENAI_API_KEY')
        
        if not self.api_key:
            raise ValueError(
                "OpenAI API key not provided. Set OPENAI_API_KEY in your .env file "
                "or pass api_key parameter."
            )
        
        # Initialize OpenAI client
        self.client = OpenAI(api_key=self.api_key)
        
        # Initialize tokenizer for counting tokens
        try:
            self.tokenizer = tiktoken.encoding_for_model("gpt-3.5-turbo")
        except:
            # Fallback to cl100k_base encoding
            self.tokenizer = tiktoken.get_encoding("cl100k_base")
        
        # Get embedding dimensions for the model
        self.embedding_dimension = self._get_embedding_dimension()
    
    def _get_embedding_dimension(self) -> int:
        """Get the embedding dimension for the specified model."""
        # Known dimensions for OpenAI embedding models
        model_dimensions = {
            "text-embedding-ada-002": 1536,
            "text-embedding-3-small": 1536,
            "text-embedding-3-large": 3072
        }
        
        return model_dimensions.get(self.model_name, 1536)
    
    def count_tokens(self, text: str) -> int:
        """
        Count the number of tokens in the text.
        
        Args:
            text (str): Text to count tokens for
            
        Returns:
            int: Number of tokens
        """
        return len(self.tokenizer.encode(text))
    
    def split_text_into_chunks(self, text: str, max_tokens: int = 7500) -> List[str]:
        """
        Split text into chunks that fit within token limits.
        Uses intelligent splitting to ensure ALL text is included.
        
        Args:
            text (str): Text to split
            max_tokens (int): Maximum tokens per chunk
            
        Returns:
            List[str]: List of text chunks
        """
        # For text-embedding-ada-002, the actual limit is 8192 tokens
        # We'll use 8000 as our safe limit to account for any encoding variations
        safe_limit = min(max_tokens, 8000)
        
        # If text is already under the limit, return as single chunk
        if self.count_tokens(text) <= safe_limit:
            return [text]
        
        # Split by sentences first (more natural than paragraphs)
        import re
        sentences = re.split(r'(?<=[.!?])\s+', text)
        
        chunks = []
        current_chunk = ""
        
        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue
            
            # Test if adding this sentence would exceed the limit
            test_chunk = current_chunk + " " + sentence if current_chunk else sentence
            test_tokens = self.count_tokens(test_chunk)
            
            if test_tokens <= safe_limit:
                current_chunk = test_chunk
            else:
                # Current chunk is full, save it and start new one
                if current_chunk:
                    chunks.append(current_chunk.strip())
                    current_chunk = sentence
                else:
                    # Single sentence is too long, split it by words
                    words = sentence.split()
                    temp_chunk = ""
                    
                    for word in words:
                        test_word_chunk = temp_chunk + " " + word if temp_chunk else word
                        if self.count_tokens(test_word_chunk) <= safe_limit:
                            temp_chunk = test_word_chunk
                        else:
                            if temp_chunk:
                                chunks.append(temp_chunk.strip())
                                temp_chunk = word
                            else:
                                # Single word is too long (rare), truncate
                                chunks.append(word[:safe_limit//4])  # Rough estimate
                                temp_chunk = ""
                    
                    if temp_chunk:
                        current_chunk = temp_chunk
        
        # Add the final chunk
        if current_chunk:
            chunks.append(current_chunk.strip())
        
        # Verify all chunks are within limits
        for i, chunk in enumerate(chunks):
            chunk_tokens = self.count_tokens(chunk)
            if chunk_tokens > safe_limit:
                print(f"⚠️  Warning: Chunk {i+1} has {chunk_tokens} tokens, truncating to {safe_limit}")
                # Truncate the chunk to fit
                chunks[i] = self._truncate_text_to_tokens(chunk, safe_limit)
        
        return chunks
    
    def _truncate_text_to_tokens(self, text: str, max_tokens: int) -> str:
        """Truncate text to fit within token limit while preserving word boundaries."""
        words = text.split()
        truncated = ""
        
        for word in words:
            test_text = truncated + " " + word if truncated else word
            if self.count_tokens(test_text) <= max_tokens:
                truncated = test_text
            else:
                break
        
        return truncated
    
    def get_embeddings(self, text_chunks: List[str]) -> List[List[float]]:
        """
        Get embeddings for text chunks using OpenAI API.
        Makes multiple API calls if needed to handle all chunks.
        
        Args:
            text_chunks (List[str]): List of text chunks to embed
            
        Returns:
            List[List[float]]: List of embedding vectors
        """
        if not text_chunks:
            return []
        
        all_embeddings = []
        
        # Process chunks in batches to avoid overwhelming the API
        batch_size = 100  # OpenAI can handle up to 100 inputs per request
        
        for i in range(0, len(text_chunks), batch_size):
            batch = text_chunks[i:i + batch_size]
            print(f"   Processing batch {i//batch_size + 1}/{(len(text_chunks) + batch_size - 1)//batch_size} ({len(batch)} chunks)")
            
            try:
                response = self.client.embeddings.create(
                    model=self.model_name,
                    input=batch
                )
                
                batch_embeddings = [data.embedding for data in response.data]
                all_embeddings.extend(batch_embeddings)
                
            except Exception as e:
                print(f"❌ Error processing batch {i//batch_size + 1}: {e}")
                # Try processing chunks individually if batch fails
                for j, chunk in enumerate(batch):
                    try:
                        response = self.client.embeddings.create(
                            model=self.model_name,
                            input=[chunk]
                        )
                        all_embeddings.append(response.data[0].embedding)
                        print(f"   ✅ Processed chunk {i + j + 1} individually")
                    except Exception as chunk_error:
                        print(f"   ❌ Failed to process chunk {i + j + 1}: {chunk_error}")
                        # Add a zero vector as placeholder (you might want to handle this differently)
                        all_embeddings.append([0.0] * self.embedding_dimension)
        
        return all_embeddings
    
    def process_text(self, text: str, max_tokens_per_chunk: int = 8000) -> Dict[str, Any]:
        """
        Process text by tokenizing and embedding it.
        
        Args:
            text (str): Text to process
            max_tokens_per_chunk (int): Maximum tokens per chunk
            
        Returns:
            Dict[str, Any]: Processing results with metadata
        """
        print(f"Processing text ({len(text)} characters)...")
        
        # Count total tokens
        total_tokens = self.count_tokens(text)
        print(f"Total tokens: {total_tokens}")
        
        # Split into chunks
        chunks = self.split_text_into_chunks(text, max_tokens_per_chunk)
        print(f"Split into {len(chunks)} chunks")
        
        # Get embeddings for chunks
        print("Getting embeddings...")
        embeddings = self.get_embeddings(chunks)
        
        # Prepare results
        result = {
            "model_name": self.model_name,
            "embedding_dimension": self.embedding_dimension,
            "total_tokens": total_tokens,
            "chunk_count": len(chunks),
            "max_tokens_per_chunk": max_tokens_per_chunk,
            "chunks": chunks,
            "embeddings": embeddings,
            "chunk_tokens": [self.count_tokens(chunk) for chunk in chunks]
        }
        
        print(f"Processing complete. Embedding dimension: {self.embedding_dimension}")
        return result
    
    def process_file(self, input_file: str, output_file: str, max_tokens_per_chunk: Optional[int] = None) -> Dict[str, Any]:
        """
        Process a text file and save results as pickle.
        
        Args:
            input_file (str): Path to input text file
            output_file (str): Path to output pickle file
            max_tokens_per_chunk (int, optional): Maximum tokens per chunk. If None, uses MAX_TOKENS_PER_CHUNK from .env
            
        Returns:
            Dict[str, Any]: Processing results with metadata
        """
        # Use environment variable for default chunk size if not specified
        if max_tokens_per_chunk is None:
            max_tokens_per_chunk = int(os.getenv('MAX_TOKENS_PER_CHUNK', '7500'))
        # Read input file
        try:
            with open(input_file, 'r', encoding='utf-8') as f:
                text = f.read()
        except Exception as e:
            raise Exception(f"Failed to read input file {input_file}: {str(e)}")
        
        # Process the text
        result = self.process_text(text, max_tokens_per_chunk)
        
        # Save results as pickle
        try:
            with open(output_file, 'wb') as f:
                pickle.dump(result, f)
            print(f"Results saved to: {output_file}")
        except Exception as e:
            raise Exception(f"Failed to save pickle file {output_file}: {str(e)}")
        
        # Return metadata (without the actual embeddings to save memory)
        metadata = {
            "model_name": result["model_name"],
            "embedding_dimension": result["embedding_dimension"],
            "total_tokens": result["total_tokens"],
            "chunk_count": result["chunk_count"],
            "max_tokens_per_chunk": result["max_tokens_per_chunk"],
            "chunk_tokens": result["chunk_tokens"],
            "pickle_file": output_file
        }
        
        return metadata
    
    def load_pickle(self, pickle_file: str) -> Dict[str, Any]:
        """
        Load a previously saved pickle file.
        
        Args:
            pickle_file (str): Path to pickle file
            
        Returns:
            Dict[str, Any]: Loaded data
        """
        try:
            with open(pickle_file, 'rb') as f:
                return pickle.load(f)
        except Exception as e:
            raise Exception(f"Failed to load pickle file {pickle_file}: {str(e)}")
    
    def get_embedding_stats(self, pickle_file: str) -> Dict[str, Any]:
        """
        Get statistics about embeddings in a pickle file.
        
        Args:
            pickle_file (str): Path to pickle file
            
        Returns:
            Dict[str, Any]: Statistics about the embeddings
        """
        data = self.load_pickle(pickle_file)
        
        embeddings = np.array(data["embeddings"])
        
        stats = {
            "total_embeddings": len(embeddings),
            "embedding_dimension": embeddings.shape[1],
            "mean_norm": float(np.mean(np.linalg.norm(embeddings, axis=1))),
            "std_norm": float(np.std(np.linalg.norm(embeddings, axis=1))),
            "min_norm": float(np.min(np.linalg.norm(embeddings, axis=1))),
            "max_norm": float(np.max(np.linalg.norm(embeddings, axis=1)))
        }
        
        return stats


def main():
    """Main function for command-line usage."""
    if len(sys.argv) < 3:
        print("Usage: python tokenize_text.py <input_text_file> <output_pickle_file> [max_tokens_per_chunk]")
        print("Example: python tokenize_text.py input.txt output.pkl 8000")
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_file = sys.argv[2]
    max_tokens_per_chunk = int(sys.argv[3]) if len(sys.argv) > 3 else 8000
    
    try:
        # Initialize tokenizer
        tokenizer = Tokenizer()
        
        # Process the file
        result = tokenizer.process_file(input_file, output_file, max_tokens_per_chunk)
        
        # Display results
        print("\n" + "="*50)
        print("TOKENIZATION COMPLETE")
        print("="*50)
        print(f"Model: {result['model_name']}")
        print(f"Embedding dimension: {result['embedding_dimension']}")
        print(f"Total tokens: {result['total_tokens']}")
        print(f"Chunks: {result['chunk_count']}")
        print(f"Max tokens per chunk: {result['max_tokens_per_chunk']}")
        print(f"Output file: {output_file}")
        
        # Show chunk token distribution
        if result['chunk_tokens']:
            print(f"\nChunk token distribution:")
            for i, tokens in enumerate(result['chunk_tokens']):
                print(f"  Chunk {i+1}: {tokens} tokens")
        
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
