import os # To interact with the operating system such as command ping
import socket # To create network connections (needed for DNS server)
import threading # Allows to run tasks in background
import subprocess # Allows to run shell commands (e.g. nmcli)
import time # Handles delays by providing an interval
from flask import Flask, request, redirect, render_template # Necessary components from Flask library to run hotspot server

portal_ip = '10.42.0.1' # Static IP for Pi use when hotspot is on
hotspot_name = 'Smart Plant Feeder' # Name of hotspot

app = Flask(__name__) # Starts the Flask application

def check_internet():
    response = os.system('ping -c 1 8.8.8.8 > /dev/null 2>&1') # Sends command to Google's DNS servers to check for internet
    # Keeps console clean by preventing logs
    if response == 0: # 0 means successful, non-zero means failure)
        return True
    else:
        return False

def start_hotspot():
    print('No internet, starting hotspot...')
    subprocess.run('nmcli con delete "' + hotspot_name + '"', shell=True)
    # Deletes any duplicates in order to prevent confusion
    subprocess.run('nmcli con add type wifi ifname wlan0 con-name "' + hotspot_name + '" autoconnect yes ssid "' + hotspot_name + '"', shell=True)
    # Use nmcli to add new Wi-Fi connection profile with hotspot SSID
    subprocess.run('nmcli con modify "' + hotspot_name + '" 802-11-wireless.mode ap 802-11-wireless.band bg ipv4.method shared', shell=True)
    # Set the connection profile to be in the 2.4 GHz band
    subprocess.run('nmcli con up "' + hotspot_name + '"', shell=True)
    # Turn on the connection

def get_networks():
    try:
        output = subprocess.check_output('nmcli -t -f SSID dev wifi', shell=True)
        # List Wi-Fi networks, -t = clean output, -f = SSID only
        output_str = output.decode('utf-8') # Decode bytes into string
        networks = output_str.split('\n') # Split string into list
        clean_list = []
        for net in networks: # Clean outputs, remove duplicates & SSID
            if net != '' and net != hotspot_name:
                if net not in clean_list:
                    clean_list.append(net)

        return clean_list
    except Exception as e:
        print('Error scanning networks: ' + str(e))
        return []

def connect_to_wifi(ssid, password):
    print('Connecting to', ssid + '...')
    subprocess.run('nmcli con delete "' + hotspot_name + '"', shell=True)
    cmd = 'nmcli dev wifi connect "' + ssid + '" password "' + password + '"'
    # Construct command to connect new Wi-Fi using the given SSID
    result = subprocess.run(cmd, shell=True)
    # Execute the terminal command
    if result.returncode == 0:
        print('Successfully connected to ' + ssid)
    else:
        print('Connection failed. Reverting to hotspot.')
        start_hotspot()

def build_dns_response(data):
    packet = b''
    packet += data[:2] + b'\x81\x80'
    packet += data[4:6] + data[4:6] + b'\x00\x00\x00\x00'
    packet += data[12:]
    packet += b'\xc0\x0c'
    packet += b'\x00\x01\x00\x01\x00\x00\x00\x3c\x00\x04'
    ip_parts = portal_ip.split('.')
    packet += bytes([int(x) for x in ip_parts])
    return packet

def run_dns_server():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind(('0.0.0.0', 53))
    print('DNS Server running on port 53...')
    while True:
        try:
            data, addr = sock.recvfrom(512)
            response = build_dns_response(data)
            sock.sendto(response, addr)
        except Exception as e:
            print('DNS Error: ' + str(e))

@app.route('/', methods=['GET'])
def home(): # Send list of Wi-Fis, return and render HTML template
    wifi_list = get_networks()
    return render_template('login.html', ssids=wifi_list)

@app.route('/connect', methods=['POST']) # Handle form submission
def handle_login(): # Extract information which user provides
    ssid = request.form['ssid']
    password = request.form['password']
    t = threading.Thread(target=connect_to_wifi, args=(ssid, password))
    t.start()
    return '<h1>Connecting...</h1><p>The device is switching networks. Please wait 30 seconds.</p>'

@app.route('/<path:path>')
def catch_all(path): # Prevents users from going any other site and redirects back to captive
    return redirect('http://' + portal_ip + '/', code=302)

if __name__ == '__main__':
    if check_internet() == True: # Check if internet is true
        print('Internet is connected. Running normal code...')
    else:
        start_hotspot() # Start hotspot due to lack of internet
        dns_thread = threading.Thread(target=run_dns_server) # Runs DNS server in background
        dns_thread.daemon = True
        dns_thread.start()
        print('Starting Web Portal on ' + portal_ip)
        app.run(host='0.0.0.0', port=80, debug=False) # Run teh FLask server on port 80
