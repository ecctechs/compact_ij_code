import socket
import sys

#FW = Change Program
#FS = Change Data in the Block in Inkjet ',1' (Comma one) means the first block

#First FW
#Then FS, FS, . . . (Maximum = n times)


class SocketClient:

    def __init__(self, ip_address, port):
        # Create a TCP/IP socket
        self.sock = ''
        self.prog_num = ''
        self.size_conversion_dict = {
        "1" : "0",
        "2" : "1",
        "3" : "17",
        "4" : "3",
        "5" : "18",
        "6" : "20",
        "7" : "5",
        "8" : "6",
        "9" : "7",
        "10" : "8",
        "11" : "9",
        "12" : "10",
        "13" : "11",
        }

        try:
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        except socket.error:
            print('Failed to create socket')
            sys.exit()

        # Connect the socket to the port where the server is listening
        server_address = (ip_address, port)

        print('# Getting remote IP address') 
        try:
            socket.gethostbyname(server_address[0])
        except socket.gaierror:
            print('Hostname could not be resolved. Exiting')
            sys.exit()
        self.sock.settimeout(0.1)
        self.sock.connect(server_address)

    def send_change_prog(self, prog_num):
        self.prog_num = prog_num
        try:
            messages = []
            if prog_num != '':
                messages.append(('FW,'+prog_num+'\r').encode())
            for msg in messages:
                self.sock.sendall(msg)
                data = self.sock.recv(16)
                print(data)
        except Exception as e:
            print(e)

    def send_suspend(self, ip):
        try:
            messages = []
            messages.append(('SR'+'\r').encode())
            for msg in messages:
                self.sock.sendall(msg)
                data = self.sock.recv(16)
                print(data)
        except Exception as e:
            print(e)

    def send_resume(self, ip):
        try:
            messages = []
            messages.append(('SQ'+'\r').encode())
            for msg in messages:
                self.sock.sendall(msg)
                data = self.sock.recv(16)
                print(data)
        except Exception as e:
            print(e)
            return False
        return True

    def send_text(self, text, x, y, size, scale, block_number):
        try:
            messages = list()
            messages.append(('FS,'+self.prog_num+','+block_number+',0,'+text+'\r').encode())
            messages.append(('F1,'+self.prog_num+','+block_number+','+ scale  +','+self.size_conversion_dict[size]+','+x+','+y+',1,1,1,0,00,0'+'\r').encode())
            # Send data
            # Ex Block 1 2 3

            for msg in messages:
                self.sock.sendall(msg)
                data = self.sock.recv(16)
                print(data)
        except Exception as e:
            print(e)

    def send(self, prog_num, block1, block2, block3,):
        try:
            messages = []
            if prog_num != '':
                messages.append(('FW,'+prog_num+'\r').encode())
            if block1 != '':
                messages.append(('FS,'+prog_num+',1,0,'+block1+'\r').encode())
            if block2 != '':
                messages.append(('FS,'+prog_num+',2,0,'+block2+'\r').encode())
            if block3 != '':
                messages.append(('FS,'+prog_num+',3,0,'+block3+'\r').encode())
            # Send data
            # Ex Block 1 2 3

            for msg in messages:
                self.sock.sendall(msg)
                data = self.sock.recv(16)
                print(data)
        except Exception as e:
            print(e)

    def close(self):
        self.sock.close()


 