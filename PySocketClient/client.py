from socket_client import SocketClient
from tkinter import Tk, Label, Button, Entry, filedialog, StringVar, Frame, Canvas, NW, OptionMenu, LabelFrame, Toplevel, PhotoImage
from tkinter.messagebox import showinfo
from csv_extractor import process_csv, send_to_devices
from miscellaneous import Number, LangDict
import plc_interface
import re
import subprocess
import os
import time
from socket_client import SocketClient
import serial

def call_keyboard(event):
    # p.terminate()
    # terminate_str = "taskkill  /im tabtip.exe"
    open_str = "C:\\PROGRA~1\\COMMON~1\\MICROS~1\\ink\\tabtip.exe"
    # pid = subprocess.Popen(open_str)
    # subprocess.check_output("Taskkill /PID %d /F" % pid)
    # os.popen(terminate_str).read()
    # os.popen(terminate_str).read()
    # os.popen(open_str).read()
    CREATE_NO_WINDOW = 0x08000000
    DETACHED_PROCESS = 0x00000008
    subprocess.call('taskkill /F /IM tabtip.exe', creationflags=DETACHED_PROCESS)
    subprocess.call('taskkill /F /IM tabtip.exe', creationflags=DETACHED_PROCESS)
    subprocess.call(open_str, creationflags=CREATE_NO_WINDOW)

device_check = []

lang_dict = LangDict()
lang_dict.construct_dict()
# Change lang
lang_change_controls = []

attempt = Number(0)
FONT = 'Pridi'
DISABLED = 'normal'

def browse_button(selected_file):
    # Allow user to select a directory and store it in global var
    # called folder_path
    filename = filedialog.askopenfilename()
    print(filename.split('/')[-1])
    if filename != '':
        folder_path.set(filename)
        selected_file['text'] = filename.split('/')[-1]
        lang_change_controls.remove(selected_file)
        try:
            delattr(lang_dict, 'No File Selected.')
        except AttributeError as e:
            pass
    # lang_dict['File Selected: ' + filename] = 'ไฟล์ที่เลือก: ' + filename
    print(folder_path)


def runRefresh(master):
        print("Checking")
        for i in range(len(device_check)):
            if i % 3 == 2:
                try:
                    sc = SocketClient('192.168.1.15', 502)
                    # print(device_check[i])
                    device_check[i].configure(highlightbackground='#1ad623')
                except Exception:
                    print('NOT FOUND')
                    device_check[i].configure(highlightbackground='#d61a1a')
            else:
                try:
                    print(len(device_check))
                    print(i)
                    with serial.serial_for_url('COM' + str(i+1)) as s:
                        s.timeout = 0.03
                        s.write(b'test\r')
                        x = s.read_until(expected=b'\r')
                        if x is None or x == b'':
                            device_check[i].configure(highlightbackground='#d61a1a')
                        else:
                            device_check[i].configure(highlightbackground='#1ad623')
                except Exception:
                    print('except')
                    device_check[i].configure(highlightbackground='#d61a1a')
        master.after(10000, lambda master= master: runRefresh(master))


def send_servo_plc(pos, post_act, delay, trig, offset):
    conn = plc_interface.establish_connection("192.168.1.12", 502, 1)
    # pos_int = int(pos.get())
    pos_act_int = int(post_act.get())
    delay_int = int(delay.get())
    # trig_int = int(trig.get())
    plc_interface.send_servo(conn, 0, pos_act_int, delay_int, 0, offset)


def send_speed_plc(s1, s2, s3, offset):
    conn = plc_interface.establish_connection("192.168.1.12", 502, 1)
    s1_int = int(s1.get())
    s2_int = int(s2.get())
    s3_int = int(s3.get())
    plc_interface.send_speed(conn, s1_int, s2_int, s3_int, offset)

def press_swap(swap_vars, c1, txt1, c2, txt2):
    progs_n = swap_vars[0]
    temp = progs_n[0].get()
    progs_n[0].set(progs_n[1].get())
    progs_n[1].set(temp)

    progs = swap_vars[1]
    temp = progs[0]['text']
    progs[0].configure(text=progs[1]['text'])
    progs[1].configure(text=temp)

    blocks = swap_vars[2]
    for i in range(0, 5):
        for j in range(0, 5):
            temp = blocks[0][i][j][1].get()
            blocks[0][i][j][1].set(blocks[1][i][j][1].get())
            blocks[1][i][j][1].set(temp)

    for conf in swap_vars[3:-1]:
        temp = conf[0].get()
        conf[0].set(conf[1].get())
        conf[1].set(temp)
    temp = swap_vars[-1][0]['text']
    swap_vars[-1][0]['text'] = swap_vars[-1][1]['text']
    swap_vars[-1][1]['text'] = temp 

    temp = c1.itemcget(txt1, 'angle')
    set_angle(c1, txt1, c2.itemcget(txt2, 'angle'))
    set_angle(c2, txt2, temp)

def flip(canvas, txt):
    angle = canvas.itemcget(txt, 'angle')
    print(angle)
    if str(angle) == '180.0':
        angle = 0
    else:
        angle = 180
    canvas.itemconfigure(txt, angle=angle)

def set_angle(canvas, txt, angle):
    canvas.itemconfigure(txt, angle=angle)

def process(blocks_1, blocks_2, config_1, config_2, speed, type_1, type_2, prog_1, prog_2, prog_n1, prog_n2, canvas_1, text_1, canvas_2, text_2, barcode_value, lot_value, attempt):
    path = folder_path.get()
    if path != 'None': #TODO show path selected
        print('Processing')
        print(barcode_value)
        op_prog_name_1, op_prog_name_2, op_prog_1, op_prog_2, op_blocks_1, op_blocks_2, op_config_1, op_config_2, \
        op_speed, op_type_1, op_type_2 = process_csv(path, barcode_value, attempt.value)
    # TODO dialog path if not specified
    attempt.value += 0 # may change

    # print(year.get())
    yy = chr(ord('A') + (int(lot_value[1:3]) - 15))
    mm = chr(ord('A') + int(lot_value[3:5]))
    dd = lot_value[5:7] 
    DDDD = '{}{}{}'.format(yy, mm, dd) + lot_value[7:]

    for b in range(0, 5):
        # print(op_blocks_1)
        for i in range(0, 5):
            if len(op_blocks_1) > 0:
                text = str(op_blocks_1[b][i]).replace('CCCC', lot_value)
                text = re.sub(r'DDDD', DDDD, text)
                blocks_1[b][i][1].set(text)
                
            if len(op_blocks_2) > 0:
                text = str(op_blocks_2[b][i]).replace('CCCC', lot_value)
                text = re.sub(r'DDDD', DDDD, text)
                blocks_2[b][i][1].set(text)
    
    prog_1.configure(text=op_prog_1)
    prog_2.configure(text=op_prog_2)

    prog_n1.set(op_prog_name_1)
    prog_n2.set(op_prog_name_2)

    print(prog_n1.get())
    print(prog_n2.get())

    for i in range(0, 3):
        config_1[i].set(op_config_1[i])
        config_2[i].set(op_config_2[i])
    
    for i in range(4, 6):
        config_1[i-1].set(op_config_1[i])
        config_2[i-1].set(op_config_2[i])

    angle = 0
    if str(op_config_1[3]) == '1':
        angle = 0
    elif str(op_config_1[3]) == '2':
        angle = 180

    set_angle(canvas_1, text_1, angle)

    angle = 0
    if op_config_2[3] == '1':
        angle = 0
    elif op_config_2[3] == '2':
        angle = 180
    set_angle(canvas_2, text_2, angle)

    for i in range(0, 3):
        speed[i].set(op_speed[i])
    type_1['text'] = op_type_1
    type_2['text'] = op_type_2


