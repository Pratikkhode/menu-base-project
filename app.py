import os
import shutil
import pandas as pd
import streamlit as st
import pywhatkit as kit
import smtplib
from email.message import EmailMessage
from twilio.rest import Client
import requests
from bs4 import BeautifulSoup
import tweepy
from instagrapi import Client as InstaClient
import paramiko
import google.generativeai as genai
import speech_recognition as sr
import datetime

# --- IMPORTANT: Replace with your actual secrets or use environment variables ---
# You would typically load these from a separate file (e.g., my_secrets.py)
# For demonstration, I'm including placeholders.
# Make sure 'my_secrets.py' exists in the same directory with these variables defined:
# EMAIL = "your_email@gmail.com"
# EMAIL_PASSWORD = "your_email_app_password" # Use app password for Gmail
# WHATSAPP_NUMBER = "+91XXXXXXXXXX" # Your WhatsApp number
# WHATSAPP_TEST_NUMBER = "+91XXXXXXXXXX" # A number for testing WhatsApp messages
# TWILIO_ACCOUNT_SID = "ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
# TWILIO_AUTH_TOKEN = "your_auth_token"
# TWILIO_PHONE = "+1XXXXXXXXXX" # Your Twilio phone number
# TWILIO_WHATSAPP = "+1XXXXXXXXXX" # Your Twilio WhatsApp number
# INSTAGRAM_USERNAME = "your_instagram_username"
# INSTAGRAM_PASSWORD = "your_instagram_password"
# TWITTER_API_KEY = "your_twitter_api_key"
# TWITTER_API_SECRET = "your_twitter_api_secret"
# TWITTER_ACCESS_TOKEN = "your_twitter_access_token"
# TWITTER_ACCESS_TOKEN_SECRET = "your_twitter_access_token_secret"
# GEMINI_API_KEY = "your_gemini_api_key"
# SSH_IP = "your_ssh_ip"
# SSH_USER = "your_ssh_user"
# SSH_PASS = "your_ssh_password"

try:
    from my_secrets import (
        EMAIL, EMAIL_PASSWORD, WHATSAPP_NUMBER, WHATSAPP_TEST_NUMBER,
        TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, TWILIO_PHONE, TWILIO_WHATSAPP,
        INSTAGRAM_USERNAME, INSTAGRAM_PASSWORD,
        TWITTER_API_KEY, TWITTER_API_SECRET, TWITTER_ACCESS_TOKEN, TWITTER_ACCESS_TOKEN_SECRET,
        GEMINI_API_KEY, SSH_IP, SSH_USER, SSH_PASS
    )
except ImportError:
    st.error("`my_secrets.py` not found or incomplete. Please create it with your API keys and credentials.")
    st.stop() # Stop the app if secrets are missing

# --- File System Helpers ---
def get_human_readable_size(size):
    for unit in ['bytes', 'KB', 'MB', 'GB']:
        if size < 1024.0 or unit == 'GB':
            break
        size /= 1024.0
    return f"{size:.2f} {unit}"

def list_files_df(directory):
    files = os.listdir(directory)
    data = []
    for name in files:
        path = os.path.join(directory, name)
        if os.path.isfile(path):
            size = os.path.getsize(path)
            size_str = get_human_readable_size(size)
            data.append([name, "📄 File", size_str])
        else:
            data.append([name, "📁 Folder", "-"])
    df = pd.DataFrame(data, columns=["Name", "Type", "Size"])
    return df

def rename_file(directory, old_name, new_name):
    old_path = os.path.join(directory, old_name)
    new_path = os.path.join(directory, new_name)
    os.rename(old_path, new_path)
    return "Renamed Successfully"

def delete_path(directory, name):
    path = os.path.join(directory, name)
    if os.path.isfile(path):
        os.remove(path)
        return "File deleted successfully"
    elif os.path.isdir(path):
        shutil.rmtree(path)
        return "Directory deleted successfully"
    else:
        return "Enter correct path"

def create_dir(directory, folder_name):
    path = os.path.join(directory, folder_name)
    os.makedirs(path, exist_ok=True)
    return "Directory Created successfully"

def preview_file(file_path):
    try:
        if file_path.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.bmp')):
            st.image(file_path)
        elif file_path.lower().endswith(('.txt', '.csv', '.md', '.py', '.json', '.xml')):
            with open(file_path, 'r') as f:
                content = f.read()
            st.code(content, language="text")
        else:
            st.warning("Preview not available for this file type.")
    except Exception as e:
        st.error(f"Cannot preview file: {e}")

# --- Utility Functions ---
def send_whatsapp_msg(number, message, hour, minute):
    kit.sendwhatmsg(number, message, hour, minute, wait_time=10)

def send_email(subject, body, to_email, from_email, password):
    msg = EmailMessage()
    msg.set_content(body)
    msg['Subject'] = subject
    msg['From'] = from_email
    msg['To'] = to_email
    with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
        server.login(from_email, password)
        server.send_message(msg)

def send_whatsapp_twilio(account_sid, auth_token, from_whatsapp, to_whatsapp, message):
    client = Client(account_sid, auth_token)
    client.messages.create(
        body=message,
        from_='whatsapp:' + from_whatsapp,
        to='whatsapp:' + to_whatsapp
    )

def send_sms_twilio(account_sid, auth_token, from_number, to_number, message):
    client = Client(account_sid, auth_token)
    client.messages.create(
        body=message,
        from_=from_number,
        to=to_number
    )

def make_call(account_sid, auth_token, from_number, to_number, twiml_url):
    client = Client(account_sid, auth_token)
    call = client.calls.create(
        to=to_number,
        from_=from_number,
        url=twiml_url
    )

def search_google(query):
    url = f"https://www.google.com/search?q={query}"
    headers = {'User-Agent': 'Mozilla/5.0'}
    response = requests.get(url, headers=headers)
    soup = BeautifulSoup(response.text, 'html.parser')
    # This extracts the title; for more comprehensive search results,
    # you'd need to parse the soup object more deeply.
    return soup.title.text

def post_instagram(username, password, image_path, caption):
    cl = InstaClient()
    cl.login(username, password)
    cl.photo_upload(image_path, caption)

def post_tweet(api_key, api_secret, access_token, access_secret, text):
    auth = tweepy.OAuth1UserHandler(api_key, api_secret, access_token, access_secret)
    api = tweepy.API(auth)
    api.update_status(status=text)

def download_data(url):
    response = requests.get(url)
    soup = BeautifulSoup(response.text, 'html.parser')
    return soup.prettify()

def spoofed_email(subject, body, from_email, to_email, smtp_server, smtp_port, password):
    msg = EmailMessage()
    msg.set_content(body)
    msg['Subject'] = subject
    msg['From'] = from_email
    msg['To'] = to_email
    with smtplib.SMTP(smtp_server, smtp_port) as server:
        server.starttls()
        server.login(password) # Password might not be needed if not authenticated against the SMTP server directly
        server.send_message(msg)

# --- Gemini Integration ---
genai.configure(api_key=GEMINI_API_KEY)
gemini_model = genai.GenerativeModel("gemini-1.5-flash")

def gemini_linux_command(prompt):
    response = gemini_model.generate_content(
        f"You are a Linux engineer. Convert the user prompt into a single Linux command. "
        f"Do not use quotes or bash script, only single command like: date, ls, etc.\n"
        f"Prompt: {prompt}"
    )
    return response.text.strip()

def gemini_general_chat(prompt):
    response = gemini_model.generate_content(prompt)
    return response.text.strip()

def run_ssh_command(command):
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    try:
        ssh.connect(SSH_IP, 22, SSH_USER, SSH_PASS)
        stdin, stdout, stderr = ssh.exec_command(command)
        output = stdout.read().decode()
        error = stderr.read().decode()
        ssh.close()
        return output if output else error
    except Exception as e:
        return f"SSH Error: {e}"

