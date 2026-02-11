import pandas as pd
import re
import datetime
from socket_client import SocketClient
from rs232_connector import RS232Connector
from tkinter.messagebox import showinfo
import time

def is_int(s):
    try: 
        int(s)
        return True
    except ValueError:
        return False

def is_float(s):
    try: 
        float(s)
        return True
    except ValueError:
        return False

def check_suspend(data):
    suspend = False
    try:
        if data == '':
            return True, -1
        prog_num = int(data)
        if prog_num <= 0 or prog_num > 500:
            suspend = True, -1
    except ValueError:
        suspend = True, -1
    if not suspend:
        return False, prog_num
    else:
        return True, -1


def process_csv(path, barcode_value, attempt):
    xls = pd.read_excel(path, index_col=None)
    target = -1
    try:
        for i in range(1, len(xls[xls.columns[0]])):
            erp = xls.iloc[i][0]
            print(erp)
            if not pd.isnull(erp) and str(erp) == barcode_value:
                target = i
                break
    except KeyError:
        print('End of file')
    blocks_1 = []
    blocks_2 = []
    print('Target :', target)
    xls = pd.read_excel(path, index_col=0)
    if target != -1:

        # TODO add back the clients
        # sc = SocketClient('192.168.0.100', 9004)
        # sc2 = SocketClient('192.168.2.100', 9004)
        
        # rs1 = RS232Connector('COM1')
        # rs2 = RS232Connector('COM2')
         
        prog_num_one = xls.iloc[target][11]
        prog_num_two = xls.iloc[target][53]
        config_1 = xls.iloc[target][37:43]
        config_2 = xls.iloc[target][79:85]
        speed = xls.iloc[target][85:88]
        type_1 = xls.iloc[target][88]
        type_2 = xls.iloc[target][89]
        prog_name_one = xls.iloc[target][2]
        prog_name_two = xls.iloc[target][44]
        if pd.isnull(prog_name_two):
            prog_name_two = ''
        if pd.isnull(prog_name_one):
            prog_name_one = ''
        print('PROG')
        print(prog_name_one, prog_name_two)

        for c in range(len(config_1)):
            if pd.isnull(config_1[c]):
                config_1[c] = ''
            if pd.isnull(config_2[c]):
                config_2[c] = ''
        
        for s in range(len(speed)):
            if pd.isnull(speed[s]):
                speed[s] = ''
        
        if pd.isnull(type_1):
            type_1 = ''
        if pd.isnull(type_2):
            type_2 = ''

        # print(xls.iloc[i][50:65])
        if pd.isnull(prog_num_one):
            # sc.send_suspend('')
            # rs1.send_suspend()
            print('Suspend 1')
            for i in range(0,5):
                blocks_1.append(['', '', '', '', '', ''])
            for i in range(len(config_1)):
                config_1[i] = ''
            type_1 = ' '
            prog_num_one = ''
        else:
            print('Resume 1')
            # rs1.send_resume('')
            # rs1.send_resume()
            # rs1.send_change_prog(str(int(prog_num_one)))
            print('change prog num 1: {}'.format(int(prog_num_one)))
            for i in range(0, 5):
                print('Send Change')
                prog_blocks = xls.iloc[target, 12 + (i * 5):17 + (i * 5)]
                
                if not pd.isnull(prog_blocks[0]) and  not pd.isnull(prog_blocks[1]) and not pd.isnull(prog_blocks[2])\
                        and not pd.isnull(prog_blocks[3]) and not pd.isnull(prog_blocks[4]):
                    print('send {} {} {} {} {}'.format(prog_blocks[0], prog_blocks[1], prog_blocks[2], prog_blocks[3],
                                                       prog_blocks[4]))
                    # rs1.send_text(str(prog_blocks[0]), str(prog_blocks[1]), str(prog_blocks[2]),
                                #  str(prog_blocks[3]), str(prog_blocks[4]), str(i+6))
                    # confirm blank space later
                    blocks_1.append(prog_blocks)
                else:
                    blocks_1.append(['', '', '', '', '', ''])

        if pd.isnull(prog_num_two):
            # rs2.send_suspend('')
            # rs2.send_suspend()
            print('Suspend 2')
            for i in range(0,5):
                blocks_2.append(['', '', '', '', '', ''])
            for i in range(len(config_2)):
                config_2[i] = ''
            type_2 = ' '
            prog_num_two = ''
        else:
            print('Resume 2')
            # rs2.send_resume('')
            # rs2.send_resume()
            # rs2.send_change_prog(str(int(prog_num_two)))
            print('change prog num2 {}'.format(int(prog_num_two)))
            for i in range(0, 5):
                print('Send Change')
                prog_blocks = xls.iloc[target, 54 + (i * 5):59 + (i * 5)]
                # prog_blocks = row[3 + (i * 5):8 + (i * 5)]
                if not pd.isnull(prog_blocks[0]) and not pd.isnull(prog_blocks[1]) and not pd.isnull(prog_blocks[2]) \
                        and not pd.isnull(prog_blocks[3]) and not pd.isnull(prog_blocks[4]):
                    print('send {} {} {} {} {}'.format(prog_blocks[0], prog_blocks[1], prog_blocks[2], prog_blocks[3],
                                                       prog_blocks[4]))
                    # TODO str(i+6) is the block number
                    # rs2.send_text(str(prog_blocks[0]), str(prog_blocks[1]), str(prog_blocks[2]),
                                #  str(prog_blocks[3]), str(prog_blocks[4]), str(i + 6))
                    blocks_2.append(prog_blocks)
                else:
                    blocks_2.append(['', '', '', '', '', ''])
        # print(prog_num_one, prog_num_two)
        return prog_name_one, prog_name_two, prog_num_one, prog_num_two, blocks_1, blocks_2, config_1, config_2, speed, type_1, type_2
    else:
        print('Not found')
        return None, None, None, None, None, None, None, None, None, None, None


