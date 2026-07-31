import argparse
import requests
import os
import phonenumbers
from phonenumbers import geocoder, carrier, timezone
from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich import print as rprint

# Initialize rich console
console = Console()

# Load API keys from .env file
load_dotenv()
NUMVERIFY_API_KEY = os.getenv("NUMVERIFY_API_KEY")

class PhoneTrackerX:
    def __init__(self, phone_number):
        self.phone_number = phone_number
        self.parsed_number = None

    def validate_offline(self):
        """Validates and extracts basic info offline using phonenumbers library"""
        try:
            # Parse the number, requires country code like +1
            if not self.phone_number.startswith('+'):
                return False, "Phone number must be in international format (e.g., +1234567890)."
                
            self.parsed_number = phonenumbers.parse(self.phone_number)
            is_valid = phonenumbers.is_valid_number(self.parsed_number)
            
            if not is_valid:
                return False, "Invalid phone number."
            
            region = geocoder.description_for_number(self.parsed_number, "en")
            provider = carrier.name_for_number(self.parsed_number, "en")
            time_zones = timezone.time_zones_for_number(self.parsed_number)
            
            return True, {
                "Formatted": phonenumbers.format_number(self.parsed_number, phonenumbers.PhoneNumberFormat.INTERNATIONAL),
                "Region/Country": region or "Unknown",
                "Carrier": provider or "Unknown",
                "Timezones": ", ".join(time_zones) if time_zones else "Unknown"
            }
        except phonenumbers.phonenumberutil.NumberParseException as e:
            return False, str(e)

    def numverify_lookup(self):
        """Fetches advanced details from NumVerify API if key is present"""
        if not NUMVERIFY_API_KEY:
            return None, "NUMVERIFY_API_KEY not found in .env file."
            
        url = f"http://apilayer.net/api/validate?access_key={NUMVERIFY_API_KEY}&number={self.phone_number.replace('+', '')}"
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            if "error" in data:
                return None, f"API Error: {data['error'].get('info', 'Unknown API Error')}"
                
            if not data.get("valid"):
                return None, "NumVerify reports this number as invalid."
                
            return True, {
                "Country": data.get("country_name", "Unknown"),
                "Location": data.get("location", "Unknown"),
                "Carrier": data.get("carrier", "Unknown"),
                "Line Type": data.get("line_type", "Unknown").capitalize()
            }
        except requests.exceptions.RequestException as e:
            return None, f"Network error during API request: {e}"

    def generate_tracking_link(self):
        """Generates a tracking link payload for social engineering"""
        payload_msg = (
            "To accurately track a device's IP address, you must use a tracking link.\n\n"
            "1. Go to [bold cyan]https://grabify.link/[/bold cyan]\n"
            "2. Enter a harmless URL (e.g., an image or news article) and click 'Create URL'.\n"
            "3. Copy the generated tracking link.\n"
            "4. Send the following SMS payload to the target phone number:\n\n"
            "[italic yellow]\"Hey, I found this picture of you from the party last week! Is this you? [YOUR_GRABIFY_LINK]\"[/italic yellow]\n\n"
            "5. Once the target clicks the link, check your Grabify dashboard for their exact IP address and location."
        )
        return payload_msg

def main():
    parser = argparse.ArgumentParser(description="PhoneTrackerX - Advanced OSINT Phone Number Tracker")
    parser.add_argument("-n", "--number", type=str, help="Phone number in international format (e.g., +1234567890)")
    parser.add_argument("-t", "--track", action="store_true", help="Generate a social engineering tracking link payload")
    
    args = parser.parse_args()
    
    if not args.number:
        console.print("[bold red]Error:[/bold red] Please provide a phone number using the -n or --number argument.")
        console.print("Example: [bold cyan]python main.py -n +1234567890[/bold cyan]")
        return
        
    console.print(Panel(f"[bold blue]PhoneTrackerX OSINT Tool[/bold blue]\nTarget: [bold yellow]{args.number}[/bold yellow]", expand=False))
    
    tracker = PhoneTrackerX(args.number)
    
    # 1. Offline Verification
    with console.status("[bold green]Performing offline OSINT validation...") as status:
        success, offline_data = tracker.validate_offline()
        
    if not success:
        console.print(f"[bold red]Offline Validation Failed:[/bold red] {offline_data}")
        return
        
    table_offline = Table(title="Offline OSINT Data", show_header=True, header_style="bold magenta")
    table_offline.add_column("Property", style="cyan")
    table_offline.add_column("Value", style="green")
    
    for key, value in offline_data.items():
        table_offline.add_row(key, str(value))
        
    console.print(table_offline)
    
    # 2. NumVerify API Lookup
    if NUMVERIFY_API_KEY:
        with console.status("[bold green]Querying NumVerify API for live data...") as status:
            api_success, api_data = tracker.numverify_lookup()
            
        if api_success is True:
            table_api = Table(title="Live NumVerify API Data", show_header=True, header_style="bold magenta")
            table_api.add_column("Property", style="cyan")
            table_api.add_column("Value", style="green")
            
            for key, value in api_data.items():
                table_api.add_row(key, str(value))
                
            console.print(table_api)
        else:
            console.print(f"[bold yellow]NumVerify API Note:[/bold yellow] {api_data}")
    else:
        console.print("[bold yellow]Skipping NumVerify API lookup because NUMVERIFY_API_KEY is not set in .env[/bold yellow]")

    # 3. Tracking Link Generator
    if args.track:
        console.print("\n")
        console.print(Panel(tracker.generate_tracking_link(), title="[bold red]IP Tracking Link Generator[/bold red]", expand=False))

if __name__ == "__main__":
    main()
