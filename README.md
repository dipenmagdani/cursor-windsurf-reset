# Cursor & Windsurf Reset Tool

A Python terminal-based tool for resetting Cursor and Windsurf application data, converted from the original Go GUI version.

## ✨ Features

- **Latest Version Support**: Cursor and Windsurf applications
- **Smart Reset**: Automatically detects and resets device IDs, session data, and cache
- **Terminal Interface**: Full-featured command-line interface
- **Cross-Platform Compatibility**: Supports Windows, macOS, and Linux systems
- **Safe Backup**: Automatically creates data backups before reset, supports recovery

## 📦 Installation

### Prerequisites
- Python 3.7 or higher
- pip (Python package installer)

### Installation Steps

1. **Clone or download this repository**
   ```bash
   git clone <repository-url>
   cd cursor-windsurf-reset-tool
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the tool**
   
   **Linux/macOS:**
   ```bash
   python main.py
   ```
   
   **Windows (Command Prompt):**
   ```cmd
   run.bat
   ```
   
   **Windows (PowerShell):**
   ```powershell
   .\run.ps1
   ```

## 🚀 Usage

### Interactive Mode (Recommended)
Simply run the tool without arguments for an interactive experience:

**Linux/macOS:**
```bash
python main.py
```

**Windows:**
```cmd
run.bat
```
or
```powershell
.\run.ps1
```

### Command Line Options

#### Discover Applications
**Linux/macOS:**
```bash
python main.py discover
```
**Windows:**
```cmd
run.bat discover
```

#### Clean Specific Application
**Linux/macOS:**
```bash
python main.py clean cursor
python main.py clean windsurf
```
**Windows:**
```cmd
run.bat clean cursor
run.bat clean windsurf
```

#### Clean All Applications
**Linux/macOS:**
```bash
python main.py clean-all
```
**Windows:**
```cmd
run.bat clean-all
```

#### Additional Options
**Linux/macOS:**
```bash
python main.py --help                    # Show help
python main.py --version                 # Show version
python main.py --verbose                 # Enable verbose output
python main.py --dry-run discover        # Preview without changes
python main.py clean cursor --no-confirm # Skip confirmation
python main.py clean windsurf --no-confirm  # Skip confirmation
```

**Windows:**
```cmd
run.bat help                             # Show help
```

### Usage Steps
1. **Run the tool in interactive mode:**
   - Linux/macOS: `python main.py`
   - Windows: Double-click `run.bat` or run `run.bat` in Command Prompt
2. The tool will automatically detect installed applications
3. Select the applications to reset from the numbered list
4. Confirm the operation when prompted
5. Wait for completion and check the backup location

### Windows Users
For Windows users, the batch files provide additional convenience:
- **run.bat**: Works with Command Prompt, automatically installs dependencies
- **run.ps1**: PowerShell version with colored output and better error handling
- Both files can be double-clicked or run from their respective terminals

## 🛠️ Technical Details

### Project Structure
```
cursor-windsurf-reset-tool/
├── main.py                 # Main program entry point
├── requirements.txt        # Python dependencies
├── reset_config.json       # Configuration file
├── run.bat                 # Windows batch file
├── run.ps1                 # Windows PowerShell script
├── src/
│   ├── __init__.py        # Package initialization
│   ├── config.py          # Configuration management
│   ├── discovery.py       # Application discovery
│   ├── cleaner.py         # Core cleaning logic
│   ├── backup.py          # Backup functionality
│   └── utils.py           # Utility functions
├── .gitignore             # Git ignore file
└── README.md              # This file
```

### What Gets Reset
- **Device/Machine IDs**: Unique identifiers that track the device
- **Session Data**: Login sessions and authentication tokens
- **Cache Data**: Temporary files, workspace history, and cached content
- **User Preferences**: Account-specific settings and configurations

### Backup Location
Backups are automatically created in:
- **Windows**: `%USERPROFILE%\CursorWindsurf_Advanced_Backups`
- **macOS/Linux**: `~/CursorWindsurf_Advanced_Backups`

## 🔧 Configuration

The tool uses a default configuration that can be customized by creating a `reset_config.json` file in the same directory as `main.py`. The configuration includes:

- Application data paths for different operating systems
- Telemetry keys to reset
- Session keys to remove
- Cache directories to clean
- Backup settings

## 📋 Requirements

### Python Dependencies
- `click>=8.0.0` - Command line interface framework
- `colorama>=0.4.4` - Cross-platform colored terminal text
- `psutil>=5.8.0` - Process and system utilities (optional, for better process detection)


### System Requirements
- Python 3.7+
- Read/write access to application data directories
- Sufficient disk space for backups

## ⚠️ Important Notes

### Before Using
1. **Close Applications**: Ensure Cursor and Windsurf are completely closed
2. **Backup Important Data**: The tool creates automatic backups, but manual backups are recommended
3. **Administrator Rights**: May require elevated permissions on some systems

### Safety Features
- Automatic backup creation before any modifications
- Dry-run mode to preview changes
- Process detection to prevent cleaning running applications
- Detailed logging of all operations

## 🤝 Contributing

This is a Python conversion of the original Go version. Contributions are welcome!

### Contributing Guidelines
1. Fork this repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project maintains the same license as the original Go version.

## ⚠️ Disclaimer

This tool is for educational and research purposes only. When using this tool, please:

1. **Backup Data**: Please backup important data before use
2. **Follow Terms**: Comply with the terms of service of related applications
3. **Use at Your Own Risk**: Users assume all risks associated with using this tool
4. **Legal Use**: Ensure usage complies with local laws and regulations

## 🔗 Original Project

This is a Python terminal conversion of the original Go GUI project. The original project can be found at the repository mentioned in the Go version.

---

**Note**: This Python version focuses on terminal-based operation and core functionality. For GUI features, please refer to the original Go version.