def send_to_devices(prog_n1, prog_n2, prog_1, prog_2, 
                    blocks_1, blocks_2, config_1, config_2, 
                    speeds, canvas_1, text_1, canvas_2, text_2, device_status):

    # TODO add back the clients
    # sc = SocketClient('192.168.0.100', 9004)
    # sc2 = SocketClient('192.168.2.100', 9004)
    
    rs1 = RS232Connector('COM1')
    rs2 = RS232Connector('COM2')
    prog_num_one = prog_1['text']
    prog_num_two = prog_2['text']

    # speed = speeds
    # print(prog_num_one['text'], prog_num_two['text'])
    # print(speed)

    print(blocks_1[0][0][1].get())

    # s1 = speed[0].get()
    # s2 = speed[1].get()
    # s3 = speed[2].get()

    # print(s1, s2, s3)
    has_error = False
    if prog_num_one is None or str(prog_num_one).replace(' ', '') == '':
        # sc.send_suspend('')
        if device_status[0]['highlightbackground'] != '#d61a1a':
            rs1.send_suspend()
            print('Suspend 1')
    else:
        print('Resume 1')
        error_stack = []
        if device_status[0]['highlightbackground'] == '#d61a1a':
            has_error = True
            error_stack.append(["Inkjet 1 (Left) Error", "No connection."])
        width_1 = config_1[1].get().replace(' ', '')
        height_1 = config_1[2].get().replace(' ', '')
        trigger_delay_1 = config_1[0].get().replace(' ', '')
        if width_1 != '' and height_1 != '' and trigger_delay_1 != '':
            if is_int(str(width_1)) and is_int(str(height_1)) and is_float(str(trigger_delay_1)) \
                and (float(trigger_delay_1) * 10 - int(float(trigger_delay_1) * 10)) < 0.000001:
                if not 10 <= int(width_1) <= 500:
                    has_error = True
                    error_stack.append(["Inkjet 1 (Left) Config Error", "Width must be in range [10, 500]"])
                if not 50 <= int(height_1) <= 200:
                    has_error = True
                    error_stack.append(["Inkjet 1 (Left) Config Error", "Height must be in range [50, 200]"])
                if not 10 <= int(float(trigger_delay_1) * 10) <= 99999:
                    has_error = True
                    print('Trig: ', str(trigger_delay_1*10))
                    error_stack.append(["Inkjet 1 (Left) Config Error", "Trigger Delay must be in range [1, 9999]"])
            else:
                has_error = True
                print(float(trigger_delay_1) * 10 - int(float(trigger_delay_1)) * 10)
                error_stack.append(["Inkjet 1 (Left) Config Error", "Width, Height & Delay must be Integers."])
        else:
            has_error = True
            error_stack.append(["Inkjet 1 (Left) Config Error", "Width, Height & Delay not complete"])

        for i in range(0,5):
            block_1 = blocks_1[i][0][1].get().replace(' ','')
            x_1 = blocks_1[i][1][1].get().replace(' ','')
            y_1 = blocks_1[i][2][1].get().replace(' ','')
            size_1 = blocks_1[i][3][1].get().replace(' ','')
            scale_1 = blocks_1[i][4][1].get().replace(' ','')

            if [block_1, x_1, y_1, size_1, scale_1] == ['', '', '', '', '']:
                pass
            elif block_1 != '' and x_1 != '' and y_1 != '' and size_1 != '' and scale_1 != '':
                if is_int(str(x_1)) and is_int(str(y_1)) and is_int(str(size_1)) and is_int(str(scale_1)):
                    
                    if not 0 <= int(x_1) <= 4095:
                        has_error = True
                        error_stack.append(["Inkjet1 Block {} Error".format(i+1), "X must be in range [0 to 4095]"])
                    if not 0 <= int(y_1) <= 31:
                        has_error = True
                        error_stack.append(["Inkjet1 Block {} Error".format(i+1), "Y must be in range [0 to 31]"])
                    if not 0 <= int(size_1) <= 22:
                        has_error = True
                        error_stack.append(["Inkjet1 Block {} Error".format(i+1), "Size must be in range [0 to 22]"])
                    if not 1 <= int(scale_1) <= 10:
                        has_error = True
                        error_stack.append(["Inkjet1 Block {} Error".format(i+1), "Scale must be in range [1 to 10]"])
                else:
                    has_error = True
                    error_stack.append(["Inkjet1 Block {} Error".format(i+1), "X Y Size Scale must be Integers."])
            else:
                has_error = True
                error_stack.append(["Inkjet1 Block {} Error".format(i+1), "Input not complete"])

        angle1 = canvas_1.itemcget(text_1, 'angle')
        direction = '0'
        if angle1 == '180.0':
            direction = '3'

        print(has_error)
        if has_error:
            showinfo(error_stack[0][0], error_stack[0][1])
        else:
            rs1.send_resume()
            rs1.send_change_prog(str(prog_num_one))
            for i in range(0,5):
                block_1 = blocks_1[i][0][1].get().replace(' ','')
                x_1 = blocks_1[i][1][1].get().replace(' ','')
                y_1 = blocks_1[i][2][1].get().replace(' ','')
                size_1 = blocks_1[i][3][1].get().replace(' ','')
                scale_1 = blocks_1[i][4][1].get().replace(' ','')

                if [block_1, x_1, y_1, size_1, scale_1] == ['', '', '', '', '']:
                    time.sleep(0.03)
                    rs1.send_text('', '0', '0', '1', '1', str(i+6))
                else:
                    time.sleep(0.03)
                    rs1.send_text(block_1, x_1, y_1, size_1, scale_1, str(i+6))
            rs1.send_config(prog_n1.get(), width_1, height_1, str(int(float(trigger_delay_1) * 10)), direction)
    
    if not has_error:
        if prog_num_two is None or str(prog_num_two).replace(' ', '') == '':
            # sc.send_suspend('')
            if device_status[1]['highlightbackground'] != '#d61a1a':
                rs2.send_suspend()
                print('Suspend 2')
        else:
            print('Resume 2')
            has_error = False
            error_stack = []
            if device_status[1]['highlightbackground'] == '#d61a1a':
                has_error = True
                error_stack.append(["Inkjet 2 (Right) Error", "No connection."])
            width_2 = config_2[1].get().replace(' ', '')
            height_2 = config_2[2].get().replace(' ', '')
            trigger_delay_2 = config_2[0].get().replace(' ', '')
            if width_2 != '' and height_2 != '' and trigger_delay_2 != '':
                if is_int(str(width_2)) and is_int(str(height_2)) and is_float(str(trigger_delay_2)) \
                    and (float(trigger_delay_2) * 10 - int(float(trigger_delay_2) * 10)) < 0.000001:
                    if not 10 <= int(width_2) <= 500:
                        has_error = True
                        error_stack.append(["Inkjet 2 (Right) Config Error", "Width must be in range [10, 500]"])
                    if not 50 <= int(height_2) <= 200:
                        has_error = True
                        error_stack.append(["Inkjet 2 (Right) Config Error", "Height must be in range [50, 200]"])
                    if not 10 <= int(float(trigger_delay_2) * 10) <= 99999:
                        has_error = True
                        print('Trig: ', str(trigger_delay_2*10))
                        error_stack.append(["Inkjet 2 (Right) Config Error", "Trigger Delay must be in range [1, 9999]"])
                else:
                    has_error = True
                    print(float(trigger_delay_2) * 10 - int(float(trigger_delay_2)) * 10)
                    error_stack.append(["Inkjet 2 (Right) Config Error", "Width, Height & Delay must be Integers."])
            else:
                has_error = True
                error_stack.append(["Inkjet 2 (Right) Config Error", "Width, Height & Delay not complete"])

            for i in range(0,5):
                block_2 = blocks_2[i][0][1].get().replace(' ','')
                x_2 = blocks_2[i][1][1].get().replace(' ','')
                y_2 = blocks_2[i][2][1].get().replace(' ','')
                size_2 = blocks_2[i][3][1].get().replace(' ','')
                scale_2 = blocks_2[i][4][1].get().replace(' ','')

                if [block_2, x_2, y_2, size_2, scale_2] == ['', '', '', '', '']:
                    pass
                elif block_2 != '' and x_2 != '' and y_2 != '' and size_2 != '' and scale_2 != '':
                    if is_int(str(x_2)) and is_int(str(y_2)) and is_int(str(size_2)) and is_int(str(scale_2)):
                        if not 0 <= int(x_2) <= 4095:
                            has_error = True
                            error_stack.append(["Inkjet 2 Block {} Error".format(i+1), "X must be in range [0 to 4095]"])
                        if not 0 <= int(y_2) <= 31:
                            has_error = True
                            error_stack.append(["Inkjet 2 Block {} Error".format(i+1), "Y must be in range [0 to 31]"])
                        if not 0 <= int(size_2) <= 22:
                            has_error = True
                            error_stack.append(["Inkjet 2 Block {} Error".format(i+1), "Size must be in range [0 to 22]"])
                        if not 1 <= int(scale_2) <= 10:
                            has_error = True
                            error_stack.append(["Inkjet 2 Block {} Error".format(i+1), "Scale must be in range [1 to 10]"])
                    else:
                        has_error = True
                        error_stack.append(["Inkjet 2 Block {} Error".format(i+1), "X Y Size Scale must be Integers."])
                else:
                    has_error = True
                    error_stack.append(["Inkjet 2 Block {} Error".format(i+1), "Input not complete"])

            angle2 = canvas_2.itemcget(text_2, 'angle')
            direction = '0'
            if angle2 == '180.0':
                direction = '3'

            print(has_error)
            if has_error:
                showinfo(error_stack[0][0], error_stack[0][1])
            else:
                rs2.send_resume()
                rs2.send_change_prog(str(prog_num_two))
                for i in range(0,5):
                    block_2 = blocks_2[i][0][1].get().replace(' ','')
                    x_2 = blocks_2[i][1][1].get().replace(' ','')
                    y_2 = blocks_2[i][2][1].get().replace(' ','')
                    size_2 = blocks_2[i][3][1].get().replace(' ','')
                    scale_2 = blocks_2[i][4][1].get().replace(' ','')

                    if [block_2, x_2, y_2, size_2, scale_2] == ['', '', '', '', '']:
                        time.sleep(0.03)
                        rs2.send_text('', '0', '0', '1', '1', str(i+6))
                    else:
                        time.sleep(0.03)
                        rs2.send_text(block_2, x_2, y_2, size_2, scale_2, str(i+6))
                rs2.send_config(prog_n2.get(), width_2, height_2, str(int(float(trigger_delay_2) * 10)), direction)
        
    #     print('change prog num 1: {}'.format(int(prog_num_one)))
    #     for i in range(0, 5):
    #         print('Send Change')
    #         prog_blocks = xls.iloc[target, 12 + (i * 5):17 + (i * 5)]
            
    #         if not pd.isnull(prog_blocks[0]) and  not pd.isnull(prog_blocks[1]) and not pd.isnull(prog_blocks[2])\
    #                 and not pd.isnull(prog_blocks[3]) and not pd.isnull(prog_blocks[4]):
    #             print('send {} {} {} {} {}'.format(prog_blocks[0], prog_blocks[1], prog_blocks[2], prog_blocks[3],
    #                                                 prog_blocks[4]))
    #             # rs1.send_text(str(prog_blocks[0]), str(prog_blocks[1]), str(prog_blocks[2]),
    #                         #  str(prog_blocks[3]), str(prog_blocks[4]), str(i+6))
    #             # confirm blank space later
    #             blocks_1.append(prog_blocks)
    #         else:
    #             blocks_1.append(['', '', '', '', '', ''])

    # if prog_num_two is None or str(prog_num_two).replace(' ', '') == '':
        # angle2 = canvas_2.itemcget(text_2, 'angle')
    #     # rs2.send_suspend('')
    #     # rs2.send_suspend()
        # print('Suspend 2')
    #     for i in range(0,5):
    #         blocks_2.append(['', '', '', '', '', ''])
    #     for i in range(len(config_2)):
    #         config_2[i] = ''
    #     type_2 = ' '
        # prog_num_two = ''
    # else:
        # print('Resume 2')
    #     # rs2.send_resume('')
    #     # rs2.send_resume()
    #     # rs2.send_change_prog(str(int(prog_num_two)))
    #     print('change prog num2 {}'.format(int(prog_num_two)))
    #     for i in range(0, 5):
    #         print('Send Change')
    #         prog_blocks = xls.iloc[target, 54 + (i * 5):59 + (i * 5)]
    #         # prog_blocks = row[3 + (i * 5):8 + (i * 5)]
    #         if not pd.isnull(prog_blocks[0]) and not pd.isnull(prog_blocks[1]) and not pd.isnull(prog_blocks[2]) \
    #                 and not pd.isnull(prog_blocks[3]) and not pd.isnull(prog_blocks[4]):
    #             print('send {} {} {} {} {}'.format(prog_blocks[0], prog_blocks[1], prog_blocks[2], prog_blocks[3],
    #                                                 prog_blocks[4]))
    #             # TODO str(i+6) is the block number
    #             # rs2.send_text(str(prog_blocks[0]), str(prog_blocks[1]), str(prog_blocks[2]),
    #                         #  str(prog_blocks[3]), str(prog_blocks[4]), str(i + 6))
    #             blocks_2.append(prog_blocks)
    #         else:
    #             blocks_2.append(['', '', '', '', '', ''])
    # # print(prog_num_one, prog_num_two)
    # return prog_num_one, prog_num_two, blocks_1, blocks_2, config_1, config_2, speed, type_1, type_2


def format(string, attempt):
    now = datetime.datetime.now()
    year = now.year
    month = now.month
    day = now.day
    output = string.replace('{yyyy}', str(year)).replace('{mm}', str(month)).replace('{dd}', str(day))
    format_match = re.findall(r'\{(s\-\d+)\}', output)
    if len(format_match) > 0:
        print(format_match)
        ret_val = output.replace('{'+ format_match[0] + '}', str(int(format_match[0].split('-')[1]) + attempt))
        print(ret_val)
        return ret_val
    return output

def main():
    pass
    #extractor.process_csv('pattern.csv')

if __name__ == "__main__":
    main()