# --- Linux Menu SSH (50 Commands) ---
LINUX_MENU_50 = {
    "Show date": "date",
    "Show time": "date +%T",
    "List directory": "ls -l",
    "Current user": "whoami",
    "System info": "uname -a",
    "Running tasks": "top -b -n 1 | head -15",
    "IP config": "ip a",
    "Active connections": "ss -tuln",
    "ARP table": "ip neigh",
    "All users": "cut -d: -f1 /etc/passwd",
    "Logged in users": "who",
    "Environment variables": "printenv",
    "List services": "systemctl list-units --type=service --state=running",
    "Running processes": "ps aux --sort=-%mem | head -10",
    "Installed packages (dpkg)": "dpkg -l | head -20",
    "Installed packages (rpm)": "rpm -qa | head -20",
    "Battery status": "acpi -b || echo 'No battery info'",
    "Disk usage": "df -h",
    "Startup programs": "ls /etc/init.d/",
    "BIOS info": "dmidecode -t bios",
    "CPU info": "lscpu",
    "Memory info": "free -h",
    "Motherboard info": "dmidecode -t baseboard",
    "Network adapters": "lshw -class network",
    "Uptime": "uptime",
    "Routing table": "ip route",
    "Kernel version": "uname -r",
    "Hostname": "hostname",
    "Check internet": "ping -c 4 8.8.8.8",
    "Show open ports": "netstat -tulpn",
    "Show firewall rules": "iptables -L",
    "Show SSH config": "cat /etc/ssh/sshd_config",
    "Show crontab": "crontab -l",
    "List users with UID 0": "awk -F: '$3 == 0 {print $1}' /etc/passwd",
    "Show last logins": "last -a | head -10",
    "Show failed logins": "lastb -a | head -10",
    "Show system reboot history": "last reboot | head -10",
    "Show dmesg errors": "dmesg | grep -i error | tail -20",
    "List open files": "lsof | head -20",
    "Show processes by user": "ps -u $USER",
    "Show disk partitions": "lsblk",
    "Show PCI devices": "lspci",
    "Show USB devices": "lsusb",
    "Show hardware info": "lshw | head -20",
    "Show systemd failed units": "systemctl --failed",
    "Show SELinux status": "sestatus",
    "Show journal logs": "journalctl -n 20",
    "Show top memory processes": "ps aux --sort=-%mem | head -10",
    "Show top CPU processes": "ps aux --sort=-%cpu | head -10",
    "Show swap usage": "swapon --show",
    "Show temp files": "ls /tmp",
}

# --- Voice Task Menu ---
def voice_task(command):
    command = command.lower()
    if "open notepad" in command:
        os.system("notepad" if os.name == "nt" else "gedit")
        return "Opening Notepad."
    elif "open vs code" in command or "open vscode" in command:
        os.system("code")
        return "Opening VS Code."
    elif "shutdown" in command:
        # Warning: This will shut down the machine running Streamlit.
        # Use with caution, especially if running on a shared server.
        os.system("shutdown now" if os.name != "nt" else "shutdown /s /t 1")
        return "System shutting down."
    else:
        return "Sorry, this basic voice task is not recognized."

def recognize_speech():
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        st.info("🎙 Listening... (Check terminal for output)")
        recognizer.adjust_for_ambient_noise(source) # Adjust for ambient noise
        try:
            audio = recognizer.listen(source, timeout=5)
            command = recognizer.recognize_google(audio)
            return command
        except sr.UnknownValueError:
            return "Could not understand audio"
        except sr.RequestError as e:
            return f"Could not request results from Google Speech Recognition service; {e}"
        except Exception as e:
            return f"Error: {e}"

# --- Streamlit UI ---
st.set_page_config(
    page_title="TechWorker: Advanced Technology Suite",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        'Get Help': 'https://www.streamlit.io/community',
        'Report a bug': 'https://github.com/streamlit/streamlit/issues',
        'About': 'TechWorker is an advanced technology suite for managing various tech tasks.'
    }
)

# Apply custom CSS for enhanced colorful technology theme
st.markdown("""
<style>
    /* Main background with gradient */
    .main {background: linear-gradient(135deg, #0e1117 0%, #1a1c25 100%); color: #ffffff;}
    
    /* Sidebar styling */
    .sidebar .sidebar-content {background: linear-gradient(180deg, #232F3E 0%, #1a1c25 100%);}
    .sidebar .sidebar-content .stSelectbox>div>div>select {background-color: #1e2129; color: white; border: 1px solid #FF9900;}
    
    /* Button styling with hover effects */
    .stButton>button {background: linear-gradient(90deg, #4CAF50 0%, #45a049 100%); color: white; border-radius: 5px; border: none; box-shadow: 0 2px 5px rgba(0,0,0,0.2); transition: all 0.3s ease;}
    .stButton>button:hover {background: linear-gradient(90deg, #45a049 0%, #4CAF50 100%); transform: translateY(-2px); box-shadow: 0 4px 8px rgba(0,0,0,0.3);}
    
    /* Input fields with glow effect on focus */
    .stTextInput>div>div>input {background-color: #1e2129; color: white; border: 1px solid #3a3f4b; border-radius: 5px; transition: all 0.3s ease;}
    .stTextInput>div>div>input:focus {border-color: #4CAF50; box-shadow: 0 0 8px rgba(76, 175, 80, 0.5);}
    .stTextArea>div>div>textarea {background-color: #1e2129; color: white; border: 1px solid #3a3f4b; border-radius: 5px; transition: all 0.3s ease;}
    .stTextArea>div>div>textarea:focus {border-color: #4CAF50; box-shadow: 0 0 8px rgba(76, 175, 80, 0.5);}
    .stSelectbox>div>div>select {background-color: #1e2129; color: white; border: 1px solid #3a3f4b; border-radius: 5px;}
    
    /* Headers with gradient text */
    .stHeader {color: #4CAF50;}
    h1 {background: linear-gradient(90deg, #4CAF50, #8BC34A); -webkit-background-clip: text; -webkit-text-fill-color: transparent; font-weight: 700;}
    h2, h3 {color: #4CAF50; font-weight: 600;}
    
    /* Tabs styling */
    .stTabs [data-baseweb="tab-list"] {gap: 8px; background-color: #1e2129; border-radius: 8px; padding: 5px;}
    .stTabs [data-baseweb="tab"] {background-color: #1e2129; color: white; border-radius: 4px; transition: all 0.2s ease; border: 1px solid #3a3f4b;}
    .stTabs [aria-selected="true"] {background: linear-gradient(90deg, #4CAF50 0%, #8BC34A 100%); color: white; border: none; transform: translateY(-2px); box-shadow: 0 4px 8px rgba(0,0,0,0.2);}
    .stTabs [data-baseweb="tab"]:hover:not([aria-selected="true"]) {background-color: #2a2e3a; border-color: #4CAF50;}
    
    /* Links and progress indicators */
    .stMarkdown a {color: #4CAF50; text-decoration: none; border-bottom: 1px dotted #4CAF50; transition: all 0.2s ease;}
    .stMarkdown a:hover {color: #8BC34A; border-bottom: 1px solid #8BC34A;}
    .stProgress > div > div > div > div {background: linear-gradient(90deg, #4CAF50 0%, #8BC34A 100%);}
    .stSpinner > div > div {border-top-color: #4CAF50;}
    
    /* Code blocks */
    .stCodeBlock {border-radius: 8px; border: 1px solid #3a3f4b;}
    .stCodeBlock pre {background-color: #1e2129 !important;}
    
    /* Dataframes */
    .dataframe {border-radius: 8px; overflow: hidden; border: 1px solid #3a3f4b;}
    .dataframe th {background-color: #232F3E !important; color: #FF9900 !important;}
    .dataframe td {background-color: #1e2129 !important; color: white !important;}
    
    /* Checkbox and radio buttons */
    .stCheckbox > div > div > div {border-color: #4CAF50 !important;}
    .stCheckbox > div > div > div[data-checked="true"] {background-color: #4CAF50 !important;}
    .stRadio > div > div > div {border-color: #4CAF50 !important;}
    .stRadio > div > div > div[data-checked="true"] {background-color: #4CAF50 !important;}
    
    /* Slider */
    .stSlider > div > div > div > div {background-color: #4CAF50 !important;}
    .stSlider > div > div > div > div > div {background-color: #8BC34A !important;}
    
    /* Expander */
    .streamlit-expanderHeader {background-color: #1e2129; border-radius: 5px; border: 1px solid #3a3f4b; color: #4CAF50 !important;}
    .streamlit-expanderHeader:hover {background-color: #2a2e3a; border-color: #4CAF50;}
    .streamlit-expanderContent {border: 1px solid #3a3f4b; border-top: none; border-radius: 0 0 5px 5px; padding: 10px;}
</style>
""", unsafe_allow_html=True)

st.title("🖥️ TechWorker: Advanced Technology Suite")

menu = [
    "Home",
    "All-in-One Utility",
    "File Management",
    "Linux Gemini (Natural Language)",
    "Linux Menu SSH (50 Commands)",
    "Voice Task Menu",
    "Gemini General Chat",
    "Docker Manager",
    "AWS Cloud Services" # New menu item
]
choice = st.sidebar.selectbox("Navigation", menu)