def press_enter(blocks_1, blocks_2, config_1, config_2, speed, type_1, type_2, prog_1, prog_2, prog_n1, prog_n2, canvas_1, text_1, canvas_2, text_2, sv):
    if folder_path.get() is None or folder_path.get() == '':
        showinfo("Alert", "No file selected.")
    else:
        barcode_value = sv.get()
        pattern = barcode_value.split('-')[-1]
        index_dash = barcode_value.rfind('-')
        lot = barcode_value[:index_dash]
        process(blocks_1, blocks_2, config_1, config_2, speed, type_1, type_2, prog_1, prog_2, prog_n1, prog_n2,
                canvas_1, text_1, canvas_2, text_2, pattern, lot, attempt)
        sv.set('')


def press_send(prog_n1, prog_n2, prog_1, prog_2, blocks_1, blocks_2, config_1, config_2, speed, canvas_1, text_1, canvas_2, text_2, device_status):
    if folder_path.get() is None or folder_path.get() == '':
        showinfo("Error", "No File Selected.")
        # print('')
    else:
        send_to_devices(prog_n1, prog_n2, prog_1, prog_2, blocks_1, blocks_2, config_1, config_2, speed, 
                canvas_1, text_1, canvas_2, text_2, device_status)

        # s1 = speed[0].get()
        # s2 = speed[1].get()
        # s3 = speed[2].get()

        # delay_1 = config_1[3].get()
        # delay_2 = config_2[3].get()
        # pos_act_1 = config_1[4].get()
        # pos_act_2 = config_2[4].get()

        # prog_num_one = prog_1['text']
        # prog_num_two = prog_2['text']

        # if device_status[2]['highlightbackground'] == '#d61a1a':
        #         showinfo("PLC Error", "No connection.")
        # else:
        #     if prog_num_one is None or str(prog_num_one).replace(' ', '') == '':
        #         pass
        #     else:
        #         send_servo_plc(0, pos_act_1, delay_1, 0, 0)
        #         print(pos_act_1, delay_1)            

        #     if prog_num_two is None or str(prog_num_two).replace(' ', '') == '':
        #         pass
        #     else:
        #         send_servo_plc(0, pos_act_2, delay_2, 0, 5)
        #         print(pos_act_2, delay_2)

        #     print(s1, s2, s3, delay_1, delay_2, pos_act_1, pos_act_2)
        #     send_speed_plc(s1, s2, s3, 10)


def change_language():
    for control in lang_change_controls:
        control.config(text=lang_dict[control['text']])


class Page(Frame):
    def __init__(self, *args, **kwargs):
        Frame.__init__(self, *args, **kwargs)
    def show(self):
        self.lift()

