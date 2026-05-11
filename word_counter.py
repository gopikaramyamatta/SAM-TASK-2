#!/usr/bin/env python3
"""
Word Counter Program
Reads a text file and counts the number of words in it.
Features:
- Count total words, unique words, and word frequency
- Handle file not found and other exceptions
- Support multiple file formats (.txt, .md, .csv text content)
- Command-line and interactive modes
"""

import os
import sys
import re
from collections import Counter
from pathlib import Path

class WordCounter:
    """A robust word counter for text files"""
    
    def __init__(self):
        self.total_words = 0
        self.unique_words = 0
        self.word_frequency = Counter()
        self.file_content = ""
        self.file_path = ""
    
    def read_file(self, file_path):
        """
        Read the content of a file with proper encoding handling
        
        Args:
            file_path (str): Path to the text file
        
        Returns:
            bool: True if successful, False otherwise
        """
        self.file_path = file_path
        
        try:
            # Try common encodings
            encodings = ['utf-8', 'latin-1', 'cp1252', 'iso-8859-1']
            
            for encoding in encodings:
                try:
                    with open(file_path, 'r', encoding=encoding) as file:
                        self.file_content = file.read()
                    print(f"✓ Successfully read file using {encoding} encoding")
                    return True
                except UnicodeDecodeError:
                    continue
            
            # If no encoding worked
            raise UnicodeDecodeError(f"Could not decode file with any common encoding")
            
        except FileNotFoundError:
            print(f"❌ Error: File '{file_path}' not found.")
            print("Please check the file path and try again.")
            return False
        except PermissionError:
            print(f"❌ Error: Permission denied. Cannot read '{file_path}'.")
            return False
        except IsADirectoryError:
            print(f"❌ Error: '{file_path}' is a directory, not a file.")
            return False
        except Exception as e:
            print(f"❌ Unexpected error: {e}")
            return False
    
    def count_words(self, text=None):
        """
        Count words in the provided text or stored file content
        
        Args:
            text (str, optional): Text to count words in. If None, uses file_content
        
        Returns:
            int: Number of words found
        """
        if text is None:
            if not self.file_content:
                print("❌ No content to count. Please read a file first.")
                return 0
            content = self.file_content
        else:
            content = text
        
        # Split into words using regex (handles punctuation and whitespace)
        # Words are sequences of alphanumeric characters and apostrophes
        words = re.findall(r"\b[\w']+\b", content.lower())
        
        self.total_words = len(words)
        self.word_frequency = Counter(words)
        self.unique_words = len(self.word_frequency)
        
        return self.total_words
    
    def get_statistics(self):
        """
        Get detailed statistics about the text
        
        Returns:
            dict: Dictionary containing various statistics
        """
        if self.total_words == 0:
            return {"error": "No words counted yet"}
        
        # Calculate average word length
        all_words = []
        for word, count in self.word_frequency.items():
            all_words.extend([word] * count)
        
        avg_word_length = sum(len(word) for word in all_words) / self.total_words
        
        # Get most common words
        most_common = self.word_frequency.most_common(10)
        
        # Get least common words (excluding single occurrences)
        least_common = self.word_frequency.most_common()[:-11:-1] if len(self.word_frequency) > 10 else []
        
        return {
            "total_words": self.total_words,
            "unique_words": self.unique_words,
            "average_word_length": round(avg_word_length, 2),
            "most_common_words": most_common,
            "least_common_words": least_common,
            "lexical_diversity": round(self.unique_words / self.total_words, 3) if self.total_words > 0 else 0
        }
    
    def display_results(self, show_details=True):
        """
        Display word count results in a formatted way
        
        Args:
            show_details (bool): Whether to show detailed statistics
        """
        if self.total_words == 0:
            print("\n⚠️  No words to display. Please count words first.")
            return
        
        print("\n" + "="*60)
        print(f"📊 WORD COUNT RESULTS for: {os.path.basename(self.file_path)}")
        print("="*60)
        print(f"📝 Total words: {self.total_words:,}")
        print(f"🔤 Unique words: {self.unique_words:,}")
        
        if show_details:
            stats = self.get_statistics()
            print(f"📏 Average word length: {stats['average_word_length']} characters")
            print(f"🎯 Lexical diversity: {stats['lexical_diversity']}")
            
            print("\n🏆 Top 10 most common words:")
            for i, (word, count) in enumerate(stats['most_common_words'], 1):
                bar_length = min(40, int(count / stats['most_common_words'][0][1] * 40))
                bar = "█" * bar_length
                print(f"  {i:2d}. '{word}' → {count:4d} times {bar}")
            
            if stats['least_common_words']:
                print("\n📊 Least common words (appearing once):")
                single_occurrence = [word for word, count in self.word_frequency.items() if count == 1]
                for i, word in enumerate(single_occurrence[:10], 1):
                    print(f"  {i:2d}. '{word}'")
                if len(single_occurrence) > 10:
                    print(f"  ... and {len(single_occurrence) - 10} more")
        
        print("="*60)
    
    def save_results(self, output_file):
        """
        Save word count results to a file
        
        Args:
            output_file (str): Path to output file
        
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(f"Word Count Report for: {self.file_path}\n")
                f.write("="*60 + "\n")
                f.write(f"Total Words: {self.total_words}\n")
                f.write(f"Unique Words: {self.unique_words}\n\n")
                
                stats = self.get_statistics()
                if "error" not in stats:
                    f.write(f"Average Word Length: {stats['average_word_length']} characters\n")
                    f.write(f"Lexical Diversity: {stats['lexical_diversity']}\n\n")
                    
                    f.write("Top 10 Most Common Words:\n")
                    for word, count in stats['most_common_words']:
                        f.write(f"  {word}: {count}\n")
                    
                    f.write("\nWord Frequency Dictionary:\n")
                    for word, count in sorted(self.word_frequency.items(), key=lambda x: x[1], reverse=True):
                        f.write(f"  {word}: {count}\n")
            
            print(f"✓ Results saved to '{output_file}'")
            return True
        except Exception as e:
            print(f"❌ Error saving results: {e}")
            return False


def create_sample_file():
    """Create a sample text file for testing"""
    sample_content = """The quick brown fox jumps over the lazy dog.
    This is a classic pangram that contains every letter of the English alphabet.
    Python is an amazing programming language that is both powerful and easy to learn.
    Word counting is useful for analyzing text documents, essays, and articles.
    The more words you have, the more interesting statistics you can generate!
    Python makes it easy to read files, process text, and count words efficiently."""
    
    sample_file = "sample_text.txt"
    try:
        with open(sample_file, 'w', encoding='utf-8') as f:
            f.write(sample_content)
        print(f"✓ Sample file '{sample_file}' created successfully!")
        return sample_file
    except Exception as e:
        print(f"❌ Error creating sample file: {e}")
        return None


def interactive_mode():
    """Run the word counter in interactive mode"""
    print("\n" + "="*50)
    print("📖 INTERACTIVE WORD COUNTER")
    print("="*50)
    
    counter = WordCounter()
    
    while True:
        print("\nOptions:")
        print("  1. Count words in a file")
        print("  2. Count words from pasted text")
        print("  3. Create a sample file")
        print("  4. Exit")
        
        choice = input("\nEnter your choice (1-4): ").strip()
        
        if choice == '1':
            file_path = input("Enter the path to your text file: ").strip()
            if counter.read_file(file_path):
                if counter.count_words():
                    counter.display_results(show_details=True)
                    
                    # Ask if user wants to save results
                    save_choice = input("\nSave results to a file? (y/n): ").strip().lower()
                    if save_choice == 'y':
                        output_file = input("Output filename (default: word_count_report.txt): ").strip()
                        if not output_file:
                            output_file = "word_count_report.txt"
                        counter.save_results(output_file)
        
        elif choice == '2':
            print("\nPaste your text below (press Enter twice to finish):")
            lines = []
            while True:
                line = input()
                if line == "" and len(lines) > 0 and lines[-1] == "":
                    break
                lines.append(line)
            
            text = "\n".join(lines)
            if text.strip():
                counter.count_words(text)
                print(f"\n📊 Word count: {counter.total_words} words")
                print(f"🔤 Unique words: {counter.unique_words}")
                
                # Show most common words
                if counter.word_frequency:
                    print("\nTop 5 most common words:")
                    for word, count in counter.word_frequency.most_common(5):
                        print(f"  '{word}': {count} time(s)")
            else:
                print("❌ No text provided.")
        
        elif choice == '3':
            sample_file = create_sample_file()
            if sample_file:
                print(f"\nYou can now use option 1 to analyze '{sample_file}'")
        
        elif choice == '4':
            print("Goodbye!")
            break
        
        else:
            print("❌ Invalid choice. Please enter 1-4.")


def command_line_mode():
    """Run the word counter from command line arguments"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Count words in a text file",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python word_counter.py file.txt
  python word_counter.py file.txt --save results.txt
  python word_counter.py file.txt --no-details
  python word_counter.py --sample
        """
    )
    
    parser.add_argument("file", nargs="?", help="Path to the text file")
    parser.add_argument("--save", "-s", help="Save results to a file")
    parser.add_argument("--no-details", "-n", action="store_true", help="Show only basic word count")
    parser.add_argument("--sample", action="store_true", help="Create a sample text file")
    parser.add_argument("--interactive", "-i", action="store_true", help="Run in interactive mode")
    
    args = parser.parse_args()
    
    if args.sample:
        create_sample_file()
        return
    
    if args.interactive or not args.file:
        interactive_mode()
        return
    
    # Process single file
    counter = WordCounter()
    if counter.read_file(args.file):
        if counter.count_words():
            counter.display_results(show_details=not args.no_details)
            
            if args.save:
                counter.save_results(args.save)


def main():
    """Main entry point for the word counter program"""
    print("="*50)
    print("📝 WORD COUNTER")
    print("="*50)
    print("A tool to count words in text files")
    
    # Check if running with command line arguments
    if len(sys.argv) > 1:
        command_line_mode()
    else:
        # No arguments - ask user what they want to do
        print("\nHow would you like to proceed?")
        print("  1. Interactive mode (browse and analyze files)")
        print("  2. Quick file analysis (enter file path)")
        print("  3. Create a sample file to test")
        print("  4. Exit")
        
        choice = input("\nEnter your choice (1-4): ").strip()
        
        if choice == '1':
            interactive_mode()
        elif choice == '2':
            file_path = input("Enter file path: ").strip()
            counter = WordCounter()
            if counter.read_file(file_path):
                if counter.count_words():
                    counter.display_results(show_details=True)
        elif choice == '3':
            create_sample_file()
        else:
            print("Goodbye!")


if __name__ == "__main__":
    main()