if choice == "Home":
    st.header("Welcome to TechWorker!")
    
    # Technology-themed introduction with animation
    st.markdown("""
    <div style='background-color: #1e2129; padding: 20px; border-radius: 10px; border-left: 5px solid #4CAF50;'>
    <h3 style='color: #4CAF50;'>Advanced Technology Suite</h3>
    <p>TechWorker is your comprehensive technology management platform, designed to streamline various technical tasks from a single, powerful interface.</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Feature cards with tech icons
    st.markdown("### 🔧 Core Technology Features")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        <div style='background-color: #1e2129; padding: 15px; border-radius: 5px; margin-bottom: 10px;'>
        <h4 style='color: #4CAF50;'>💬 Communication Tools</h4>
        <p>Send messages (WhatsApp, SMS, Email), make calls, and manage social media (Instagram, Twitter) from a unified interface.</p>
        </div>
        
        <div style='background-color: #1e2129; padding: 15px; border-radius: 5px; margin-bottom: 10px;'>
        <h4 style='color: #4CAF50;'>📁 File System Management</h4>
        <p>Advanced file operations: browse, upload, download, rename, delete, and preview files with an intuitive interface.</p>
        </div>
        
        <div style='background-color: #1e2129; padding: 15px; border-radius: 5px; margin-bottom: 10px;'>
         <h4 style='color: #4CAF50;'>🐳 Docker Management</h4>
         <p>Control Docker containers and images on remote servers with a comprehensive management interface.</p>
         </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div style='background-color: #1e2129; padding: 15px; border-radius: 5px; margin-bottom: 10px;'>
        <h4 style='color: #4CAF50;'>🧠 AI-Powered Linux Control</h4>
        <p>Use Google's Gemini AI to convert natural language into executable Linux commands on remote SSH servers.</p>
        </div>
        
        <div style='background-color: #1e2129; padding: 15px; border-radius: 5px; margin-bottom: 10px;'>
        <h4 style='color: #4CAF50;'>🖥️ Linux Command Suite</h4>
        <p>Access 50+ optimized Linux commands, ready to execute on remote servers with a single click.</p>
        </div>
        
        <div style='background-color: #1e2129; padding: 15px; border-radius: 5px; margin-bottom: 10px;'>
        <h4 style='color: #4CAF50;'>🎙️ Voice Control System</h4>
        <p>Control applications and system operations using advanced voice recognition technology.</p>
        </div>
        """, unsafe_allow_html=True)
    
    # System status indicator
    st.markdown("### 📊 System Status")
    st.markdown("""
    <div style='display: flex; align-items: center;'>
    <div style='width: 15px; height: 15px; border-radius: 50%; background-color: #4CAF50; margin-right: 10px;'></div>
    <span>All systems operational</span>
    </div>
    """, unsafe_allow_html=True)
    
    # Navigation instructions
    st.info("Navigate through the options in the sidebar to access TechWorker's advanced capabilities.")

elif choice == "All-in-One Utility":
    st.header("All-in-One Utility")
    st.write("Perform various communication and web-related tasks from here.")
    st.markdown("---")

    tabs = st.tabs([
        "WhatsApp (pywhatkit)", "Email (Gmail)", "WhatsApp (Twilio)", "SMS (Twilio)",
        "Call (Twilio)", "Google Search", "Instagram Post", "Twitter (X) Post",
        "Web Scraping", "Spoofed Email"
    ])
    
    # WhatsApp (pywhatkit)
    with tabs[0]:
        st.subheader("WhatsApp Message (using pywhatkit)")
        st.info("Note: This will open WhatsApp Web and send the message. Ensure your WhatsApp is linked to your browser.")
        number = st.text_input("Recipient Number (with country code, e.g., +91XXXXXXXXXX):", value=WHATSAPP_TEST_NUMBER, key="pywhatkit_num")
        message = st.text_area("Message to Send:", key="pywhatkit_msg")
        col1, col2 = st.columns(2)
        hour = col1.number_input("Hour (24h format):", min_value=0, max_value=23, value=datetime.datetime.now().hour, key="pywhatkit_hour")
        minute = col2.number_input("Minute:", min_value=0, max_value=59, value=(datetime.datetime.now().minute + 2) % 60, key="pywhatkit_min")
        if st.button("Schedule WhatsApp Message (pywhatkit)"):
            try:
                send_whatsapp_msg(number, message, hour, minute)
                st.success("WhatsApp message scheduled! A browser window will open shortly.")
            except Exception as e:
                st.error(f"Error sending WhatsApp message: {e}")

    # Email (Gmail)
    with tabs[1]:
        st.subheader("Send Email (via Gmail SMTP)")
        st.info("Ensure you've enabled 'App Passwords' for your Gmail account and used that as EMAIL_PASSWORD in `my_secrets.py`.")
        to_email = st.text_input("Recipient Email:", key="email_to")
        subject = st.text_input("Subject:", key="email_sub")
        body = st.text_area("Email Body:", key="email_body")
        if st.button("Send Email (Gmail)"):
            try:
                send_email(subject, body, to_email, EMAIL, EMAIL_PASSWORD)
                st.success("Email sent successfully!")
            except Exception as e:
                st.error(f"Error sending email: {e}")
                st.info("Common issues: Incorrect email/password, 'Less secure app access' or 'App Passwords' not enabled for Gmail.")

    # WhatsApp (Twilio)
    with tabs[2]:
        st.subheader("WhatsApp Message (using Twilio)")
        st.info("Requires a Twilio account and an active WhatsApp Sandbox or approved sender.")
        to_whatsapp = st.text_input("Recipient WhatsApp Number (e.g., +1234567890):", value=WHATSAPP_TEST_NUMBER, key="twilio_whatsapp_num")
        message = st.text_area("Message to Send (Twilio WhatsApp):", key="twilio_whatsapp_msg")
        if st.button("Send WhatsApp via Twilio"):
            try:
                send_whatsapp_twilio(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, TWILIO_WHATSAPP, to_whatsapp, message)
                st.success("WhatsApp message sent via Twilio!")
            except Exception as e:
                st.error(f"Error sending WhatsApp via Twilio: {e}")
                st.info("Check your Twilio SID, Auth Token, and phone numbers. Ensure your Twilio WhatsApp Sandbox is configured correctly.")

    # SMS (Twilio)
    with tabs[3]:
        st.subheader("Send SMS (using Twilio)")
        st.info("Requires a Twilio account and a Twilio phone number.")
        to_number = st.text_input("Recipient Mobile Number (e.g., +1234567890):", value=WHATSAPP_TEST_NUMBER, key="twilio_sms_num")
        message = st.text_area("SMS Message:", key="twilio_sms_msg")
        if st.button("Send SMS"):
            try:
                send_sms_twilio(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, TWILIO_PHONE, to_number, message)
                st.success("SMS sent via Twilio!")
            except Exception as e:
                st.error(f"Error sending SMS via Twilio: {e}")
                st.info("Verify your Twilio phone numbers and account credentials.")

    # Call (Twilio)
    with tabs[4]:
        st.subheader("Make Call (using Twilio)")
        st.info("Twilio will call the recipient and play audio from the provided TwiML URL.")
        to_number = st.text_input("Recipient Mobile Number (e.g., +1234567890):", value=WHATSAPP_TEST_NUMBER, key="twilio_call_num")
        twiml_url = st.text_input("TwiML URL (e.g., http://demo.twilio.com/docs/voice.xml):", value="http://demo.twilio.com/docs/voice.xml", key="twilio_twiml_url")
        if st.button("Make Call"):
            try:
                make_call(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, TWILIO_PHONE, to_number, twiml_url)
                st.success("Call initiated! Check your Twilio logs for status.")
            except Exception as e:
                st.error(f"Error making call via Twilio: {e}")
                st.info("Ensure the TwiML URL is accessible and your Twilio phone numbers are correct.")

    # Google Search
    with tabs[5]:
        st.subheader("Perform Google Search")
        query = st.text_input("Search Query:", key="Google Search_query")
        if st.button("Search Google"):
            if query:
                try:
                    result = search_google(query)
                    st.success(f"Google Search Result Title: **{result}**")
                    st.markdown(f"You can open the search results directly by clicking [here](https://www.google.com/search?q={query.replace(' ', '+')})")
                except Exception as e:
                    st.error(f"Error performing Google search: {e}")
            else:
                st.warning("Please enter a search query.")

    # Instagram Post
    with tabs[6]:
        st.subheader("Post on Instagram")
        st.info("This feature uses `instagrapi` which might require re-login sometimes. It's recommended to use an app-specific password if 2FA is enabled.")
        image_path = st.file_uploader("Upload Image (JPG, JPEG, PNG):", type=['jpg', 'jpeg', 'png'], key="insta_image_upload")
        caption = st.text_input("Caption for your Instagram post:", key="insta_caption")
        if st.button("Post to Instagram"):
            if image_path:
                try:
                    # Save the uploaded file temporarily
                    temp_image_path = f"temp_insta_{image_path.name}"
                    with open(temp_image_path, "wb") as f:
                        f.write(image_path.read())

                    st.info("Attempting to log in and post to Instagram...")
                    post_instagram(INSTAGRAM_USERNAME, INSTAGRAM_PASSWORD, temp_image_path, caption)
                    st.success("Image posted to Instagram successfully!")
                    os.remove(temp_image_path) # Clean up temp file
                except Exception as e:
                    st.error(f"Error posting to Instagram: {e}")
                    st.info("Common issues: Incorrect credentials, Instagram blocking login, or `instagrapi` session issues. Try again or check your account.")
            else:
                st.warning("Please upload an image to post on Instagram.")

    # Twitter (X) Post
    with tabs[7]:
        st.subheader("Post a Tweet (X)")
        st.info("Ensure your Twitter API credentials (Consumer Key, Consumer Secret, Access Token, Access Secret) are correctly configured.")
        tweet_text = st.text_area("Your Tweet:", key="tweet_text_input", max_chars=280)
        if st.button("Post Tweet"):
            if tweet_text:
                try:
                    post_tweet(TWITTER_API_KEY, TWITTER_API_SECRET, TWITTER_ACCESS_TOKEN, TWITTER_ACCESS_TOKEN_SECRET, tweet_text)
                    st.success("Tweet posted successfully!")
                except Exception as e:
                    st.error(f"Error posting tweet: {e}")
                    st.info("Check your Twitter API keys and tokens. Ensure the app has write permissions.")
            else:
                st.warning("Please enter some text for your tweet.")

    # Web Scraping
    with tabs[8]:
        st.subheader("Web Scraper")
        st.info("This is a basic scraper that fetches the raw HTML content of a given URL.")
        url = st.text_input("URL to Scrape (e.g., https://example.com):", key="scrape_url")
        if st.button("Download Web Page HTML"):
            if url:
                try:
                    data = download_data(url)
                    st.code(data, language="html")
                    st.success("HTML content downloaded and displayed.")
                except requests.exceptions.RequestException as e:
                    st.error(f"Network error or invalid URL: {e}")
                except Exception as e:
                    st.error(f"Error scraping data: {e}")
            else:
                st.warning("Please enter a URL to scrape.")

    # Spoofed Email
    with tabs[9]:
        st.subheader("Send Spoofed Email (Advanced/Requires Specific SMTP Setup)")
        st.warning("Use this feature responsibly and **only for legitimate, authorized purposes** (e.g., testing your own mail server configuration). Misuse can have serious legal consequences.")
        st.info("This method requires an SMTP server that allows sending emails with a different 'From' address without strict authentication against that 'From' address. Most public SMTP servers (like Gmail, Outlook) will not allow this easily and will often mark such emails as spam or reject them.")
        from_email = st.text_input("From Email (the address you want to appear as the sender):", value="", key="spoof_from")
        to_email = st.text_input("To Email (recipient):", value="", key="spoof_to")
        subject = st.text_input("Subject:", key="spoof_sub")
        body = st.text_area("Email Body:", key="spoof_body")
        smtp_server = st.text_input("SMTP Server (e.g., smtp.mailgun.org, your_local_smtp_server):", value="", key="spoof_server")
        smtp_port = st.number_input("SMTP Port (e.g., 587 for TLS, 465 for SSL):", value=587, key="spoof_port")
        password = st.text_input("SMTP Server Password (if authentication is required):", type="password", key="spoof_pass")
        
        if st.button("Send Spoofed Email"):
            if from_email and to_email and smtp_server and body:
                try:
                    spoofed_email(subject, body, from_email, to_email, smtp_server, smtp_port, password)
                    st.success("Spoofed email attempt sent! Check the recipient's spam folder if it doesn't appear in inbox.")
                except Exception as e:
                    st.error(f"Error sending spoofed email: {e}")
                    st.info("Possible issues: Incorrect SMTP server/port, authentication failure, or the SMTP server disallows spoofing.")
            else:
                st.warning("Please fill in all required fields for spoofed email.")


