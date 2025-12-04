# 🌈 TrueMatch Flag Tool 🐱

A standalone utility for batch-flagging low-confidence spectral matches in WITec TrueMatch export files, designed for seamless integration with the [Gepard](https://gitlab.ipfdd.de/gepard/gepard) microplastics analysis workflow.

## Overview

When analyzing particle spectra with WITec's TrueMatch spectral identification software (part of Oxford Instruments), results are exported as semicolon-separated text files containing Hit Quality Index (HQI) scores and match information. These files are then imported into Gepard for further analysis and visualization.

This tool automates the process of flagging low-confidence matches by:
1. Scanning each spectrum entry in the export file
2. Checking if the HQI score is below a user-defined threshold
3. Automatically marking the first two match candidates as "flagged" for entries that have no manual markings and low HQI values

This helps researchers quickly identify and review uncertain identifications without manually inspecting thousands of spectra.

## Features

- ✅ **Standalone operation** – No installation or external dependencies required
- ✅ **Cross-platform** – Works on Windows, macOS, and Linux
- ✅ **Two versions available**:
  - **Python CLI** – Fast, feature-rich, saves files alongside originals
  - **HTML Browser** – Zero installation, works offline in any modern browser
- ✅ **Batch processing** – Process multiple files from different directories
- ✅ **Configurable threshold** – Set custom HQI threshold (default: 5.0)
- ✅ **Non-destructive** – Creates new output files, preserves originals
- ✅ **Format preservation** – Maintains original encoding, line endings, and structure for Gepard compatibility
- ✅ **Real-time progress** – Visual feedback during processing

## File Format

The tool processes TrueMatch export files with the following structure:

```
Search Spectrum Name;HQI 1;Found Spectrum Name 1;IsMarked;HQI 2;Found Spectrum Name 2;IsMarked;...
```

Each data row contains:
- Spectrum identifier
- Up to 15 match candidates, each with:
  - HQI score (Hit Quality Index)
  - Matched spectrum name
  - IsMarked flag (`yes`/`no`)

### Processing Logic

For each spectrum entry, the tool checks:
1. **Are ALL `IsMarked` columns set to `no`?** (no manual markings)
2. **Is the `HQI 1` value below the threshold?**

If both conditions are true, the tool sets the first two `IsMarked` columns to `yes`.

---

## Usage

### Option 1: Python Version (Recommended)

The Python version offers the best performance and saves output files alongside the originals.

#### Requirements

- Python 3.6 or higher (no external packages needed)
- Optional: Tkinter for graphical file picker (usually included with Python)

#### Running the Tool

**Interactive mode (with file picker):**
```bash
python3 truematch_flag_tool.py
```

**Command-line mode:**
```bash
python3 truematch_flag_tool.py file1.txt file2.txt -t 5.0
```

**Process files with custom threshold:**
```bash
python3 truematch_flag_tool.py "TrueMatch Export.txt" --threshold 3.5
```

**Quiet mode (faster, less output):**
```bash
python3 truematch_flag_tool.py -q *.txt
```

#### Command-Line Options

| Option | Description |
|--------|-------------|
| `files` | One or more TrueMatch .txt files to process |
| `-t`, `--threshold` | HQI threshold value (default: 5.0) |
| `-q`, `--quiet` | Suppress per-line logging for faster processing |
| `--no-color` | Disable colored terminal output |

#### Output

Output files are saved in the same directory as the input files with the naming pattern:
```
{original_name}_fullyFlaggedBelow{threshold}.txt
```

Example:
- Input: `TrueMatch Export.txt`
- Output: `TrueMatch Export_fullyFlaggedBelow5.0.txt`

---

### Option 2: HTML Version (Browser-Based)

The HTML version requires no installation and works entirely in your web browser.

#### Requirements

- Any modern web browser (Chrome, Firefox, Edge, Safari)
- JavaScript enabled

#### Running the Tool

1. **Open the file** `TrueMatchFlagTool.html` in your web browser
   - Double-click the file, or
   - Drag and drop it into a browser window, or
   - Right-click → "Open with" → Select your browser

2. **Add files** by clicking the "➕ Add Files" button
   - You can add multiple files from different folders
   - Files are listed with unique IDs to distinguish duplicates

3. **Set the HQI threshold** (default: 5.0)

4. **Click "🚀 RUN PROCESSING"** to start

5. **Download the results**
   - Modified files are automatically downloaded to your Downloads folder
   - ⚠️ Browser security prevents saving to original locations

#### Limitations of HTML Version

- Output files go to your Downloads folder (browser security restriction)
- Processing very large files (>10MB) may be slower than the Python version
- Full file paths are hidden by browsers for security

---

## Integration with Gepard

After processing your TrueMatch export files:

1. Use the flagged output files (`*_fullyFlaggedBelow<ThresholdHQI>*.txt`) for import into Gepard
2. The flagged entries will be marked for review in Gepard's particle analysis workflow
3. Original unflagged files are preserved for reference

For more information about Gepard, visit: https://gitlab.ipfdd.de/gepard/gepard

---

## Examples

### Example 1: Process a single file with default threshold

```bash
python truematch_flag_tool.py "250128_Sample_TrueMatch.txt"
```

Output:
```
🌈 TrueMatch Flag Tool 🐱
═══════════════════════════════════════════════════════════

[14:32:15] ▸ File: /data/exports/250128_Sample_TrueMatch.txt

⚙️  Settings:
   Threshold: 5.0
   Files: 1
   Verbose: yes

Processing file 1/1:
   /data/exports/250128_Sample_TrueMatch.txt

[14:32:15] ★ Line 2: HQI=0.48 → Flagged
[14:32:15] ★ Line 3: HQI=0.40 → Flagged
...
[14:32:15] ▸ Scanned: 4337 lines, Modified: 4078 lines
[14:32:15] ✓ Saved to: /data/exports/250128_Sample_TrueMatch_fullyFlaggedBelow5.0.txt

📊 Summary
   Files processed:  1
   Lines scanned:    4337
   Lines flagged:    4078
   Time elapsed:     0.33s

✨ Processing complete! ✨
```

### Example 2: Batch process multiple files with custom threshold

```bash
python3 truematch_flag_tool.py -t 3.0 -q Sample1.txt Sample2.txt Sample3.txt
```

### Example 3: Process all .txt files in a directory

```bash
python3 truematch_flag_tool.py -q /path/to/exports/*.txt
```

---

## Troubleshooting

### "File not found" error
- Ensure the file path is correct
- Use quotes around paths with spaces: `"My File.txt"`

### Tkinter file picker doesn't open
- Tkinter may not be installed; use command-line mode instead
- On Ubuntu/Debian: `sudo apt install python3-tk`

### Output file not created
- Check write permissions in the output directory
- Ensure sufficient disk space

### Browser version is slow
- Use the Python version for files larger than 10MB
- Enable quiet mode (`-q`) in Python version for faster processing

---

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## Disclaimer

This tool is an independent project and is **not affiliated with, endorsed by, or associated with** TrueMatch software, WITec GmbH, or Oxford Instruments in any way. All product names, trademarks, and registered trademarks are the property of their respective owners.

---

## Author

**Robin Lenz**  
Leibniz-Institut für Polymerforschung Dresden e.V. (IPF Dresden)

---

## Acknowledgments

This tool was created with the assistance of **Claude Opus 4.5** (Anthropic).

---

## Contributing

Contributions are welcome! Please feel free to submit issues or pull requests to improve this tool.

For questions or feedback, please open an issue in the repository.
