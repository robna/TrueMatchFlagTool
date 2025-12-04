#!/usr/bin/env python3
"""
🌈 TrueMatch Flag Tool 🐱
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
A tool to flag low-HQI entries in TrueMatch export files.

Features:
- Process multiple files from different directories
- Set custom HQI threshold (default: 5.0)
- Flags first two IsMarked columns when HQI 1 < threshold and no entries marked
- Saves output alongside original files with '_fullyFlaggedBelow{threshold}' suffix
- Preserves original file structure, encoding, and line endings

Usage:
    python truematch_flag_tool.py [files...] [-t threshold]
    
    If no files provided, opens interactive file picker.

Requirements: Python 3.6+ (no external dependencies)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""

import os
import sys
import time
import argparse
from pathlib import Path
from datetime import datetime
from typing import List, Tuple, Optional

# ═══════════════════════════════════════════════════════════════════════════════
# ASCII Art & Colors
# ═══════════════════════════════════════════════════════════════════════════════

NYAN_CAT = r"""
    ╭━━━━━━━━━━╮
    ┃ ▀╭╮▀╭╮  ┃  ~meow~
    ┃  ╰╯ ╰╯  ┃
    ╰┳━━━━━━┳━╯
      ┗━━┛┗━━┛
"""

RAINBOW = [
    "\033[91m",  # Red
    "\033[38;5;208m",  # Orange
    "\033[93m",  # Yellow
    "\033[92m",  # Green
    "\033[96m",  # Cyan
    "\033[94m",  # Blue
    "\033[95m",  # Magenta
]

class Colors:
    RESET = "\033[0m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    
    RED = "\033[91m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    BLUE = "\033[94m"
    MAGENTA = "\033[95m"
    CYAN = "\033[96m"
    WHITE = "\033[97m"
    
    BG_BLACK = "\033[40m"
    BG_BLUE = "\033[44m"
    BG_MAGENTA = "\033[45m"

# Check if colors are supported
def supports_color() -> bool:
    if os.environ.get('NO_COLOR'):
        return False
    if sys.platform == 'win32':
        return os.environ.get('TERM') == 'xterm' or 'ANSICON' in os.environ
    return hasattr(sys.stdout, 'isatty') and sys.stdout.isatty()

USE_COLORS = supports_color()

def c(text: str, color: str) -> str:
    """Apply color to text if colors are supported."""
    if USE_COLORS:
        return f"{color}{text}{Colors.RESET}"
    return text

def rainbow_text(text: str) -> str:
    """Apply rainbow colors to text."""
    if not USE_COLORS:
        return text
    result = []
    for i, char in enumerate(text):
        if char != ' ':
            result.append(f"{RAINBOW[i % len(RAINBOW)]}{char}")
        else:
            result.append(char)
    return ''.join(result) + Colors.RESET

# ═══════════════════════════════════════════════════════════════════════════════
# UI Components
# ═══════════════════════════════════════════════════════════════════════════════

def clear_screen():
    """Clear the terminal screen."""
    os.system('cls' if os.name == 'nt' else 'clear')

def print_header():
    """Print the application header."""
    print()
    print(rainbow_text("═" * 70))
    print(c(NYAN_CAT, Colors.MAGENTA))
    print(c("         🌈 TrueMatch Flag Tool 🐱", Colors.BOLD + Colors.MAGENTA))
    print(rainbow_text("═" * 70))
    print()

def print_separator(char: str = "─"):
    """Print a separator line."""
    print(c(char * 70, Colors.DIM))

def log(message: str, level: str = "info", end: str = "\n"):
    """Print a log message with timestamp and color."""
    timestamp = datetime.now().strftime("%H:%M:%S")
    
    symbols = {
        "info": ("▸", Colors.CYAN),
        "success": ("✓", Colors.GREEN),
        "warning": ("⚠", Colors.YELLOW),
        "error": ("✗", Colors.RED),
        "modified": ("★", Colors.MAGENTA),
        "progress": ("◈", Colors.BLUE),
    }
    
    symbol, color = symbols.get(level, ("▸", Colors.WHITE))
    print(f"{c(f'[{timestamp}]', Colors.DIM)} {c(symbol, color)} {message}", end=end, flush=True)

def print_progress_bar(current: int, total: int, width: int = 50, prefix: str = ""):
    """Print a progress bar."""
    if total == 0:
        return
    
    percent = current / total
    filled = int(width * percent)
    
    # Rainbow progress bar
    bar_chars = []
    for i in range(filled):
        if USE_COLORS:
            bar_chars.append(f"{RAINBOW[i % len(RAINBOW)]}█")
        else:
            bar_chars.append("█")
    bar = ''.join(bar_chars) + Colors.RESET if USE_COLORS else ''.join(bar_chars)
    
    empty = c("░" * (width - filled), Colors.DIM)
    percent_text = f"{percent * 100:5.1f}%"
    
    # Use carriage return to update in place
    print(f"\r{prefix}[{bar}{empty}] {c(percent_text, Colors.YELLOW)} ({current}/{total})", end="", flush=True)

# ═══════════════════════════════════════════════════════════════════════════════
# File Selection (cross-platform)
# ═══════════════════════════════════════════════════════════════════════════════

def select_files_tk() -> List[str]:
    """Use tkinter file dialog to select files."""
    try:
        import tkinter as tk
        from tkinter import filedialog
        
        root = tk.Tk()
        root.withdraw()  # Hide the main window
        root.attributes('-topmost', True)  # Bring dialog to front
        
        files = filedialog.askopenfilenames(
            title="Select TrueMatch files",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        
        root.destroy()
        return list(files)
    except ImportError:
        return []

def select_files_manual() -> List[str]:
    """Manual file entry when no GUI is available."""
    print(c("\n📁 Enter file paths (one per line, empty line to finish):", Colors.CYAN))
    print(c("   Tip: You can drag & drop files into the terminal", Colors.DIM))
    
    files = []
    while True:
        try:
            path = input(c("   > ", Colors.MAGENTA)).strip().strip("'\"")
            if not path:
                break
            
            # Expand user home directory
            path = os.path.expanduser(path)
            
            if os.path.isfile(path):
                files.append(os.path.abspath(path))
                log(f"Added: {path}", "success")
            else:
                log(f"File not found: {path}", "error")
        except EOFError:
            break
    
    return files

def select_files() -> List[str]:
    """Select files using available method."""
    # Try tkinter first
    files = select_files_tk()
    if files:
        return files
    
    # Fall back to manual entry
    return select_files_manual()

# ═══════════════════════════════════════════════════════════════════════════════
# Processing Logic
# ═══════════════════════════════════════════════════════════════════════════════

def detect_line_ending(content: bytes) -> bytes:
    """Detect the line ending used in the file."""
    if b'\r\n' in content:
        return b'\r\n'
    elif b'\r' in content:
        return b'\r'
    return b'\n'

def process_file(filepath: str, threshold: float, log_each_line: bool = True) -> Tuple[int, int, str]:
    """
    Process a single TrueMatch file.
    
    Returns: (lines_scanned, lines_modified, output_path)
    """
    # Read file as bytes to preserve encoding and line endings
    with open(filepath, 'rb') as f:
        content = f.read()
    
    line_ending = detect_line_ending(content)
    
    # Decode content (try UTF-8 first, fall back to latin-1)
    try:
        text = content.decode('utf-8')
    except UnicodeDecodeError:
        text = content.decode('latin-1')
    
    lines = text.split(line_ending.decode('utf-8') if line_ending != b'\n' else '\n')
    
    # Handle mixed line endings
    if line_ending == b'\r\n':
        lines = text.split('\r\n')
    elif line_ending == b'\r':
        lines = text.split('\r')
    else:
        lines = text.split('\n')
    
    total_lines = len(lines)
    lines_scanned = 0
    lines_modified = 0
    processed_lines = []
    
    log_batch_size = 100  # Update progress every N lines
    
    for i, line in enumerate(lines):
        # Skip header (line 0) and empty lines
        if i == 0 or line.strip() == '':
            processed_lines.append(line)
            continue
        
        lines_scanned += 1
        fields = line.split(';')
        
        # Need at least 7 fields (name + 2 complete result sets)
        if len(fields) < 7:
            processed_lines.append(line)
            continue
        
        # Get HQI 1 value (index 1)
        try:
            hqi1 = float(fields[1])
        except (ValueError, IndexError):
            processed_lines.append(line)
            continue
        
        # Find all IsMarked column indices (3, 6, 9, 12, ...)
        is_marked_indices = list(range(3, len(fields), 3))
        
        # Check if any IsMarked column has 'yes'
        has_yes = any(
            fields[idx].strip().lower() == 'yes'
            for idx in is_marked_indices
            if idx < len(fields)
        )
        
        # Apply rule: if no 'yes' entries AND HQI 1 < threshold
        if not has_yes and hqi1 < threshold:
            # Set first two IsMarked columns to 'yes'
            if len(fields) > 3:
                fields[3] = 'yes'
            if len(fields) > 6:
                fields[6] = 'yes'
            
            lines_modified += 1
            
            if log_each_line:
                log(f"Line {i+1}: HQI={hqi1:.2f} → Flagged", "modified")
            
            processed_lines.append(';'.join(fields))
        else:
            processed_lines.append(line)
        
        # Update progress periodically
        if lines_scanned % log_batch_size == 0:
            print_progress_bar(i + 1, total_lines, prefix="   ")
    
    # Final progress update
    print_progress_bar(total_lines, total_lines, prefix="   ")
    print()  # New line after progress bar
    
    # Generate output filename
    base_dir = os.path.dirname(filepath)
    base_name = os.path.basename(filepath)
    name_without_ext = os.path.splitext(base_name)[0]
    ext = os.path.splitext(base_name)[1]
    output_name = f"{name_without_ext}_fullyFlaggedBelow{threshold}{ext}"
    output_path = os.path.join(base_dir, output_name)
    
    # Reconstruct content with original line endings
    line_end_str = line_ending.decode('utf-8') if line_ending != b'\n' else '\n'
    output_text = line_end_str.join(processed_lines)
    
    # Write output file
    with open(output_path, 'w', encoding='utf-8', newline='') as f:
        f.write(output_text)
    
    return lines_scanned, lines_modified, output_path

# ═══════════════════════════════════════════════════════════════════════════════
# Main Application
# ═══════════════════════════════════════════════════════════════════════════════

def main():
    parser = argparse.ArgumentParser(
        description="🌈 TrueMatch Flag Tool - Flag low-HQI entries in TrueMatch export files"
    )
    parser.add_argument(
        'files',
        nargs='*',
        help='TrueMatch .txt files to process'
    )
    parser.add_argument(
        '-t', '--threshold',
        type=float,
        default=5.0,
        help='HQI threshold (default: 5.0)'
    )
    parser.add_argument(
        '-q', '--quiet',
        action='store_true',
        help='Suppress per-line logging (faster for large files)'
    )
    parser.add_argument(
        '--no-color',
        action='store_true',
        help='Disable colored output'
    )
    
    args = parser.parse_args()
    
    # Handle color preference
    global USE_COLORS
    if args.no_color:
        USE_COLORS = False
    
    # Print header
    print_header()
    
    # Get files
    files = args.files if args.files else []
    
    if not files:
        print(c("No files specified. Opening file picker...", Colors.YELLOW))
        files = select_files()
    
    if not files:
        log("No files selected. Exiting.", "warning")
        return
    
    # Validate files
    valid_files = []
    for f in files:
        f = os.path.abspath(os.path.expanduser(f))
        if os.path.isfile(f):
            valid_files.append(f)
            log(f"File: {c(f, Colors.CYAN)}", "info")
        else:
            log(f"File not found: {f}", "error")
    
    if not valid_files:
        log("No valid files to process. Exiting.", "error")
        return
    
    print()
    print_separator()
    print(c(f"⚙️  Settings:", Colors.BOLD))
    print(f"   Threshold: {c(str(args.threshold), Colors.YELLOW)}")
    print(f"   Files: {c(str(len(valid_files)), Colors.YELLOW)}")
    print(f"   Verbose: {c('no' if args.quiet else 'yes', Colors.YELLOW)}")
    print_separator()
    print()
    
    # Confirm
    try:
        response = input(c("Press Enter to start processing (or Ctrl+C to cancel)... ", Colors.GREEN))
    except KeyboardInterrupt:
        print()
        log("Cancelled by user.", "warning")
        return
    
    print()
    
    # Process files
    total_files = 0
    total_scanned = 0
    total_modified = 0
    start_time = time.time()
    
    for idx, filepath in enumerate(valid_files):
        print_separator("═")
        log(f"Processing file {idx + 1}/{len(valid_files)}:", "progress")
        print(f"   {c(filepath, Colors.CYAN)}")
        print()
        
        try:
            scanned, modified, output_path = process_file(
                filepath, 
                args.threshold, 
                log_each_line=not args.quiet
            )
            
            total_files += 1
            total_scanned += scanned
            total_modified += modified
            
            log(f"Scanned: {scanned} lines, Modified: {c(str(modified), Colors.MAGENTA)} lines", "info")
            log(f"Saved to: {c(output_path, Colors.GREEN)}", "success")
            
        except Exception as e:
            log(f"Error: {str(e)}", "error")
        
        print()
    
    # Summary
    elapsed = time.time() - start_time
    print_separator("═")
    print()
    print(c("📊 Summary", Colors.BOLD))
    print_separator()
    print(f"   Files processed:  {c(str(total_files), Colors.CYAN)}")
    print(f"   Lines scanned:    {c(str(total_scanned), Colors.CYAN)}")
    print(f"   Lines flagged:    {c(str(total_modified), Colors.MAGENTA)}")
    print(f"   Time elapsed:     {c(f'{elapsed:.2f}s', Colors.YELLOW)}")
    print_separator()
    print()
    print(rainbow_text("✨ Processing complete! ✨"))
    print()

if __name__ == "__main__":
    main()
