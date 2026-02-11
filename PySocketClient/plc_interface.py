from pyModbusTCP.client import ModbusClient
import socket
import time


def check_connection(host, port, id):
    # putting a wrong id results in true as well
    result = False
    try:
        c = ModbusClient()
        c.host(host)
        c.port(port)
        c.unit_id(id)
        c.timeout(0.1)
        result = c.open()
        return result
    except socket.gaierror:
        print("Host connection problem")
        return result


def establish_connection(host, port, id):
    c = ModbusClient()
    c.host(host)
    c.port(port)
    c.unit_id(id)
    c.open()
    c.timeout(0.1)
    # managing TCP sessions with call to c.open()/c.close()
    return c


def send_servo(conn, pos, post_act, delay, trigger, offset):
    args = [pos, post_act, delay, trigger]
    print(args)
    regs = conn.write_multiple_registers(offset, args)
    return regs


def send_speed(conn, s1, s2, s3, offset):
    args = [s1, s2, s3]
    regs = conn.write_multiple_registers(offset, args)
    return regs


if __name__ == "__main__":
    # # c.debug(True)
    print(check_connection("localhost", 5020, 2))
    conn = establish_connection("localhost", 5020, 1)
    send_data(conn, 1, 200, 50, 50, 100, 150)