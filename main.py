import requests
import socket
from bs4 import BeautifulSoup
import os
import time
from colorama import Fore, Back, Style
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/137.0 Safari/537.36"
}

def clear_console():
    os.system('cls' if os.name == 'nt' else 'clear')

def check_login_attempts(url):
    login_url = f"{url}/login"  # Adjust this to your actual login endpoint
    try:
        response = requests.get(login_url)
        if response.status_code == 200:
            # Look for specific text that indicates login attempts are limited
            if 'max login attempts' in response.text.lower():
                return "Vulnerable: More than 3 login attempts allowed."
            else:
                return "Not Vulnerable: Login attempts are limited."
        else:
            return f"Error: Unable to access login page (Status code: {response.status_code})."
    except Exception as e:
        return f"Error: {str(e)}"
def check_admin_panel(url):
    admin_paths = ['/admin', '/server']
    vulnerabilities = []
    
    for path in admin_paths:
        try:
            response = requests.get(url + path)
            if response.status_code == 200:
                vulnerabilities.append(f"Vulnerable: Admin panel accessible at {url + path}.")
        except Exception as e:
            return f"Error accessing {url + path}: {str(e)}"
    
    if not vulnerabilities:
        return "Not Vulnerable: Admin panel is not accessible."
    
    return "\n".join(vulnerabilities)
def check_file_upload_vulnerability(url):
    upload_url = f"{url}/upload"  # Adjust this to your actual upload endpoint
    malicious_files = ['malicious.exe', 'malicious.php', 'malicious.js']
    vulnerabilities = []

    for file in malicious_files:
        try:
            with open(file, 'wb') as f:  # Create a dummy malicious file
                f.write(b'This is a test for malicious file upload.')

            files = {'file': (file, open(file, 'rb'))}
            response = requests.post(upload_url, files=files)
            if response.status_code == 200 and 'success' in response.text.lower():
                vulnerabilities.append(f"Vulnerable: File upload accepts malicious file {file}.")
        except Exception as e:
            return f"Error during file upload test: {str(e)}"
    
    if not vulnerabilities:
        return "Not Vulnerable: File upload validation appears secure."
    
    return "\n".join(vulnerabilities)
def main():
    while True:
        clear_console()
        print(Style.BRIGHT + Fore.BLUE +"Website Vulnerability Scanner" + Style.RESET_ALL)
        
        target_url = input(Style.BRIGHT + Fore.WHITE +"\nEnter the Target Website URL to scan (e.g., http://example.com):- " + Style.RESET_ALL).strip()
        
        if not target_url.startswith("http"):
            print("Invalid URL. Please enter a valid URL starting with http or https.")
            continue
        
        print(Fore.RED + "\nScanning for vulnerabilities...\n")
        
        # Check for login attempts
        print( Fore.GREEN + "1. Check Limit Login Attempts:")
        print(Fore.WHITE + check_login_attempts(target_url))
        
        print(Fore.GREEN +"\n2. Check Admin Panel Accessibility:")
        print(Fore.WHITE + check_admin_panel(target_url))
        
        print(Fore.GREEN +"\n3. Check File Upload Vulnerabilities:")
        print(Fore.WHITE + check_file_upload_vulnerability(target_url))
        
        print(Fore.GREEN + "\n4. Open Port Scanning:")
        scan_open_ports(target_url)
        
        print(Fore.GREEN +"\nScan complete.")
        
        # Ask the user if they want to scan again or exit
        user_choice = input(Fore.LIGHTYELLOW_EX +"\nDo you want to scan another URL? (y/n): ").strip().lower()
        if user_choice != 'y':
            print(Fore.CYAN + "\nThanks for using it. Goodbye!")
            break
def scan_open_ports(target):
    print("\n4. Checking Open Ports:")

    common_ports = {
        21: "FTP",
        22: "SSH",
        23: "Telnet",
        25: "SMTP",
        53: "DNS",
        80: "HTTP",
        110: "POP3",
        135: "RPC",
        139: "NetBIOS",
        143: "IMAP",
        443: "HTTPS",
        445: "SMB",
        3306: "MySQL",
        3389: "RDP",
        8080: "HTTP-Proxy"
    }

    try:
        host = target.replace("http://", "").replace("https://", "").split("/")[0]

        for port, service in common_ports.items():
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(1)

            result = sock.connect_ex((host, port))

            if result == 0:
                print(f"[OPEN] Port {port} ({service}) is open.")
            else:
                print(f"[CLOSED] Port {port} ({service}) is closed.")

            sock.close()

    except Exception as e:
        print("Error scanning ports:", e)
        
        
def check_security_headers(url):
    print(Fore.WHITE +"\n")

    try:
        


        response = requests.get(
          url,
          headers=HEADERS,
          timeout=5
)
        headers = response.headers

        security_headers = {
            "X-Frame-Options": "Protects against Clickjacking",
            "Content-Security-Policy": "Protects against XSS attacks",
            "Strict-Transport-Security": "Forces HTTPS connection",
            "X-Content-Type-Options": "Stops MIME-type sniffing",
            "Referrer-Policy": "Controls referrer information sharing"
        }

        for header, purpose in security_headers.items():

            if header in headers:
                print(f"[FOUND] {header}")
                print(f"        Value: {headers[header]}")
                print(f"        Purpose: {purpose}\n")

            else:
                print(f"[MISSING] {header}")
                print(f"          Purpose: {purpose}\n")

    except Exception as e:
        print("Error checking headers:", e)
        




if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nThanks for using it. Goodbye!")