elif choice == "File Management":
    st.header("📁 File System Management")
    st.write("Manage files and folders on your **local machine**.")
    st.markdown("---")

    default_dir = os.getcwd()
    dir_input = st.text_input("Enter directory path (e.g., C:/Users/YourUser/Documents or /home/youruser/documents):", value=default_dir)
    
    # Validate and set current directory
    current_dir = default_dir
    if os.path.exists(dir_input) and os.path.isdir(dir_input):
        current_dir = dir_input
    else:
        st.warning(f"Invalid directory path: '{dir_input}'. Reverting to default: '{default_dir}'")
        current_dir = default_dir

    st.subheader(f"Current Directory: `{current_dir}`")
    st.markdown("---")

    st.subheader("List of Files and Folders")
    df = list_files_df(current_dir)
    search = st.text_input("Search files/folders by name:", key="file_search")
    if search:
        df = df[df['Name'].str.contains(search, case=False)]
    st.dataframe(df, use_container_width=True)

    selected_file_to_preview = st.selectbox("Select a file/folder to preview (or select from list for actions below):", [""] + df['Name'].tolist(), key="preview_file_select")
    if selected_file_to_preview:
        file_path = os.path.join(current_dir, selected_file_to_preview)
        if os.path.isfile(file_path):
            st.write(f"### Preview of '{selected_file_to_preview}':")
            preview_file(file_path)
        else:
            st.info(f"'{selected_file_to_preview}' is a folder. Only files can be previewed.")
    st.markdown("---")

    st.subheader("Rename File or Folder")
    old_name_rename = st.text_input("Original name (file or folder):", key="rename_old")
    new_name_rename = st.text_input("New name:", key="rename_new")
    if st.button("Rename Selected"):
        if old_name_rename and new_name_rename:
            try:
                result = rename_file(current_dir, old_name_rename, new_name_rename)
                st.success(result)
                st.rerun() # Refresh list
            except FileNotFoundError:
                st.error("File or folder not found. Please check the name.")
            except Exception as e:
                st.error(f"Error renaming: {e}")
        else:
            st.error("Please enter both original and new names.")
    st.markdown("---")

    st.subheader("Delete File or Folder")
    name_to_delete = st.text_input("Name of file or folder to delete (case-sensitive):", key="delete_name")
    if st.button("Delete Selected"):
        if name_to_delete:
            try:
                result = delete_path(current_dir, name_to_delete)
                st.success(result)
                st.rerun() # Refresh list
            except FileNotFoundError:
                st.error("File or folder not found. Please check the name.")
            except OSError as e:
                st.error(f"Permission error or directory not empty: {e}")
            except Exception as e:
                st.error(f"Error deleting: {e}")
        else:
            st.error("Please enter a name to delete.")
    st.markdown("---")

    st.subheader("Create New Directory")
    folder_name_create = st.text_input("Name for the new directory:", key="create_dir")
    if st.button("Create Directory"):
        if folder_name_create:
            try:
                result = create_dir(current_dir, folder_name_create)
                st.success(result)
                st.rerun() # Refresh list
            except Exception as e:
                st.error(f"Error creating directory: {e}")
        else:
            st.error("Please enter a directory name.")
    st.markdown("---")

    st.subheader("Upload File")
    uploaded_file = st.file_uploader("Choose a file to upload to the current directory", key="upload_file_widget")
    if uploaded_file is not None:
        file_path_upload = os.path.join(current_dir, uploaded_file.name)
        try:
            with open(file_path_upload, "wb") as f:
                f.write(uploaded_file.getbuffer())
            st.success(f"File '{uploaded_file.name}' uploaded successfully!")
            st.rerun() # Refresh list
        except Exception as e:
            st.error(f"Error uploading file: {e}")
    st.markdown("---")

    st.subheader("Download File")
    files_for_download = [f for f in os.listdir(current_dir) if os.path.isfile(os.path.join(current_dir, f))]
    if files_for_download:
        selected_file_to_download = st.selectbox("Select a file to download from the current directory:", files_for_download, key="download_file_select")
        if st.button("Download Selected File"):
            file_path_download = os.path.join(current_dir, selected_file_to_download)
            try:
                with open(file_path_download, "rb") as f:
                    file_bytes = f.read()
                st.download_button("Click to Download", data=file_bytes, file_name=selected_file_to_download, mime="application/octet-stream")
            except FileNotFoundError:
                st.error("Selected file not found.")
            except Exception as e:
                st.error(f"Error preparing file for download: {e}")
    else:
        st.info("No files available in the current directory to download.")


elif choice == "Linux Gemini (Natural Language)":
    st.header("🧠 Linux Gemini (Natural Language to Command)")
    st.write("Describe your desired Linux task in natural language, and Gemini will attempt to generate and execute the corresponding command on your **remote SSH server**.")
    st.markdown("---")

    prompt = st.text_input("Describe your Linux task (e.g., 'list all files in /var/log', 'show available disk space', 'restart nginx service'):", key="gemini_linux_prompt")
    if st.button("Generate & Run Linux Command (via Gemini)"):
        if prompt:
            st.info(f"Generating Linux command for: '{prompt}'...")
            try:
                linux_cmd = gemini_linux_command(prompt)
                st.success(f"Generated Command: `{linux_cmd}`")
                
                st.info(f"Running command on remote SSH server ({SSH_USER}@{SSH_IP})...")
                output = run_ssh_command(linux_cmd)
                
                st.subheader("Command Output:")
                st.code(output, language="bash")
            except Exception as e:
                st.error(f"An error occurred: {e}. Make sure your Gemini API key is valid and SSH details are correct.")
        else:
            st.warning("Please enter a description for your Linux task.")