class Page1(Page):

    def create_blocks(self, parent, block_num):
        # blocks
        block = Label(parent, text='Block {}:'.format(block_num),font=(FONT, 12), bg="#5b9bd5",width=7)
        block.grid(row=block_num + 1,padx=2)
        lang_change_controls.append(block)

        block_entry_text = StringVar()
        block_entry = Entry(parent, textvariable=block_entry_text, width=20,font=(FONT, 12))
        block_entry.config(state=DISABLED)
        block_entry.bind("<Button-1>", call_keyboard)
        blocks = [block, block_entry_text, block_entry]

        x_entry_text = StringVar()
        x_entry = Entry(parent, textvariable=x_entry_text, width=3,font=(FONT, 12),justify="center")
        x_entry.config(state=DISABLED)
        x_entry.bind("<Button-1>", call_keyboard)
        x_entries = [x_entry, x_entry_text]

        y_entry_text = StringVar()
        y_entry = Entry(parent, textvariable=y_entry_text, width=3,font=(FONT, 12),justify="center")
        y_entry.bind("<Button-1>", call_keyboard)
        y_entry.config(state=DISABLED)
        y_entries = [y_entry, y_entry_text]

        size_entry_text = StringVar()
        size_entry = Entry(parent, textvariable=size_entry_text, width=3,font=(FONT, 12),justify="center")
        size_entry.bind("<Button-1>", call_keyboard)
        size_entry.config(state=DISABLED)
        size_entries = [size_entry, size_entry_text]

        scale_entry_text = StringVar()
        scale_entry = Entry(parent, textvariable=scale_entry_text, width=3,font=(FONT, 12),justify="center")
        scale_entry.bind("<Button-1>", call_keyboard)
        scale_entry.config(state=DISABLED)
        scale_entries = [scale_entry, scale_entry_text]

        block_entry.grid(row=block_num + 1, column=1,padx=2)
        x_entry.grid(row=block_num + 1, column=2,padx=2)
        y_entry.grid(row=block_num + 1, column=3,padx=2)
        size_entry.grid(row=block_num + 1, column=4,padx=2)
        scale_entry.grid(row=block_num + 1, column=5,padx=2,pady=3)

        return blocks, x_entries, y_entries, size_entries, scale_entries

    def create_speed_box(self, parent, text, start_col):
        c2 = Label(parent, text=text,font=(FONT, 12), bg="#5b9bd5", width=9)
        c2_box_text = StringVar()
        c2_box = Entry(parent, textvariable=c2_box_text, width=5,font=(FONT, 12))
        c2_box.bind("<Button-1>", call_keyboard)
        c2_box.config(state=DISABLED)
        c2_unit = Label(parent, text='Hz.',font=(FONT, 12), bg="#5b9bd5")
        c2_unit.grid(row=1,column =start_col+2)
        c2_box.grid(row=1, column=start_col+1,padx=10, pady=10)
        c2.grid(row=1, column=start_col,padx=(20,0))
        return c2, c2_box_text

    def __init__(self, *args, **kwargs):
        Page.__init__(self, *args, **kwargs)

        auto_container = Frame(self, bg="white")
        auto_container.pack(side="top", fill="both", expand=False)

        #===========data_entry====================
        data_entry = Frame(auto_container,bg="white")
        data_entry.grid(row=0,pady=10)

        pattern_no = Label(data_entry, text='Pattern No: ',font=(FONT,15), width=10, bg="white")
        lang_change_controls.append(pattern_no)

        selected_file = Label(data_entry, text="No File Selected.", font=(FONT, 10), width=30)
        lang_change_controls.append(selected_file)

        browse = Button(data_entry, text="Browse", command=lambda selected_file = selected_file: browse_button(selected_file),font=(FONT,11), width=7, bg="#a4c6f5")
        lang_change_controls.append(browse)
        
        self.folder_path = StringVar(data_entry)
        

        #===================INKJET_FRAME===============
        inkjet_container = Frame(auto_container)
        inkjet_container.grid(row=1,padx=20)
        i1 = Frame(inkjet_container,bg="#5b9bd5", highlightbackground="black",highlightthickness=1)
        i2 = Frame(inkjet_container,bg="#5b9bd5", highlightbackground="black",highlightthickness=1)

        #====================Header Frame i1
        i1_head_frame = Frame(i1, bg="#5b9bd5")
        i1_head_frame.grid(row=0, column=0, sticky='w',padx=10)
        i1label_frame = Frame(i1_head_frame, highlightbackground="#d61a1a",highlightthickness=4) #for color border
        i1label_frame.grid(row=1, column=0)
        i1label = Label(i1label_frame, text="MK-058",font=(FONT,13), bg="black", fg="white" ,padx=20)
        i1label.grid(row=1, column=0)

        i1_canvas = Canvas(i1_head_frame, width=50, height=30, bg="#a4c6f5", bd=0)
        i1_text = i1_canvas.create_text(26, 17, text='ABC', angle=0,font=(FONT,13))
        i1_canvas.bind("<Button-1>", lambda event, canvas=i1_canvas, angle=0, txt=i1_text: flip(canvas, txt))
        i1_canvas.grid(row=1, column=3)

        i1_type = Label(i1_head_frame, text="TYPE",font=(FONT,9), bg="#5b9bd5")
        i1_type.grid(row=0, column=1)
        lang_change_controls.append(i1_type)

        i1_prog_num = Label(i1_head_frame, text="PROGRAM",font=(FONT,9), width=10, bg="#5b9bd5")
        i1_prog_num.grid(row=0, column=2, padx=(0, 15))
        lang_change_controls.append(i1_prog_num)

        i1_type_spec = Label(i1_head_frame, text='',font=(FONT,13),padx=20, width=2, fg="white", bg="#666666")
        i1_type_spec.grid(row=1, column=1, padx=15)

        i1_prog_num_label = Label(i1_head_frame, text='',font=(FONT,13),padx=20, width=2, fg="white", bg="#666666")
        i1_prog_num_label.grid(row=1, column=2, padx=(0, 15))

        #===================TEXT FRAME
        i1_text_frame = LabelFrame(i1,text=" TEXT ",font=(FONT, 15, 'bold'),padx = 10, fg="white", bg="#5b9bd5", bd = 4)
        i1_text_frame.grid(row=1,padx=10,sticky='we')

        #=================Block FRAME
        i1_block_frame = Frame(i1_text_frame, bg="#5b9bd5")
        i1_block_frame.grid(row=0)

        # blocks
        i1_blocks = []
        i2_blocks = []
        #=====X,Y,Size,Scale for i1
        i1_x = Label(i1_block_frame,text="X",font=(FONT,10), bg="#5b9bd5")
        i1_x.grid(row=0,column=2)

        i1_x = Label(i1_block_frame,text="Y",font=(FONT,10), bg="#5b9bd5")
        i1_x.grid(row=0,column=3)

        i1_x = Label(i1_block_frame,text="Size",font=(FONT,10), bg="#5b9bd5")
        i1_x.grid(row=0,column=4)

        i1_x = Label(i1_block_frame,text="Scale",font=(FONT,9), bg="#5b9bd5")
        i1_x.grid(row=0,column=5)

        #=================WIDTH HEIGHT FRAME
        i1_width_frame = Frame(i1_text_frame, bg="#5b9bd5")
        i1_width_frame.grid(row=1)

        i1_width = Label(i1_width_frame, text='Width',font=(FONT,12), bg="#5b9bd5", width=8)
        i1_width.grid(row=7,column=2)
        i1_width_box_text = StringVar()
        i1_width_box = Entry(i1_width_frame, textvariable=i1_width_box_text, width=5,font=(FONT,12))
        i1_width_box.bind("<Button-1>", call_keyboard)
        i1_width_box.config(state=DISABLED)
        i1_width_unit = Label(i1_width_frame, text='%',font=(FONT,12), bg="#5b9bd5")
        i1_width_box.grid(row=7, column=3, padx=5)
        i1_width_unit.grid(row=7, column=4, sticky='w')
        lang_change_controls.append(i1_width)

        i1_height = Label(i1_width_frame, text='Height',font=(FONT,12), bg="#5b9bd5", width=8)
        i1_height.grid(row=7,column=5,padx=(20,0))
        i1_height_box_text = StringVar()
        i1_height_box = Entry(i1_width_frame, textvariable=i1_height_box_text, width=5,font=(FONT,12))
        i1_height_box.bind("<Button-1>", call_keyboard)
        i1_height_box.config(state=DISABLED)
        i1_height_unit = Label(i1_width_frame, text='%',font=(FONT,12), bg="#5b9bd5")
        i1_height_box.grid(row=7, column=6, padx=5)
        i1_height_unit.grid(row=7, column=7,pady=10)
        lang_change_controls.append(i1_height)

        #=================POSITION FRAME
        i1_position_frame = LabelFrame(i1, text=" POSITION ",font=(FONT, 15, 'bold'),padx = 10, fg="white", bg="#5b9bd5", bd = 4)
        i1_position_frame.grid(row=2, sticky='we',padx=10,pady=(0,10))

        i1_trigger = Label(i1_position_frame, text='Trigger Delay:',font=(FONT,12), width="13", anchor='w',bg="#5b9bd5")
        i1_trigger.grid(row=0,column=0)
        i1_trigger_text = StringVar()
        i1_trigger_box = Entry(i1_position_frame, textvariable=i1_trigger_text, width=5,font=(FONT,12), justify="center")
        i1_trigger_box.bind("<Button-1>", call_keyboard)
        i1_trigger_box.config(state=DISABLED)
        i1_trigger_unit = Label(i1_position_frame, text='mm.',font=(FONT,12),bg="#5b9bd5")
        i1_trigger_unit.grid(row=0,column = 2)
        i1_trigger_box.grid(row=0, column=1)
        lang_change_controls.append(i1_trigger)

        i1_servo = Label(i1_position_frame, text='Servo: Post Act.:',font=(FONT,12), width="13", anchor='w',bg="#5b9bd5")
        i1_servo.grid(row=1,column=0)
        i1_servo_text = StringVar()
        i1_servo_box = Entry(i1_position_frame, textvariable=i1_servo_text, width=5,font=(FONT,12), justify="center")
        i1_servo_box.bind("<Button-1>", call_keyboard)
        i1_servo_box.config(state=DISABLED)
        i1_servo_unit = Label(i1_position_frame, text='mm.',font=(FONT,12),bg="#5b9bd5")
        i1_servo_unit.grid(row=1,column = 2)
        i1_servo_box.grid(row=1, column=1,padx=10)
        lang_change_controls.append(i1_servo)

        i1_delay = Label(i1_position_frame, text='Delay:',font=(FONT,12),bg="#5b9bd5",width=8)
        i1_delay.grid(row=1,column=3, padx=(20,0))
        i1_delay_text = StringVar()
        i1_delay_box = Entry(i1_position_frame, textvariable=i1_delay_text, width=5,font=(FONT,12), justify="center")
        i1_delay_box.bind("<Button-1>", call_keyboard)
        i1_delay_box.config(state=DISABLED)
        i1_delay_unit = Label(i1_position_frame, text='mm.',font=(FONT,12),bg="#5b9bd5")
        i1_delay_unit.grid(row=1,column=5)
        i1_delay_box.grid(row=1, column=4, padx=10, pady=10)
        lang_change_controls.append(i1_delay)

        i1_config = [i1_trigger_text, i1_width_box_text, i1_height_box_text, i1_delay_text, i1_servo_text]

        #==============================INKJET 2====================================

        #====================Header Frame i1
        i2_head_frame = Frame(i2, bg="#5b9bd5")
        i2_head_frame.grid(row=0, column=0, sticky='w',padx=10)
        i2label_frame = Frame(i2_head_frame, highlightbackground="#d61a1a",highlightthickness=4) #for color border
        i2label_frame.grid(row=1, column=0)
        i2label = Label(i2label_frame, text="MK-059",font=(FONT,13), bg="black", fg="white" ,padx=20)
        i2label.grid(row=1, column=0)


        i2_canvas = Canvas(i2_head_frame, width=50, height=30, bg="#a4c6f5", bd=0)
        i2_text = i2_canvas.create_text(26, 17, text='ABC', angle=0,font=(FONT,13))
        i2_canvas.bind("<Button-1>", lambda event, canvas=i2_canvas, angle=0, txt=i2_text: flip(canvas, txt))
        i2_canvas.grid(row=1, column=3)

        i2_type = Label(i2_head_frame, text="TYPE",font=(FONT,9), bg="#5b9bd5")
        i2_type.grid(row=0, column=1)
        lang_change_controls.append(i2_type)
        

        i2_prog_num = Label(i2_head_frame, text="PROGRAM",font=(FONT,9), width=10, bg="#5b9bd5")
        i2_prog_num.grid(row=0, column=2, padx=(0, 15))
        lang_change_controls.append(i2_prog_num)

        i2_prog_num_label = Label(i2_head_frame, text='',font=(FONT,13),padx=20, width=2, fg="white", bg="#666666")
        i2_prog_num_label.grid(row=1, column=2, padx=(0, 15))

        i2_type_spec = Label(i2_head_frame, text='',font=(FONT,13),padx=20, width=2, fg="white", bg="#666666")
        i2_type_spec.grid(row=1, column=1, padx=15)

        #===================TEXT FRAME
        i2_text_frame = LabelFrame(i2,text=" TEXT ",font=(FONT, 15, 'bold'),padx = 10, fg="white", bg="#5b9bd5", bd = 4)
        i2_text_frame.grid(row=1,padx=10,sticky='we')

        #=================Block FRAME
        i2_block_frame = Frame(i2_text_frame, bg="#5b9bd5")
        i2_block_frame.grid(row=0)

        # blocks
        i2_blocks = []
        i2_blocks = []
        #=====X,Y,Size,Scale for i2
        i2_x = Label(i2_block_frame,text="X",font=(FONT,10), bg="#5b9bd5")
        i2_x.grid(row=0,column=2)

        i2_x = Label(i2_block_frame,text="Y",font=(FONT,10), bg="#5b9bd5")
        i2_x.grid(row=0,column=3)

        i2_x = Label(i2_block_frame,text="Size",font=(FONT,10), bg="#5b9bd5")
        i2_x.grid(row=0,column=4)

        i2_x = Label(i2_block_frame,text="Scale",font=(FONT,9), bg="#5b9bd5")
        i2_x.grid(row=0,column=5)

        #=================WIDTH HEIGHT FRAME
        i2_width_frame = Frame(i2_text_frame, bg="#5b9bd5")
        i2_width_frame.grid(row=1)

        i2_width = Label(i2_width_frame, text='Width',font=(FONT,12), bg="#5b9bd5",width=8)
        i2_width.grid(row=7,column=2)
        i2_width_box_text = StringVar()
        i2_width_box = Entry(i2_width_frame, textvariable=i2_width_box_text, width=5,font=(FONT,12))
        i2_width_box.bind("<Button-1>", call_keyboard)
        i2_width_box.config(state=DISABLED)
        i2_width_unit = Label(i2_width_frame, text='%',font=(FONT,12), bg="#5b9bd5")
        i2_width_box.grid(row=7, column=3, padx=5)
        i2_width_unit.grid(row=7, column=4, sticky='w')
        lang_change_controls.append(i2_width)

        i2_height = Label(i2_width_frame, text='Height',font=(FONT,12), bg="#5b9bd5",width=8)
        i2_height.grid(row=7,column=5,padx=(20,0))
        i2_height_box_text = StringVar()
        i2_height_box = Entry(i2_width_frame, textvariable=i2_height_box_text, width=5,font=(FONT,12))
        i2_height_box.bind("<Button-1>", call_keyboard)
        i2_height_box.config(state=DISABLED)
        i2_height_unit = Label(i2_width_frame, text='%',font=(FONT,12), bg="#5b9bd5")
        i2_height_box.grid(row=7, column=6, padx=5)
        i2_height_unit.grid(row=7, column=7,pady=10)
        lang_change_controls.append(i2_height)

        #=================POSITION FRAME
        i2_position_frame = LabelFrame(i2, text=" POSITION ",font=(FONT, 15, 'bold'),padx = 10, fg="white", bg="#5b9bd5", bd = 4)
        i2_position_frame.grid(row=2, sticky='we',padx=10,pady=(0,10))

        i2_trigger = Label(i2_position_frame, text='Trigger Delay:',font=(FONT,12), width="13", anchor='w',bg="#5b9bd5")
        i2_trigger.grid(row=0,column=0)
        i2_trigger_text = StringVar()
        i2_trigger_box = Entry(i2_position_frame, textvariable=i2_trigger_text, width=5,font=(FONT,12), justify="center")
        i2_trigger_box.bind("<Button-1>", call_keyboard)
        i2_trigger_box.config(state=DISABLED)
        i2_trigger_unit = Label(i2_position_frame, text='mm.',font=(FONT,12),bg="#5b9bd5")
        i2_trigger_unit.grid(row=0,column = 2)
        i2_trigger_box.grid(row=0, column=1)
        lang_change_controls.append(i2_trigger)

        i2_servo = Label(i2_position_frame, text='Servo: Post Act.:',font=(FONT,12), width="13", anchor='w',bg="#5b9bd5")
        i2_servo.grid(row=1,column=0)
        i2_servo_text = StringVar()
        i2_servo_box = Entry(i2_position_frame, textvariable=i2_servo_text, width=5,font=(FONT,12), justify="center")
        i2_servo_box.bind("<Button-1>", call_keyboard)
        i2_servo_box.config(state=DISABLED)
        i2_servo_unit = Label(i2_position_frame, text='mm.',font=(FONT,12),bg="#5b9bd5")
        i2_servo_unit.grid(row=1,column = 2)
        i2_servo_box.grid(row=1, column=1,padx=10)
        lang_change_controls.append(i2_servo)

        i2_delay = Label(i2_position_frame, text='Delay:',font=(FONT,12),bg="#5b9bd5",width=8)
        i2_delay.grid(row=1,column=3, padx=(20,0))
        i2_delay_text = StringVar()
        i2_delay_box = Entry(i2_position_frame, textvariable=i2_delay_text, width=5,font=(FONT,12), justify="center")
        i2_delay_box.bind("<Button-1>", call_keyboard)
        i2_delay_box.config(state=DISABLED)
        i2_delay_unit = Label(i2_position_frame, text='mm.',font=(FONT,12),bg="#5b9bd5")
        i2_delay_unit.grid(row=1,column=5)
        i2_delay_box.grid(row=1, column=4, padx=10, pady=10)
        lang_change_controls.append(i2_delay)

        i2_config = [i2_trigger_text, i2_width_box_text, i2_height_box_text, i2_delay_text, i2_servo_text]

        for block_number in range(0, 5):
            # create block 1 (0+1) to 5 (4+1)
            # 0 block
            # 1 x, 2 y, 3 size, 4 scale
            i1_blocks.append(self.create_blocks(i1_block_frame, block_number + 1))
            i2_blocks.append(self.create_blocks(i2_block_frame, block_number + 1))

        i1.grid(row=0, column=0, sticky="nsew")
        i2.grid(row=0, column=1, sticky="nsew")

        # conveyor
        conveyor_frame = Frame(auto_container, bg="#5b9bd5", highlightbackground="black",highlightthickness=1)
        conveyor_frame.grid(row=2,sticky='we',padx=20,pady=10)

        conveyor_label_frame = Frame(conveyor_frame, highlightbackground="#d61a1a",highlightthickness=4) #for color border
        conveyor_label_frame.grid(row=0, column=0,padx=(15,0))
        conveyor_label = Label(conveyor_label_frame, text="Conveyor",font=(FONT,15), bg="black", fg="white" ,padx=20, width=7)
        conveyor_label.grid(row=0, column=0)
        lang_change_controls.append(conveyor_label)

        device_check.append(i1label_frame)
        device_check.append(i2label_frame)
        device_check.append(conveyor_label_frame)

        #============Conveyor_speed_frame===============
        conveyor_speed_frame = LabelFrame(conveyor_frame, text=' SPEED ',font=(FONT, 15, 'bold'),padx = 10, fg="white", bg="#5b9bd5", bd = 4)
        conveyor_speed_frame.grid(row=0,column=1,padx=20,pady=(0,10))

        c1, c1_box_text = self.create_speed_box(conveyor_speed_frame, 'Conveyor 1:', 0)
        lang_change_controls.append(c1)
        
        c2, c2_box_text = self.create_speed_box(conveyor_speed_frame, 'Conveyor 2:', 3)
        lang_change_controls.append(c2)

        c3, c3_box_text = self.create_speed_box(conveyor_speed_frame, 'Conveyor 3:', 6)
        lang_change_controls.append(c3)

        #===================send frame
        send_frame = Frame(auto_container, bg="white",pady=0)
        send_frame.grid(row=3)
        OPTIONS = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J', 'K', 'L', 'M', 'N']

        year_start = Label(send_frame, text='Year Start',font=(FONT, 13), bg="white")

        year = StringVar(conveyor_frame)
        year.set(OPTIONS[0]) # default value

        w = OptionMenu(send_frame, year, *OPTIONS)

        
        # year_start.grid(row=0, column=0)
        # w.grid(row=0, column=1,padx=20)
        i1_prog_n = StringVar()
        i2_prog_n = StringVar()

        inputText = StringVar()
        enter = Button(data_entry, text="Enter", command=
                        lambda i1_blocks=i1_blocks, 
                        i1_config=i1_config,
                        i2_blocks=i2_blocks, 
                        i2_config=i2_config,
                        speeds=[c1_box_text, c2_box_text, c3_box_text],
                        type_1 = i1_type_spec,
                        type_2 = i2_type_spec,
                        prog_1 = i1_prog_num_label,
                        prog_2 = i2_prog_num_label,
                        prog_n1 = i1_prog_n,
                        prog_n2 = i2_prog_n,
                        canvas_1=i1_canvas,  
                        text_1=i1_text,
                        canvas_2=i2_canvas,
                        text_2=i2_text,
                        sv=inputText: 
                        press_enter(i1_blocks, i2_blocks, i1_config, i2_config, 
                                    speeds, type_1, type_2, prog_1, prog_2, prog_n1, prog_n2,
                                    canvas_1, text_1, canvas_2, text_2,
                                    sv)
                        ,font=(FONT,11), width=7, bg="#a4c6f5")
        lang_change_controls.append(enter)
        master.title('Inkjet Data Transfer- ECC Solutions') 
        entry = Entry(data_entry, textvariable=inputText, font=('Pridi',15), relief="solid")
        entry.bind("<Button-1>", call_keyboard)

        send_button = Button(send_frame, text='SEND', width=5, command= 
                            lambda
                            i1_blocks=i1_blocks, 
                            i1_config=i1_config,
                            i2_blocks=i2_blocks, 
                            i2_config=i2_config,
                            speeds=[c1_box_text, c2_box_text, c3_box_text],
                            prog_1 = i1_prog_num_label,
                            prog_2 = i2_prog_num_label,
                            prog_n1 = i1_prog_n,
                            prog_n2 = i2_prog_n,
                            canvas_1=i1_canvas,  
                            text_1=i1_text,
                            canvas_2=i2_canvas,
                            text_2=i2_text,
                            device_status=device_check: press_send(prog_n1, prog_n2, prog_1, prog_2, i1_blocks, i2_blocks, 
                                        i1_config, i2_config, 
                                        
                                        speeds,
                                        canvas_1, text_1, canvas_2, text_2, device_status), bg="#a4c6f5", fg="black", font=(FONT, 10), padx = 10)
        send_button.grid(row=0,column=2)
        pattern_no.grid(row=0, column=0)
        entry.grid(row=0, column=1,padx=10) 
        enter.grid(row=0, column=2)
        browse.grid(row=0, column=3,padx=10)
        selected_file.grid(row=0,column=4,padx=10)
        lang_change_controls.append(send_button)
        swaps= [  
            [i1_prog_n, i2_prog_n],
            [i1_prog_num_label, i2_prog_num_label],
            [i1_blocks, i2_blocks], 
            [i1_width_box_text, i2_width_box_text], 
            [i1_height_box_text, i2_height_box_text], 
            [i1_trigger_text, i2_trigger_text], 
            [i1_servo_text, i2_servo_text], 
            [i1_delay_text, i2_delay_text], 
            [i1_type_spec, i2_type_spec],
        ]
        
        swap_button = Button(i2_head_frame, text='SWAP',  width=7,
                    command=lambda swap_vars=swaps,c1=i1_canvas, txt1=i1_text, c2=i2_canvas, txt2=i2_text: press_swap(swap_vars, c1, txt1, c2, txt2), 
                    bg="#a4c6f5", fg="black", font=(FONT, 12))
        swap_button.grid(row=1, column= 4, padx=20)
        lang_change_controls.append(swap_button)
        

