# PhoneTrackerX

PhoneTrackerX is an advanced Open-Source Intelligence (OSINT) tool designed for analyzing phone numbers. It utilizes offline heuristics and the NumVerify API to gather detailed information about international phone numbers.

## Features

- **Offline Number Validation**: Validates phone numbers locally using the `phonenumbers` library without making any external API calls.
- **Carrier & Region Identification**: Extracts the carrier, region/country, and timezones using offline databases.
- **NumVerify Integration**: Optionally connects to the NumVerify API for live validation and extended carrier data.
- **Tracking Link Generator**: Explains the social engineering methodologies used to capture IP addresses via tracking links.
- **Professional CLI Interface**: Utilizes `argparse` and `rich` for a clean, colorful, and user-friendly terminal experience.

## Prerequisites

- Python 3.8+
- Optional: A free API key from [NumVerify](https://numverify.com/)

## Installation

1. Clone the repository:
```bash
git clone https://github.com/yourusername/phone-tracker.git
cd phone-tracker
```

2. Install the required dependencies:
```bash
pip install -r requirements.txt
```

3. Configure your API keys (Optional but recommended for full functionality):
Create a `.env` file in the root directory and add your NumVerify API key:
```env
NUMVERIFY_API_KEY=your_api_key_here
```

## Usage

PhoneTrackerX operates entirely through the command-line interface.

Basic OSINT check:
```bash
python main.py -n +1234567890
```

Run with the IP tracking link generator enabled:
```bash
python main.py -n +1234567890 --track
```

### Command-Line Arguments

- `-n`, `--number`: The target phone number in international format (e.g., +1234567890). This argument is required.
- `-t`, `--track`: Display instructions and a payload for IP address tracking via a social engineering link.
- `-h`, `--help`: Show the help message and exit.

## Disclaimer

This tool is designed strictly for educational and defensive OSINT purposes. Do not use this tool for malicious tracking or harassment. The authors are not responsible for any misuse of this software.