elif choice == "Linux Menu SSH (50 Commands)":
    st.header("🖥️ Remote Linux Command Executor (Curated Menu)")
    st.write("Execute a selection of common Linux commands directly on your **remote SSH server**.")
    st.markdown("---")

    cmd_description = st.selectbox("Select a Linux Command to run:", list(LINUX_MENU_50.keys()), key="linux_menu_ssh_select")
    
    selected_command = LINUX_MENU_50[cmd_description]
    st.info(f"Command to be executed: `{selected_command}`")

    if st.button("Run Command on Remote Server"):
        st.info(f"Running command on remote SSH server ({SSH_USER}@{SSH_IP})...")
        try:
            output = run_ssh_command(selected_command)
            st.subheader("Command Output:")
            st.code(output, language="bash")
        except Exception as e:
            st.error(f"An error occurred: {e}. Ensure your SSH details are correct and the server is reachable.")

elif choice == "Voice Task Menu":
    st.header("🎙️ Voice Task Menu (Local Machine)")
    st.write("Control basic operations on your **local machine** using voice commands.")
    st.markdown("---")

    st.write("Try saying commands like: **'open notepad'**, **'open vs code'**, or **'shutdown'**.")
    st.warning("The 'shutdown' command will shut down the machine running this Streamlit application. Use with caution.")

    if st.button("🎤 Start Listening (Microphone)"):
        st.write("Please speak into your microphone...")
        voice_command = recognize_speech()
        st.success(f"You said: **{voice_command}**")
        if voice_command and not voice_command.startswith("Error:"): # Check if recognition was successful
            response = voice_task(voice_command)
            st.success(f"Action: **{response}**")
        elif voice_command.startswith("Error:"):
            st.error(voice_command) # Display the speech recognition error
        else:
            st.info("No voice command detected or understood.")
    
    st.markdown("---")
    st.subheader("Or Type Your Command Manually")
    typed_command = st.text_input("Type a command (e.g., 'open notepad'):", key="typed_voice_command")
    if st.button("Run Typed Local Task"):
        if typed_command:
            response = voice_task(typed_command)
            st.success(f"Action: **{response}**")
        else:
            st.warning("Please type a command to run.")

elif choice == "Gemini General Chat": # New Gemini General Chat section
    st.header("💬 Gemini General Chat")
    st.write("Have a conversation with Google's Gemini AI. Ask anything you like!")
    st.markdown("---")

    chat_prompt = st.text_area("Ask Gemini a question or give a prompt:", key="gemini_chat_prompt", height=150)
    
    if st.button("Ask Gemini"):
        if chat_prompt:
            with st.spinner("Gemini is thinking..."):
                try:
                    gemini_response = gemini_general_chat(chat_prompt)
                    st.success("Gemini's Response:")
                    st.write(gemini_response)
                except Exception as e:
                    st.error(f"Error communicating with Gemini: {e}. Please check your API key and internet connection.")
        else:
            st.warning("Please enter a question or prompt for Gemini.")

