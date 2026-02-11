import csv
from socket_client import SocketClient
class CSVExtractor:
    def __init__(self):
        pass

    def check_suspend(self, data):
        suspend = False
        try:
            if(data == ''):
                return True, -1
            prog_num = int(data)
            if prog_num <= 0 or prog_num > 500:
                suspend = True, -1
        except ValueError:
            suspend = True, -1
        if suspend == False:
            return False, prog_num
        else:
            return True, -1

    def process_csv(self, path, barcode_value):
        sc = SocketClient('192.168.0.100', 9004)
        with open(path) as csv_file:
            csv_reader = csv.reader(csv_file, delimiter=',')
            line_count = 0
            for row in csv_reader:
                #print(row)
                if line_count == 0:
                    print(f'Column names are {", ".join(row)}')
                    line_count += 1
                elif str(row[0]) == barcode_value.lstrip("0"):
                    line_count +=1
                    print(row[0])
                    suspend_one, prog_num_one = self.check_suspend(row[1])
                    suspend_two, prog_num_two = self.check_suspend(row[23])
                    print(suspend_one, prog_num_one)
                    #print(f'\t{row[0]} works in the {row[1]} department, and was born in {row[2]}.')
                    if suspend_one == True:
                        sc.send_suspend('')
                    else:
                        print('Send Change')
                        sc.send_resume('')
                        sc.send_change_prog(str(prog_num_one))
                        for i in range(0,5):    
                            print('Send Change')

                            prog_blocks = row[3+(i*4):7+(i*4)]
                            if prog_blocks[0] != '' and prog_blocks[1] != '' and prog_blocks[2] != '' and prog_blocks[3] != '':
                                sc.send_text(prog_blocks[0], prog_blocks[1], prog_blocks[2], prog_blocks[3], str(i+6))    
                    #if suspend_two == True:
                    #    sc.send_suspend('')
                    # else:
                    #     sc.send_change_prog(prog_num_two)
                    #     for i in range(0,5):    
                    #         prog_blocks = row[24+(i*4):28+(i*4)]
                    #         if prog_blocks[0] != '' and prog_blocks[1] != '' and prog_blocks[2] != '' and prog_blocks[3] != '':
                    #             sc.send_text(prog_blocks[0], prog_blocks[1], prog_blocks[2], prog_blocks[3], str(i+6))  
            print(f'Processed {line_count} lines.')

def main():
    extractor = CSVExtractor()
    #extractor.process_csv('pattern.csv')

if __name__ == "__main__":
    main()