#Button(master, text='Send', width=10, command=lambda: process('test')).grid(row=4, column=1)

class Page2(Page):
   def __init__(self, *args, **kwargs):
        Page.__init__(self, *args, **kwargs)
        #data_entry = Frame(self)
        #data_entry.pack(side="top", fill="x", expand=False)
    
        # folder_path = StringVar(data_entry)
        # inputText = StringVar()
        # inputText.trace("w", lambda name, index, mode, sv=inputText: inputChange(sv))

        # pattern_no = Label(data_entry, text='Pattern No: ')
        # lang_change_controls.append(pattern_no)


        # entry = Entry(data_entry, textvariable=inputText) 
        # master.title('Inkjet Data Transfer- ECC Solutions') 
        #Button(master, text='Send', width=10, command=lambda: sc.send(e1.get(), e2.get(), e3.get(), e4.get())).grid(row=4, column=1)

        # browse = Button(data_entry, text="Browse", command=browse_button)
        # lang_change_controls.append(browse)

        # enter = Button(data_entry, text="Enter", command=None)
        # lang_change_controls.append(enter)

        # pattern_no.pack(side='left')
        # entry.pack(side='left') 
        # enter.pack(side='left')
        # browse.pack(side='left') 

        manual_container = Frame(self, bg="white")
        manual_container.pack(side="top", fill="both", expand=False)
        
        inkjet_container = Frame(manual_container, bg="white")
        inkjet_container.grid(row=0,sticky='n',pady=(40,0))

        inkjet_container.grid_columnconfigure((0,3), weight=1, uniform="group1")
        inkjet_container.grid_columnconfigure((1,2), weight=9, uniform="group1")

        i1 = Frame(inkjet_container,bg="#5b9bd5", highlightbackground="black",highlightthickness=1)
        #====================Header Frame
        i1_head_frame = Frame(i1, bg="#5b9bd5")
        i1_head_frame.grid(row=0, column=0, sticky='w', padx = 30)
        i1label_frame = Frame(i1_head_frame, highlightbackground="#d61a1a",highlightthickness=4) #for color border
        i1label_frame.grid(row=1, column=0)
        # i1label = Label(i1label_frame, text="PLC",font=(FONT,15), bg="black", fg="white" ,padx=20)
        # i1label.grid(row=1, column=0)

        # i1_canvas = Canvas(i1_head_frame, width=50, height=30, bg="#a4c6f5", bd=0)
        # i1_text = i1_canvas.create_text(26, 17, text='ABC', angle=0,font=(FONT,15))
        # i1_canvas.bind("<Button-1>", lambda event, canvas=i1_canvas, angle=0, txt=i1_text: flip(canvas, txt))
        # i1_canvas.grid(row=1, column=2)

        # i1_type = Label(i1_head_frame, text="TYPE",font=(FONT,10), bg="#5b9bd5")
        # i1_type.grid(row=0, column=1)
        # lang_change_controls.append(i1_type)

        # i1_type_spec = Label(i1_head_frame, text='I',font=(FONT,15),padx=20, fg="white", bg="#666666")
        # i1_type_spec.grid(row=1, column=1, padx=40)
        #==================Label Frame
        i1_servo_frame = LabelFrame(i1,text=" SERVO ",font=(FONT, 20, 'bold'),padx = 10, fg="white", bg="#5b9bd5", bd = 4)
        i1_servo_frame.grid(row=2, padx = 30)

        # i1_position = Label(i1_servo_frame, text='Position:', width="12", anchor="w", font=(FONT, 15), bg="#5b9bd5")
        # i1_position.grid(row=0,column=0)
        # i1_position_text = StringVar()
        # i1_position_box = Entry(i1_servo_frame, textvariable=i1_position_text, width=12, font=(FONT, 15))
        # i1_position_box.bind("<Button-1>", call_keyboard)
        # i1_position_unit = Label(i1_servo_frame, text='mm.', bg="#5b9bd5", font=(FONT, 15))
        # i1_position_unit.grid(row=0,column=2)
        # i1_position_box.grid(row=0, column=1, pady = 6)
        # lang_change_controls.append(i1_position)

        i1_post_act = Label(i1_servo_frame, text='Post Act.:', width="12", anchor="w", font=(FONT, 15), bg="#5b9bd5")
        i1_post_act.grid(row=1,column=0)
        i1_post_act_text = StringVar()
        i1_post_act_box = Entry(i1_servo_frame, textvariable=i1_post_act_text, width=12, font=(FONT, 15))
        i1_post_act_box.bind("<Button-1>", call_keyboard)
        i1_post_act_unit = Label(i1_servo_frame, text='mm.', bg="#5b9bd5", font=(FONT, 15))
        i1_post_act_unit.grid(row=1,column = 2)
        i1_post_act_box.grid(row=1, column=1, pady = 6)
        lang_change_controls.append(i1_post_act)

        i1_delay = Label(i1_servo_frame, text='Delay:', width="12", anchor="w", font=(FONT,15), bg="#5b9bd5")
        i1_delay.grid(row=2,column=0)
        i1_delay_text = StringVar()
        i1_delay_box = Entry(i1_servo_frame, textvariable=i1_delay_text, width=12, font=(FONT, 15))
        i1_delay_box.bind("<Button-1>", call_keyboard)
        i1_delay_unit = Label(i1_servo_frame, text='s', bg="#5b9bd5", font=(FONT, 15))
        i1_delay_unit.grid(row=2,column=2)
        i1_delay_box.grid(row=2, column=1, pady = 6)
        lang_change_controls.append(i1_delay)

        # i1_trigger = Label(i1_servo_frame, text='Trigger Delay:', width="12", anchor="w", font=(FONT, 15), bg="#5b9bd5")
        # i1_trigger.grid(row=3,column=0)
        # i1_trigger_text = StringVar()
        # i1_trigger_box = Entry(i1_servo_frame, textvariable=i1_trigger_text, width=12, font=(FONT, 15))
        # i1_trigger_box.bind("<Button-1>", call_keyboard)
        # i1_trigger_unit = Label(i1_servo_frame, text='mm.', bg="#5b9bd5", font=(FONT, 15))
        # i1_trigger_unit.grid(row=3,column=2)
        # i1_trigger_box.grid(row=3, column=1,padx=15, pady = 6)
        # lang_change_controls.append(i1_trigger)

        #========== Set Reset Buttom Frame
        i1_set_frame = Frame(i1, pady=10, bg="#5b9bd5")
        i1_set_frame.grid(row = 3)
        i1_set = Button(i1_set_frame, text='SET', bg="#90e8a7", 
                        command= 
                        lambda pos=0,
                        post_act=i1_post_act_text,
                        delay=i1_delay_text,
                        trig=0, 
                        offset=0:
                        send_servo_plc(pos, post_act, delay, trig, offset), 
                        font=(FONT, 15), padx = 10)
        i1_set_space = Label(i1_set_frame, text="      ", bg="#5b9bd5")
        i1_reset = Button(i1_set_frame, text='RESET', bg="#de4747", font=(FONT, 15), padx = 10)   
        i1_set.grid(row = 0, column=0)
        i1_set_space.grid(row=0, column=1)
        i1_reset.grid(row = 0, column=2)
        #==================END INKJET 1=======================

        
        i2 = Frame(inkjet_container,bg="#5b9bd5", highlightbackground="black",highlightthickness=1)
        #====================Header Frame
        i2_head_frame = Frame(i2, bg="#5b9bd5")
        i2_head_frame.grid(row=0, column=0, sticky='w', padx = 30)
        i2label_frame = Frame(i2_head_frame, highlightbackground="#d61a1a",highlightthickness=4) #for color border
        i2label_frame.grid(row=1, column=0)
        # i2label = Label(i2label_frame, text="MK-059",font=(FONT,15), bg="black", fg="white" ,padx=20)
        # i2label.grid(row=1, column=0)

        # i2_canvas = Canvas(i2_head_frame, width=50, height=30, bg="#a4c6f5", bd=0)
        # i2_text = i2_canvas.create_text(26, 17, text='ABC', angle=0,font=(FONT,15))
        # i2_canvas.bind("<Button-1>", lambda event, canvas=i2_canvas, angle=0, txt=i2_text: flip(canvas, txt))
        # i2_canvas.grid(row=1, column=2)
        
        # i2_type = Label(i2_head_frame, text="TYPE",font=(FONT,10), bg="#5b9bd5")
        # i2_type.grid(row=0, column=1)
        # lang_change_controls.append(i2_type)

        # i2_type_spec = Label(i2_head_frame, text='I',font=(FONT,15),padx=20, fg="white", bg="#666666")
        # i2_type_spec.grid(row=1, column=1, padx=40)   
        #==================Label Frame
        i2_servo_frame = LabelFrame(i2,text=" SERVO ",font=(FONT, 20, 'bold'),padx = 10, fg="white", bg="#5b9bd5", bd = 4)
        i2_servo_frame.grid(row=2, padx = 30)

        # i2_position = Label(i2_servo_frame, text='Position:', width="12", anchor="w", font=(FONT, 15), bg="#5b9bd5")
        # i2_position.grid(row=0,column=0)
        # i2_position_text = StringVar()
        # i2_position_box = Entry(i2_servo_frame, textvariable=i2_position_text, width=12, font=(FONT, 15))
        # i2_position_box.bind("<Button-1>", call_keyboard)
        # i2_position_unit = Label(i2_servo_frame, text='mm.', bg="#5b9bd5", font=(FONT, 15))
        # i2_position_unit.grid(row=0,column=2)
        # i2_position_box.grid(row=0, column=1, pady = 6)
        # lang_change_controls.append(i2_position)

        i2_post_act = Label(i2_servo_frame, text='Post Act.:', width="12", anchor="w", font=(FONT, 15), bg="#5b9bd5")
        i2_post_act.grid(row=1,column=0)
        i2_post_act_text = StringVar()
        i2_post_act_box = Entry(i2_servo_frame, textvariable=i2_post_act_text, width=12, font=(FONT, 15))
        i2_post_act_box.bind("<Button-1>", call_keyboard)
        i2_post_act_unit = Label(i2_servo_frame, text='mm.', bg="#5b9bd5", font=(FONT, 15))
        i2_post_act_unit.grid(row=1,column = 2)
        i2_post_act_box.grid(row=1, column=1, pady = 6)
        lang_change_controls.append(i2_post_act)

        i2_delay = Label(i2_servo_frame, text='Delay:', width="12", anchor="w", font=(FONT,15), bg="#5b9bd5")
        i2_delay.grid(row=2,column=0)
        i2_delay_text = StringVar()
        i2_delay_box = Entry(i2_servo_frame, textvariable=i2_delay_text, width=12, font=(FONT, 15))
        i2_delay_box.bind("<Button-1>", call_keyboard)
        i2_delay_unit = Label(i2_servo_frame, text='s', bg="#5b9bd5", font=(FONT, 15))
        i2_delay_unit.grid(row=2,column=2)
        i2_delay_box.grid(row=2, column=1, pady = 6)
        lang_change_controls.append(i2_delay)

        # i2_trigger = Label(i2_servo_frame, text='Trigger Delay:', width="12", anchor="w", font=(FONT, 15), bg="#5b9bd5")
        # i2_trigger.grid(row=3,column=0)
        # i2_trigger_text = StringVar()
        # i2_trigger_box = Entry(i2_servo_frame, textvariable=i2_trigger_text, width=12, font=(FONT, 15))
        # i2_trigger_box.bind("<Button-1>", call_keyboard)
        # i2_trigger_unit = Label(i2_servo_frame, text='mm.', bg="#5b9bd5", font=(FONT, 15))
        # i2_trigger_unit.grid(row=3,column=2)
        # i2_trigger_box.grid(row=3, column=1,padx=15, pady = 6)
        # lang_change_controls.append(i2_trigger)

        #========== Set Reset Buttom Frame
        i2_set_frame = Frame(i2, pady=10, bg="#5b9bd5")
        i2_set_frame.grid(row = 3)
        i2_set = Button(i2_set_frame, text='SET',
                        command= lambda pos=0,
                        post_act=i2_post_act_text,
                        delay=i2_delay_text,
                        trig=0, 
                        offset = 5:
                        send_servo_plc(pos, post_act, delay, trig, offset),  
                        bg="#90e8a7", font=(FONT, 15), padx = 10)
        i2_set_space = Label(i2_set_frame, text="      ", bg="#5b9bd5")
        i2_reset = Button(i2_set_frame, text='RESET', bg="#de4747", font=(FONT, 15), padx = 10)   
        i2_set.grid(row = 0, column=0)
        i2_set_space.grid(row=0, column=1)
        i2_reset.grid(row = 0, column=2)
        #==================END INKJET 2=======================
        
        i1.grid(row=0, column=1, sticky="nsew")
        i2.grid(row=0, column=2, sticky="nsew")

        # conveyor
        conveyor_frame = Frame(manual_container,bg="#5b9bd5", highlightbackground="black",highlightthickness=1)
        conveyor_frame.grid(row=1, sticky='s',pady=50)

        #=============Speed Frame
        conveyor_speed_frame = LabelFrame(conveyor_frame, text=' SPEED ',font=(FONT, 20, 'bold'),padx = 10, fg="white", bg="#5b9bd5", bd = 4)
        conveyor_speed_frame.grid(row=1, column=0, pady=(0,10), padx=30)
        
        conveyor_speed_frame_up = Frame(conveyor_speed_frame, bg="#5b9bd5")
        conveyor_speed_frame_up.grid(row=0)

        conveyor_speed_frame_down = Frame(conveyor_speed_frame, bg="#5b9bd5")
        conveyor_speed_frame_down.grid(row=1, column=0, sticky='w', pady=(0,10))

        # conveyor_adjust = Label(conveyor_speed_frame_down, text="Speed Offset", font=(FONT,15), bg="#5b9bd5")
        # conveyor_adjust.grid(row=0, column=0, padx=(0,20))
        # c1_speed_up = Button(conveyor_speed_frame_down, image = img_speed_up, width=30,height=30)
        # c1_speed_up.grid(row=0,column=1)
        # c1_speed_down = Button(conveyor_speed_frame_down, image = img_speed_down, width=30,height=30)
        # c1_speed_down.grid(row=0,column=2)

        # c2_speed_up = Button(conveyor_speed_frame_down, image = img_speed_up, width=30,height=30)
        # c2_speed_up.grid(row=0,column=3,padx=(205,0))
        # c2_speed_down = Button(conveyor_speed_frame_down, image = img_speed_down, width=30,height=30)
        # c2_speed_down.grid(row=0,column=4)

        # c3_speed_up = Button(conveyor_speed_frame_down, image = img_speed_up, width=30,height=30)
        # c3_speed_up.grid(row=0,column=5,padx=(205,0))
        # c3_speed_down = Button(conveyor_speed_frame_down, image = img_speed_down, width=30,height=30)
        # c3_speed_down.grid(row=0,column=6)

        c1 = Label(conveyor_speed_frame_up, text='Conveyor 1:', bg="#5b9bd5", font=(FONT, 15), width=9)
        c1_box_text = StringVar()
        c1_box = Entry(conveyor_speed_frame_up, textvariable=c1_box_text, width=8, font=(FONT, 15))
        c1_box.bind("<Button-1>", call_keyboard)
        c2_unit = Label(conveyor_speed_frame_up, text='Hz.', bg="#5b9bd5", font=(FONT, 15))
        c2_unit.grid(row=0, column=3, padx=5,pady=10)
        c1_box.grid(row=0, column=2)
        c1.grid(row=0, column=1, padx=10)
        lang_change_controls.append(c1)

        c2 = Label(conveyor_speed_frame_up, text='Conveyor 2:', bg="#5b9bd5", font=(FONT, 15), width=9)
        c2_box_text = StringVar()
        c2_box = Entry(conveyor_speed_frame_up, textvariable=c2_box_text, width=8, font=(FONT, 15))
        c2_box.bind("<Button-1>", call_keyboard)
        c2_unit = Label(conveyor_speed_frame_up, text='Hz.', bg="#5b9bd5", font=(FONT, 15))
        c2_unit.grid(row=0,column = 6, padx=5)
        c2_box.grid(row=0, column=5)
        c2.grid(row=0, column=4, padx=10)
        lang_change_controls.append(c2)

        c3 = Label(conveyor_speed_frame_up, text='Conveyor 3:', bg="#5b9bd5", font=(FONT, 15), width=9)
        c3_box_text = StringVar()
        c3_unit = Label(conveyor_speed_frame_up, text='Hz.', bg="#5b9bd5", font=(FONT, 15))
        c3_box = Entry(conveyor_speed_frame_up, textvariable=c3_box_text, width=8, font=(FONT, 15))
        c3_box.bind("<Button-1>", call_keyboard)
        c3_unit.grid(row=0, column=9, padx=5)
        c3_box.grid(row=0, column=8)
        c3.grid(row=0, column=7, padx=10)
        lang_change_controls.append(c3)

        #==================Conveyor header frame
        conveyor_header_frame = Frame(conveyor_frame, bg="#5b9bd5")
        conveyor_header_frame.grid(row=0, padx=0,pady=(20,0), sticky="w")
        conveyor_label_frame = Frame(conveyor_header_frame, highlightbackground="#d61a1a",highlightthickness=4)
        conveyor_label_frame.grid(row=0, padx=30)
        conveyor = Label(conveyor_label_frame, text='Conveyor',font=(FONT,15), bg="black", fg="white", padx=20, pady=4, width=7)
        conveyor.grid(row=0)

        device_check.append(i1label_frame)
        device_check.append(i2label_frame)
        device_check.append(conveyor_label_frame)

        runRefresh(master)

        conveyor_set = Button(conveyor_header_frame, text='SET', bg="#90e8a7", 
                            command= lambda s1=c1_box_text,
                            s2=c2_box_text,
                            s3=c3_box_text,
                            offset=10:
                            send_speed_plc(s1, s2, s3, offset),
                            font=(FONT, 15), padx = 10)
        conveyor_reset = Button(conveyor_header_frame, text='RESET', bg="#de4747", font=(FONT, 15), padx = 10)
        conveyor_set.grid(row=0, column=2, padx = 20)
        conveyor_reset.grid(row=0, column=3)
        lang_change_controls.append(conveyor)