elif choice == "Docker Manager":
    st.header("🐳 Docker Container Management System")
    
    # Technology-themed introduction
    st.markdown("""
    <div style='background-color: #1e2129; padding: 15px; border-radius: 10px; border-left: 5px solid #4CAF50; margin-bottom: 20px;'>
    <h4 style='color: #4CAF50;'>Container Orchestration Interface</h4>
    <p>Manage Docker containers and images on remote servers with advanced SSH connectivity.</p>
    </div>
    """, unsafe_allow_html=True)
    
    # SSH Credentials with styled container
    st.markdown("""
    <div style='background-color: #1e2129; padding: 15px; border-radius: 5px; margin-bottom: 20px;'>
    <h4 style='color: #4CAF50;'>🔐 Secure Connection Configuration</h4>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    with col1:
        host = st.text_input("SSH Host (e.g., 192.168.1.10)", value=SSH_IP if 'SSH_IP' in globals() else "") 
    with col2:
        username = st.text_input("SSH Username", value=SSH_USER if 'SSH_USER' in globals() else "") 
    
    password = st.text_input("SSH Password", type="password", value=SSH_PASS if 'SSH_PASS' in globals() else "") 
    
    # Run remote command 
    def run_remote_command(cmd): 
        try: 
            ssh = paramiko.SSHClient() 
            ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy()) 
            ssh.connect(hostname=host, username=username, password=password, timeout=5) 
            stdin, stdout, stderr = ssh.exec_command(cmd) 
            out = stdout.read().decode() 
            err = stderr.read().decode() 
            ssh.close() 
            return out if out else err 
        except Exception as e: 
            return f"SSH ERROR: {e}" 
    
    # Validate SSH credentials 
    if host and username and password: 
        with st.spinner("Establishing secure connection..."): 
            test_result = run_remote_command("echo Connection Successful") 
        
        if "SSH ERROR" not in test_result: 
            st.success("✅ SSH Connection Established Successfully") 
            
            # Docker Menu Options with styled container
            st.markdown("""
            <div style='background-color: #1e2129; padding: 15px; border-radius: 5px; margin-bottom: 20px;'>
            <h4 style='color: #4CAF50;'>🐋 Container Operations</h4>
            <p>Select an operation to manage your Docker environment</p>
            </div>
            """, unsafe_allow_html=True)
            
            menu = [ 
                "Launch New Container", 
                "Stop a Container", 
                "Remove a Container", 
                "Start a Container", 
                "List Docker Images", 
                "List All Containers", 
                "Pull an Image", 
                "Run Docker in Docker", 
                "Exit" 
            ] 
            
            choice = st.selectbox("Select an operation:", menu, key="docker_operation") 
    
            if choice == "Launch New Container": 
                st.markdown("""
                <div style='background-color: #1e2129; padding: 10px; border-radius: 5px; margin-bottom: 10px;'>
                <h5 style='color: #4CAF50;'>🚀 Container Deployment</h5>
                </div>
                """, unsafe_allow_html=True)
                
                col1, col2 = st.columns(2)
                with col1:
                    name = st.text_input("Container Name", key="container_name") 
                with col2:
                    image = st.text_input("Image Name (e.g., nginx:latest)", key="image_name") 
                
                port_mapping = st.text_input("Port Mapping (optional, e.g., 80:80)", key="port_mapping")
                volumes = st.text_input("Volume Mapping (optional, e.g., /host/path:/container/path)", key="volumes")
                
                if st.button("🚀 Deploy Container", key="launch_container"): 
                     with st.spinner("Deploying container..."):
                         cmd = f"docker run -dit"
                         if port_mapping:
                             cmd += f" -p {port_mapping}"
                         if volumes:
                             cmd += f" -v {volumes}"
                         cmd += f" --name {name} {image}"
                         result = run_remote_command(cmd) 
                         
                     st.markdown("""
                     <div style='background-color: #1e2129; padding: 10px; border-radius: 5px; margin-top: 10px;'>
                     <h5 style='color: #4CAF50;'>📋 Deployment Result</h5>
                     </div>
                     """, unsafe_allow_html=True)
                     st.code(result) 
    
            elif choice == "Stop a Container": 
                st.markdown("""
                <div style='background-color: #1e2129; padding: 10px; border-radius: 5px; margin-bottom: 10px;'>
                <h5 style='color: #4CAF50;'>⏹️ Container Shutdown</h5>
                </div>
                """, unsafe_allow_html=True)
                
                name = st.text_input("Enter container name to stop", key="stop_container_name") 
                if st.button("⏹️ Stop Container", key="stop_btn"): 
                    cmd = f"docker stop {name}" 
                    with st.spinner("Stopping container..."):
                        result = run_remote_command(cmd) 
                    
                    st.markdown("""
                    <div style='background-color: #1e2129; padding: 10px; border-radius: 5px; margin-top: 10px;'>
                    <h5 style='color: #4CAF50;'>📋 Operation Result</h5>
                    </div>
                    """, unsafe_allow_html=True)
                    st.code(result) 
    
            elif choice == "Remove a Container": 
                st.markdown("""
                <div style='background-color: #1e2129; padding: 10px; border-radius: 5px; margin-bottom: 10px;'>
                <h5 style='color: #4CAF50;'>🗑️ Container Removal</h5>
                </div>
                """, unsafe_allow_html=True)
                
                name = st.text_input("Enter container name to remove", key="remove_container_name") 
                force = st.checkbox("Force removal", value=True, key="force_remove")
                if st.button("🗑️ Remove Container", key="remove_btn"): 
                    cmd = f"docker rm {'-f' if force else ''} {name}" 
                    with st.spinner("Removing container..."):
                        result = run_remote_command(cmd) 
                    
                    st.markdown("""
                    <div style='background-color: #1e2129; padding: 10px; border-radius: 5px; margin-top: 10px;'>
                    <h5 style='color: #4CAF50;'>📋 Operation Result</h5>
                    </div>
                    """, unsafe_allow_html=True)
                    st.code(result) 
    
            elif choice == "Start a Container": 
                st.markdown("""
                <div style='background-color: #1e2129; padding: 10px; border-radius: 5px; margin-bottom: 10px;'>
                <h5 style='color: #4CAF50;'>▶️ Container Startup</h5>
                </div>
                """, unsafe_allow_html=True)
                
                name = st.text_input("Enter container name to start", key="start_container_name") 
                if st.button("▶️ Start Container", key="start_btn"): 
                    cmd = f"docker start {name}" 
                    with st.spinner("Starting container..."):
                        result = run_remote_command(cmd) 
                    
                    st.markdown("""
                    <div style='background-color: #1e2129; padding: 10px; border-radius: 5px; margin-top: 10px;'>
                    <h5 style='color: #4CAF50;'>📋 Operation Result</h5>
                    </div>
                    """, unsafe_allow_html=True)
                    st.code(result) 
    
            elif choice == "List Docker Images": 
                st.markdown("""
                <div style='background-color: #1e2129; padding: 10px; border-radius: 5px; margin-bottom: 10px;'>
                <h5 style='color: #4CAF50;'>🖼️ Image Repository</h5>
                </div>
                """, unsafe_allow_html=True)
                
                if st.button("📋 Show Available Images", key="show_images_btn"): 
                    cmd = "docker images" 
                    with st.spinner("Fetching images..."):
                        result = run_remote_command(cmd) 
                    
                    st.markdown("""
                    <div style='background-color: #1e2129; padding: 10px; border-radius: 5px; margin-top: 10px;'>
                    <h5 style='color: #4CAF50;'>📋 Available Images</h5>
                    </div>
                    """, unsafe_allow_html=True)
                    st.code(result) 
    
            elif choice == "List All Containers": 
                st.markdown("""
                <div style='background-color: #1e2129; padding: 10px; border-radius: 5px; margin-bottom: 10px;'>
                <h5 style='color: #4CAF50;'>📦 Container Inventory</h5>
                </div>
                """, unsafe_allow_html=True)
                
                if st.button("📋 Show All Containers", key="show_containers_btn"): 
                    cmd = "docker ps -a" 
                    with st.spinner("Fetching containers..."):
                        result = run_remote_command(cmd) 
                    
                    st.markdown("""
                    <div style='background-color: #1e2129; padding: 10px; border-radius: 5px; margin-top: 10px;'>
                    <h5 style='color: #4CAF50;'>📋 Container Inventory</h5>
                    </div>
                    """, unsafe_allow_html=True)
                    st.code(result) 
    
            elif choice == "Pull an Image": 
                st.markdown("""
                <div style='background-color: #1e2129; padding: 10px; border-radius: 5px; margin-bottom: 10px;'>
                <h5 style='color: #4CAF50;'>⬇️ Image Acquisition</h5>
                </div>
                """, unsafe_allow_html=True)
                
                image = st.text_input("Enter image name to pull (e.g., ubuntu:latest)", key="pull_image_name") 
                if st.button("⬇️ Pull Image", key="pull_image_btn"): 
                    cmd = f"docker pull {image}" 
                    with st.spinner("Pulling image from registry..."):
                        result = run_remote_command(cmd) 
                    
                    st.markdown("""
                    <div style='background-color: #1e2129; padding: 10px; border-radius: 5px; margin-top: 10px;'>
                    <h5 style='color: #4CAF50;'>📋 Pull Operation Result</h5>
                    </div>
                    """, unsafe_allow_html=True)
                    st.code(result) 
    
            elif choice == "Run Docker in Docker": 
                st.markdown("""
                <div style='background-color: #1e2129; padding: 10px; border-radius: 5px; margin-bottom: 10px;'>
                <h5 style='color: #4CAF50;'>🔄 Nested Containerization</h5>
                <p>Launch Docker-in-Docker (DinD) for advanced container operations</p>
                </div>
                """, unsafe_allow_html=True)
                
                col1, col2 = st.columns(2)
                with col1:
                    container_name = st.text_input("DinD Container Name", value="dind-container", key="dind_name") 
                with col2:
                    privileged = st.checkbox("Run in Privileged Mode", value=True, key="dind_privileged")
                
                image = "docker:dind" 
                if st.button("🚀 Launch DinD Environment", key="launch_dind_btn"): 
                     cmd = f"docker run {'--privileged' if privileged else ''} -dit --name {container_name} {image}" 
                     with st.spinner("Launching Docker-in-Docker environment..."):
                         result = run_remote_command(cmd) 
                     
                     st.markdown("""
                     <div style='background-color: #1e2129; padding: 10px; border-radius: 5px; margin-top: 10px;'>
                     <h5 style='color: #4CAF50;'>📋 DinD Deployment Result</h5>
                     </div>
                     """, unsafe_allow_html=True)
                     st.code(result) 
    
            elif choice == "Exit": 
                st.markdown("### 🔒 You selected to exit. You can now close the tab or restart the app.") 
                st.stop() 
    
        else: 
            st.error(test_result)  # show SSH error 
    else: 
         st.info("ℹ Please enter valid SSH credentials to continue.")

elif choice == "AWS Cloud Services":
    st.markdown("""
    <div style='background-color: #232F3E; padding: 20px; border-radius: 10px; margin-bottom: 20px;'>
        <h1 style='color: #FF9900; text-align: center;'>☁️ AWS Cloud Services Explorer</h1>
        <p style='color: #ffffff; text-align: center; font-size: 18px;'>Comprehensive guide to Amazon Web Services ecosystem</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Introduction section
    st.markdown("""
    <div style='background-color: #1e2129; padding: 15px; border-radius: 8px; margin-bottom: 20px;'>
        <h3 style='color: #FF9900;'>About AWS</h3>
        <p style='color: #ffffff;'>Amazon Web Services (AWS) is a comprehensive and widely adopted cloud platform offering over 200 fully featured services from data centers globally. Millions of customers—including the fastest-growing startups, largest enterprises, and leading government agencies—are using AWS to lower costs, become more agile, and innovate faster.</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Category tabs
    tabs = st.tabs(["Compute", "Storage", "Database", "Networking", "Security", "Analytics", "AI/ML", "Integration", "Management", "Developer Tools"])
    
    # Compute Services
    with tabs[0]:
        st.markdown("""
        <div style='background-color: #1e2129; padding: 15px; border-radius: 8px; margin-bottom: 20px;'>
            <h3 style='color: #FF9900;'>🖥️ Compute Services</h3>
            <p style='color: #ffffff;'>AWS compute services provide the processing power for your applications.</p>
        </div>
        """, unsafe_allow_html=True)
        
        compute_services = [
            {"name": "EC2 (Elastic Compute Cloud)", "description": "Virtual servers in the cloud", "color": "#E7157B"},
            {"name": "Lambda", "description": "Run code without thinking about servers", "color": "#FF9900"},
            {"name": "ECS (Elastic Container Service)", "description": "Run containerized applications", "color": "#1166BB"},
            {"name": "EKS (Elastic Kubernetes Service)", "description": "Managed Kubernetes service", "color": "#7AA116"},
            {"name": "Fargate", "description": "Serverless compute for containers", "color": "#E7157B"},
            {"name": "Batch", "description": "Run batch computing workloads", "color": "#FF9900"},
            {"name": "Lightsail", "description": "Virtual private servers made easy", "color": "#1166BB"},
            {"name": "Elastic Beanstalk", "description": "Run and manage web apps", "color": "#7AA116"},
            {"name": "App Runner", "description": "Build and run containerized web apps", "color": "#E7157B"},
            {"name": "EC2 Auto Scaling", "description": "Automatically adjust compute capacity", "color": "#FF9900"}
        ]
        
        col1, col2 = st.columns(2)
        for i, service in enumerate(compute_services):
            with col1 if i % 2 == 0 else col2:
                st.markdown(f"""
                <div style='background-color: {service['color']}22; border-left: 5px solid {service['color']}; padding: 10px; border-radius: 5px; margin-bottom: 10px;'>
                    <h4 style='color: {service['color']};'>{service['name']}</h4>
                    <p style='color: #ffffff;'>{service['description']}</p>
                </div>
                """, unsafe_allow_html=True)
    
    # Storage Services
    with tabs[1]:
        st.markdown("""
        <div style='background-color: #1e2129; padding: 15px; border-radius: 8px; margin-bottom: 20px;'>
            <h3 style='color: #FF9900;'>💾 Storage Services</h3>
            <p style='color: #ffffff;'>AWS storage services provide scalable and durable storage for your data.</p>
        </div>
        """, unsafe_allow_html=True)
        
        storage_services = [
            {"name": "S3 (Simple Storage Service)", "description": "Object storage built to store and retrieve any amount of data", "color": "#E7157B"},
            {"name": "EBS (Elastic Block Store)", "description": "Persistent block storage for EC2 instances", "color": "#FF9900"},
            {"name": "EFS (Elastic File System)", "description": "Scalable file storage for EC2 instances", "color": "#1166BB"},
            {"name": "FSx", "description": "Fully managed third-party file systems", "color": "#7AA116"},
            {"name": "S3 Glacier", "description": "Low-cost archive storage in the cloud", "color": "#E7157B"},
            {"name": "Storage Gateway", "description": "Hybrid storage integration", "color": "#FF9900"},
            {"name": "AWS Backup", "description": "Centralized backup across AWS services", "color": "#1166BB"},
            {"name": "Snow Family", "description": "Physical devices to migrate data into and out of AWS", "color": "#7AA116"},
            {"name": "AWS Transfer Family", "description": "Transfer files to Amazon S3 using SFTP, FTPS, or FTP", "color": "#E7157B"},
            {"name": "CloudFront", "description": "Global content delivery network", "color": "#FF9900"}
        ]
        
        col1, col2 = st.columns(2)
        for i, service in enumerate(storage_services):
            with col1 if i % 2 == 0 else col2:
                st.markdown(f"""
                <div style='background-color: {service['color']}22; border-left: 5px solid {service['color']}; padding: 10px; border-radius: 5px; margin-bottom: 10px;'>
                    <h4 style='color: {service['color']};'>{service['name']}</h4>
                    <p style='color: #ffffff;'>{service['description']}</p>
                </div>
                """, unsafe_allow_html=True)
    
    # Database Services
    with tabs[2]:
        st.markdown("""
        <div style='background-color: #1e2129; padding: 15px; border-radius: 8px; margin-bottom: 20px;'>
            <h3 style='color: #FF9900;'>🗄️ Database Services</h3>
            <p style='color: #ffffff;'>AWS database services provide specialized database engines for different data types and use cases.</p>
        </div>
        """, unsafe_allow_html=True)
        
        database_services = [
            {"name": "RDS (Relational Database Service)", "description": "Managed relational database service for MySQL, PostgreSQL, etc.", "color": "#E7157B"},
            {"name": "DynamoDB", "description": "Managed NoSQL database service", "color": "#FF9900"},
            {"name": "ElastiCache", "description": "In-memory caching service", "color": "#1166BB"},
            {"name": "Neptune", "description": "Fully managed graph database service", "color": "#7AA116"},
            {"name": "Redshift", "description": "Fully managed data warehouse service", "color": "#E7157B"},
            {"name": "DocumentDB", "description": "MongoDB-compatible document database", "color": "#FF9900"},
            {"name": "Keyspaces", "description": "Managed Cassandra-compatible database", "color": "#1166BB"},
            {"name": "Timestream", "description": "Time series database service", "color": "#7AA116"},
            {"name": "QLDB (Quantum Ledger Database)", "description": "Fully managed ledger database", "color": "#E7157B"},
            {"name": "Database Migration Service", "description": "Migrate databases to AWS with minimal downtime", "color": "#FF9900"}
        ]
        
        col1, col2 = st.columns(2)
        for i, service in enumerate(database_services):
            with col1 if i % 2 == 0 else col2:
                st.markdown(f"""
                <div style='background-color: {service['color']}22; border-left: 5px solid {service['color']}; padding: 10px; border-radius: 5px; margin-bottom: 10px;'>
                    <h4 style='color: {service['color']};'>{service['name']}</h4>
                    <p style='color: #ffffff;'>{service['description']}</p>
                </div>
                """, unsafe_allow_html=True)
    
    # Networking Services
    with tabs[3]:
        st.markdown("""
        <div style='background-color: #1e2129; padding: 15px; border-radius: 8px; margin-bottom: 20px;'>
            <h3 style='color: #FF9900;'>🌐 Networking Services</h3>
            <p style='color: #ffffff;'>AWS networking services provide the connectivity for your AWS resources.</p>
        </div>
        """, unsafe_allow_html=True)
        
        networking_services = [
            {"name": "VPC (Virtual Private Cloud)", "description": "Isolated cloud resources", "color": "#E7157B"},
            {"name": "Direct Connect", "description": "Dedicated network connection to AWS", "color": "#FF9900"},
            {"name": "Route 53", "description": "Scalable domain name system (DNS)", "color": "#1166BB"},
            {"name": "API Gateway", "description": "Create, publish, and manage APIs", "color": "#7AA116"},
            {"name": "Elastic Load Balancing", "description": "Distribute incoming traffic", "color": "#E7157B"},
            {"name": "Global Accelerator", "description": "Improve global application availability", "color": "#FF9900"},
            {"name": "Transit Gateway", "description": "Connect VPCs and on-premises networks", "color": "#1166BB"},
            {"name": "PrivateLink", "description": "Private connectivity between VPCs and services", "color": "#7AA116"},
            {"name": "App Mesh", "description": "Application-level networking", "color": "#E7157B"},
            {"name": "Cloud Map", "description": "Service discovery for cloud resources", "color": "#FF9900"}
        ]
        
        col1, col2 = st.columns(2)
        for i, service in enumerate(networking_services):
            with col1 if i % 2 == 0 else col2:
                st.markdown(f"""
                <div style='background-color: {service['color']}22; border-left: 5px solid {service['color']}; padding: 10px; border-radius: 5px; margin-bottom: 10px;'>
                    <h4 style='color: {service['color']};'>{service['name']}</h4>
                    <p style='color: #ffffff;'>{service['description']}</p>
                </div>
                """, unsafe_allow_html=True)
    
    # Security Services
    with tabs[4]:
        st.markdown("""
        <div style='background-color: #1e2129; padding: 15px; border-radius: 8px; margin-bottom: 20px;'>
            <h3 style='color: #FF9900;'>🔒 Security Services</h3>
            <p style='color: #ffffff;'>AWS security services help protect your data, accounts, and workloads from unauthorized access.</p>
        </div>
        """, unsafe_allow_html=True)
        
        security_services = [
            {"name": "IAM (Identity and Access Management)", "description": "Manage access to AWS services and resources", "color": "#E7157B"},
            {"name": "Cognito", "description": "Add user sign-up, sign-in, and access control", "color": "#FF9900"},
            {"name": "GuardDuty", "description": "Threat detection service", "color": "#1166BB"},
            {"name": "Inspector", "description": "Automated security assessment service", "color": "#7AA116"},
            {"name": "Macie", "description": "Discover and protect sensitive data", "color": "#E7157B"},
            {"name": "WAF (Web Application Firewall)", "description": "Filter malicious web traffic", "color": "#FF9900"},
            {"name": "Shield", "description": "DDoS protection", "color": "#1166BB"},
            {"name": "Secrets Manager", "description": "Rotate, manage, and retrieve secrets", "color": "#7AA116"},
            {"name": "KMS (Key Management Service)", "description": "Create and control encryption keys", "color": "#E7157B"},
            {"name": "Security Hub", "description": "Comprehensive security and compliance center", "color": "#FF9900"}
        ]
        
        col1, col2 = st.columns(2)
        for i, service in enumerate(security_services):
            with col1 if i % 2 == 0 else col2:
                st.markdown(f"""
                <div style='background-color: {service['color']}22; border-left: 5px solid {service['color']}; padding: 10px; border-radius: 5px; margin-bottom: 10px;'>
                    <h4 style='color: {service['color']};'>{service['name']}</h4>
                    <p style='color: #ffffff;'>{service['description']}</p>
                </div>
                """, unsafe_allow_html=True)
    
    # Analytics Services
    with tabs[5]:
        st.markdown("""
        <div style='background-color: #1e2129; padding: 15px; border-radius: 8px; margin-bottom: 20px;'>
            <h3 style='color: #FF9900;'>📊 Analytics Services</h3>
            <p style='color: #ffffff;'>AWS analytics services help you analyze and extract value from your data.</p>
        </div>
        """, unsafe_allow_html=True)
        
        analytics_services = [
            {"name": "Athena", "description": "Query data in S3 using SQL", "color": "#E7157B"},
            {"name": "EMR (Elastic MapReduce)", "description": "Big data processing", "color": "#FF9900"},
            {"name": "CloudSearch", "description": "Set up, manage, and scale search solution", "color": "#1166BB"},
            {"name": "Elasticsearch Service", "description": "Deploy, operate, and scale Elasticsearch", "color": "#7AA116"},
            {"name": "Kinesis", "description": "Analyze real-time streaming data", "color": "#E7157B"},
            {"name": "QuickSight", "description": "Business intelligence service", "color": "#FF9900"},
            {"name": "Data Pipeline", "description": "Orchestration service for data-driven workflows", "color": "#1166BB"},
            {"name": "Glue", "description": "Prepare and load data for analytics", "color": "#7AA116"},
            {"name": "Lake Formation", "description": "Build, secure, and manage data lakes", "color": "#E7157B"},
            {"name": "Data Exchange", "description": "Find, subscribe to, and use third-party data", "color": "#FF9900"}
        ]
        
        col1, col2 = st.columns(2)
        for i, service in enumerate(analytics_services):
            with col1 if i % 2 == 0 else col2:
                st.markdown(f"""
                <div style='background-color: {service['color']}22; border-left: 5px solid {service['color']}; padding: 10px; border-radius: 5px; margin-bottom: 10px;'>
                    <h4 style='color: {service['color']};'>{service['name']}</h4>
                    <p style='color: #ffffff;'>{service['description']}</p>
                </div>
                """, unsafe_allow_html=True)
    
    # AI/ML Services
    with tabs[6]:
        st.markdown("""
        <div style='background-color: #1e2129; padding: 15px; border-radius: 8px; margin-bottom: 20px;'>
            <h3 style='color: #FF9900;'>🧠 AI/ML Services</h3>
            <p style='color: #ffffff;'>AWS AI/ML services help you add intelligence to your applications.</p>
        </div>
        """, unsafe_allow_html=True)
        
        aiml_services = [
            {"name": "SageMaker", "description": "Build, train, and deploy machine learning models", "color": "#E7157B"},
            {"name": "Comprehend", "description": "Natural language processing (NLP)", "color": "#FF9900"},
            {"name": "Rekognition", "description": "Image and video analysis", "color": "#1166BB"},
            {"name": "Polly", "description": "Turn text into lifelike speech", "color": "#7AA116"},
            {"name": "Transcribe", "description": "Convert speech to text", "color": "#E7157B"},
            {"name": "Lex", "description": "Build conversational interfaces", "color": "#FF9900"},
            {"name": "Textract", "description": "Extract text and data from documents", "color": "#1166BB"},
            {"name": "Forecast", "description": "Time-series forecasting service", "color": "#7AA116"},
            {"name": "Kendra", "description": "Enterprise search service", "color": "#E7157B"},
            {"name": "Personalize", "description": "Real-time personalization and recommendation", "color": "#FF9900"}
        ]
        
        col1, col2 = st.columns(2)
        for i, service in enumerate(aiml_services):
            with col1 if i % 2 == 0 else col2:
                st.markdown(f"""
                <div style='background-color: {service['color']}22; border-left: 5px solid {service['color']}; padding: 10px; border-radius: 5px; margin-bottom: 10px;'>
                    <h4 style='color: {service['color']};'>{service['name']}</h4>
                    <p style='color: #ffffff;'>{service['description']}</p>
                </div>
                """, unsafe_allow_html=True)
    
    # Integration Services
    with tabs[7]:
        st.markdown("""
        <div style='background-color: #1e2129; padding: 15px; border-radius: 8px; margin-bottom: 20px;'>
            <h3 style='color: #FF9900;'>🔄 Integration Services</h3>
            <p style='color: #ffffff;'>AWS integration services help you connect applications and services.</p>
        </div>
        """, unsafe_allow_html=True)
        
        integration_services = [
            {"name": "SQS (Simple Queue Service)", "description": "Fully managed message queuing service", "color": "#E7157B"},
            {"name": "SNS (Simple Notification Service)", "description": "Pub/sub messaging for microservices and serverless applications", "color": "#FF9900"},
            {"name": "EventBridge", "description": "Serverless event bus for SaaS apps and AWS services", "color": "#1166BB"},
            {"name": "Step Functions", "description": "Coordinate distributed applications", "color": "#7AA116"},
            {"name": "AppFlow", "description": "Integrate apps and automate data flows", "color": "#E7157B"},
            {"name": "MQ", "description": "Managed message broker service", "color": "#FF9900"},
            {"name": "AppSync", "description": "Power your apps with real-time and offline data", "color": "#1166BB"},
            {"name": "API Gateway", "description": "Create, publish, and manage APIs", "color": "#7AA116"},
            {"name": "SWF (Simple Workflow Service)", "description": "Build, run, and scale background jobs", "color": "#E7157B"},
            {"name": "Managed Blockchain", "description": "Create and manage blockchain networks", "color": "#FF9900"}
        ]
        
        col1, col2 = st.columns(2)
        for i, service in enumerate(integration_services):
            with col1 if i % 2 == 0 else col2:
                st.markdown(f"""
                <div style='background-color: {service['color']}22; border-left: 5px solid {service['color']}; padding: 10px; border-radius: 5px; margin-bottom: 10px;'>
                    <h4 style='color: {service['color']};'>{service['name']}</h4>
                    <p style='color: #ffffff;'>{service['description']}</p>
                </div>
                """, unsafe_allow_html=True)
    
    # Management Services
    with tabs[8]:
        st.markdown("""
        <div style='background-color: #1e2129; padding: 15px; border-radius: 8px; margin-bottom: 20px;'>
            <h3 style='color: #FF9900;'>⚙️ Management Services</h3>
            <p style='color: #ffffff;'>AWS management services help you manage and govern your AWS resources and accounts.</p>
        </div>
        """, unsafe_allow_html=True)
        
        management_services = [
            {"name": "CloudWatch", "description": "Monitor resources and applications", "color": "#E7157B"},
            {"name": "CloudTrail", "description": "Track user activity and API usage", "color": "#FF9900"},
            {"name": "CloudFormation", "description": "Create and manage resources with templates", "color": "#1166BB"},
            {"name": "Config", "description": "Track resource inventory and changes", "color": "#7AA116"},
            {"name": "Systems Manager", "description": "Operational insights and actions", "color": "#E7157B"},
            {"name": "Control Tower", "description": "Set up and govern a secure, multi-account environment", "color": "#FF9900"},
            {"name": "License Manager", "description": "Track, manage, and control licenses", "color": "#1166BB"},
            {"name": "Organizations", "description": "Policy-based management for multiple AWS accounts", "color": "#7AA116"},
            {"name": "Trusted Advisor", "description": "Optimize performance and security", "color": "#E7157B"},
            {"name": "Well-Architected Tool", "description": "Review and improve your workloads", "color": "#FF9900"}
        ]
        
        col1, col2 = st.columns(2)
        for i, service in enumerate(management_services):
            with col1 if i % 2 == 0 else col2:
                st.markdown(f"""
                <div style='background-color: {service['color']}22; border-left: 5px solid {service['color']}; padding: 10px; border-radius: 5px; margin-bottom: 10px;'>
                    <h4 style='color: {service['color']};'>{service['name']}</h4>
                    <p style='color: #ffffff;'>{service['description']}</p>
                </div>
                """, unsafe_allow_html=True)
    
    # Developer Tools
    with tabs[9]:
        st.markdown("""
        <div style='background-color: #1e2129; padding: 15px; border-radius: 8px; margin-bottom: 20px;'>
            <h3 style='color: #FF9900;'>🛠️ Developer Tools</h3>
            <p style='color: #ffffff;'>AWS developer tools help you develop, test, and deploy your applications.</p>
        </div>
        """, unsafe_allow_html=True)
        
        developer_services = [
            {"name": "CodeCommit", "description": "Host secure and scalable Git repositories", "color": "#E7157B"},
            {"name": "CodeBuild", "description": "Build and test code", "color": "#FF9900"},
            {"name": "CodeDeploy", "description": "Automate code deployments", "color": "#1166BB"},
            {"name": "CodePipeline", "description": "Release software using continuous delivery", "color": "#7AA116"},
            {"name": "Cloud9", "description": "Cloud-based IDE", "color": "#E7157B"},
            {"name": "X-Ray", "description": "Analyze and debug applications", "color": "#FF9900"},
            {"name": "CodeStar", "description": "Develop, build, and deploy applications", "color": "#1166BB"},
            {"name": "Amplify", "description": "Build full-stack web and mobile apps", "color": "#7AA116"},
            {"name": "CodeArtifact", "description": "Secure, scalable, and cost-effective artifact management", "color": "#E7157B"},
            {"name": "CodeGuru", "description": "Intelligent recommendations for your code", "color": "#FF9900"}
        ]
        
        col1, col2 = st.columns(2)
        for i, service in enumerate(developer_services):
            with col1 if i % 2 == 0 else col2:
                st.markdown(f"""
                <div style='background-color: {service['color']}22; border-left: 5px solid {service['color']}; padding: 10px; border-radius: 5px; margin-bottom: 10px;'>
                    <h4 style='color: {service['color']};'>{service['name']}</h4>
                    <p style='color: #ffffff;'>{service['description']}</p>
                </div>
                """, unsafe_allow_html=True)
    
    # AWS Service Count Summary
    st.markdown("""
    <div style='background-color: #232F3E; padding: 15px; border-radius: 8px; margin-top: 30px;'>
        <h3 style='color: #FF9900; text-align: center;'>AWS Service Count</h3>
        <p style='color: #ffffff; text-align: center; font-size: 18px;'>This explorer showcases 100 of the most commonly used AWS services across 10 categories.</p>
        <p style='color: #ffffff; text-align: center;'>AWS offers over 200 services in total, continuously expanding to meet evolving cloud computing needs.</p>
    </div>
    """, unsafe_allow_html=True)
    # AWS Resources Section
    st.markdown("""
    <div style='background-color: #1e2129; padding: 15px; border-radius: 8px; margin-top: 20px;'>
        <h3 style='color: #FF9900;'>Additional AWS Resources</h3>
        <ul style='color: #ffffff;'>
            <li><a href='https://aws.amazon.com/documentation/' style='color: #FF9900;'>AWS Documentation</a> - Comprehensive guides and API references</li>
            <li><a href='https://aws.amazon.com/training/' style='color: #FF9900;'>AWS Training and Certification</a> - Build and validate your cloud skills</li>
            <li><a href='https://aws.amazon.com/architecture/' style='color: #FF9900;'>AWS Architecture Center</a> - Reference architectures and best practices</li>
            <li><a href='https://aws.amazon.com/blogs/' style='color: #FF9900;'>AWS Blog</a> - Latest news, product announcements, and how-to posts</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)==