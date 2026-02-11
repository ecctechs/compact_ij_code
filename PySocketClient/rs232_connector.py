import serial
import unicodedata
class RS232Connector:

    def __init__(self, port):
        self.port = port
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


    def send_data(self, messages): 
        with serial.serial_for_url(self.port) as s:
            s.timeout = 2
            for msg in messages:
                s.write(msg)
                data = s.read_until(expected=b'\r')
                print(data)
                if data == '':
                    return False # connection problem
        return True # no connection problem

    def send_change_prog(self, prog_num):
        self.prog_num = prog_num
        messages = []
        if prog_num != '':
            messages.append(('FW,'+prog_num+'\r').encode())
        result = self.send_data(messages)
        print(messages)
        return result 
        # return True

    def send_suspend(self):
        messages = []
        messages.append(('SR'+'\r').encode())
        result = self.send_data(messages)
        print(messages)
        return result
        # return True

    def send_resume(self):
        messages = []
        messages.append(('SQ'+'\r').encode())
        result = self.send_data(messages)
        print(messages)
        return result
        # return True

    def send_text(self, text, x, y, size, scale, block_number):
        messages = list()
        messages.append(('FS,'+self.prog_num+','+block_number+',0,'+text+'\r').encode())
        messages.append(('F1,'+self.prog_num+','+block_number+','+ scale  +','+self.size_conversion_dict[size]+','+x+','+y+',1,1,1,0,00,0'+'\r').encode())
        # Send data
        # Ex Block 1 2 3

        print(messages)
        result = self.send_data(messages)
        return result
        # return True

    def send_config(self, prog_name, width, height, delay, direction):
        messages = list()
        prog_name_normalized = ''
        for ch in prog_name:
            prog_name_normalized += unicodedata.normalize('NFKD', ch)
        messages.append(('FM,'+self.prog_num+',0,' + prog_name_normalized + ',0,' + direction + ',0,0,01,20,500,'+
                        delay+',300,1000,'+height+','+width + ',15,0,0,6' + '\r').encode())
        result = self.send_data(messages)
        # print(messages)
        return result
        # return True

    def send(self, prog_num, block1, block2, block3,):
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

        result = self.send_data(messages)
        return result