# master = Tk()


class MainView(Frame):
    def __init__(self, *args, **kwargs):
        Frame.__init__(self, *args, **kwargs)
        p1 = Page1(self)
        p2 = Page2(self)

        buttonframe = Frame(self, bg="#5b9bd5")
        container = Frame(self)
        buttonframe.pack(side="top", fill="x", expand=False)
        container.pack(side="top", fill="both", expand=True)

        p1.place(in_=container, x=0, y=0, relwidth=1, relheight=1)
        p2.place(in_=container, x=0, y=0, relwidth=1, relheight=1)

        auto_button = Button(buttonframe, text="Auto", command=p1.lift, font=(FONT, 10), bg="#00ff37", width=10)
        manual_button = Button(buttonframe, text="Manual", command=p2.lift, font=(FONT, 10), bg="yellow",width=10)
        lang_change_controls.append(auto_button)
        lang_change_controls.append(manual_button)
        
        eng_button = Button(buttonframe, text='ENG', width=4, command=change_language, font=(FONT, 10))
        lang_change_controls.append(eng_button)


        auto_button.pack(side="left")
        manual_button.pack(side="left")
        eng_button.pack(side="right")
        p1.show()

if __name__ == '__main__':
    master = Tk()
    #master.option_add("*Font", 1)
    img_speed_up = PhotoImage(file = 'speed_up.png')
    img_speed_down = PhotoImage(file = 'speed_down.png')
    icon_program = PhotoImage(file = 'icon.png')
    master.iconphoto(False,icon_program)
    main = MainView(master)
    folder_path = StringVar(master)
    pad=3
    # self._geom='150x150+0+0'
    master.geometry("1024x768") #Gain RESIZE
    # master.geometry("{0}x{1}+0+0".format(
    # master.winfo_screenwidth()-pad, master.winfo_screenheight()-pad))
    master.resizable(width=False, height=False)

    main.pack(side="top", fill="both", expand=True)
    # master.wm_geometry("400x400")
    master.mainloop() 
    