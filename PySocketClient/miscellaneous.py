class Number:
    def __init__(self, num):
        self.value = num


class LangDict(dict):
    def __setitem__(self, key, value):
        # Remove any previous connections with these values
        if key in self:
            del self[key]
        if value in self:
            del self[value]
        dict.__setitem__(self, key, value)
        dict.__setitem__(self, value, key)

    def __delitem__(self, key):
        dict.__delitem__(self, self[key])
        dict.__delitem__(self, key)

    def __len__(self):
        """Returns the number of connections"""
        return dict.__len__(self) // 2

    def construct_dict(self):
        # Change lang
        self['ENG'] = 'ไทย'
        self['Auto'] = 'อัตโนมัติ'
        self['Manual'] = 'ควบคุมเอง'
        self['Pattern No: '] = 'ลำดับโปรแกรม:'
        self['Enter'] = 'ดึงข้อมูล'
        self['SEND'] = 'ส่งข้อมูล'
        self['Browse'] = 'เลือกไฟล์'
        self['TEXT'] = 'ข้อความ'
        self['TYPE'] = 'ประเภทเหล็ก'
        self['SERVO'] = 'แกนหัวอิงค์เจท'
        self['Position:'] = 'ตำแหน่ง'
        self['Post Act.:'] = 'ตำแหน่งแกน'
        self['Servo: Post Act.:'] = 'ตำแหน่งหัวพิมพ์:'
        self['Delay:'] = 'หน่วงเวลา'
        self['Trigger Delay:'] = 'หน่วงระยะทาง'
        self['Conveyor'] = 'สายพาน'
        self['SPEED'] = 'ความเร็ว'
        self['Conveyor 1:'] = 'สายพาน 1:'
        self['Conveyor 2:'] = 'สายพาน 2:'
        self['Conveyor 3:'] = 'สายพาน 3:'
        self['Size'] = 'ขนาด'
        self['Scale'] = 'สเกล'
        self['Block 1:'] = 'ช่องที่ 1:'
        self['Block 2:'] = 'ช่องที่ 2:'
        self['Block 3:'] = 'ช่องที่ 3:'
        self['Block 4:'] = 'ช่องที่ 4:'
        self['Block 5:'] = 'ช่องที่ 5:'
        self['Width'] = 'ความสูง'
        self['Height'] = 'ความกว้าง'
        self['No File Selected.'] = 'ยังไม่ได้เลือกไฟล์'
        self['PROGRAM'] = 'โปรแกรม'
        self['SWAP'] = 'สลับ'
        self['SEND'] = 'ส่ง'
        
