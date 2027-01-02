import socket, time, random


class Interval:

    BYTE_ORDER = 'big'

    def __init__(
        self,
        big_offset: int = 0,
        small_offset: int = 0,
    ):

        self.big_offset = big_offset
        self.small_offset = small_offset


    def __str__(self):
        return f'[ \033[32m{self.big_offset} - {self.small_offset}\033[0m ]'


    def to_bytes(self, size_in_bytes: int) -> bytes:
        return (
            self.big_offset.to_bytes(
                size_in_bytes, 
                byteorder=self.BYTE_ORDER
            ) +
            self.small_offset.to_bytes(
                size_in_bytes, 
                byteorder=self.BYTE_ORDER
            )
        )


    def there_is(self, number: int) -> bool:
        return self.big_offset >= number >= self.small_offset


    def is_one(self) -> bool:
        return self.big_offset == self.small_offset


    def from_bytes(self, interval: bytes, size_in_bytes: int) -> None:
        self.big_offset = int.from_bytes(interval[:size_in_bytes])
        self.small_offset = int.from_bytes(interval[size_in_bytes:])


class Intervals:
    def __init__(self, max_number, size_in_bytes):
        self.old_number = max_number
        self.size_in_bytes = size_in_bytes
        self.intervals: list[Interval] = []


    def __str__(self):
        if self.intervals != []:
            return ''.join(interval.__str__() for interval in self.intervals)
        else: return ''


    def __bool__(self):
        if self.intervals != []: return True
        else: return False


    def to_bytes(self):
        return b''.join(
            interval.to_bytes(self.size_in_bytes) for interval in self.intervals
        )


    def from_bytes(self, intervals: bytes):
        for bottom_offset in range(0, len(intervals), self.size_in_bytes*2):
           top_offset = bottom_offset + self.size_in_bytes*2
           interval = Interval()
           interval.from_bytes(intervals[bottom_offset:top_offset], self.size_in_bytes)
           self.intervals.append(interval)  
            
            
    def get_segments(self) -> list[int]:
        return [
            *range(interval.big_offset, interval.small_offset - 1, -1)
            for interval in self.intervals
        ]

            
    def belongs_to(self, current_number: int) -> int | None:
        for index, interval in enumerate(self.intervals):
            if interval.there_is(current_number):
                return index
        return None


    def clear(self) -> None:
        self.intervals = []


    def extension(self, value: int = 0) -> None:
        if self.intervals != []:
            end_intervals = self.intervals[-1]
            lower_limit: int = end_intervals.small_offset - value
            if lower_limit < 0:
                lower_limit = 0
            end_intervals.small_offset = lower_limit
        else:
            lower_limit = self.old_number - value
            if lower_limit < 0:
                lower_limit = 0
            self.intervals.append(
                Interval(self.old_number, lower_limit)
            )
        self.old_number = lower_limit


    def remove(self, current_number: int):
        belongs_interval_index = self.belongs_to(current_number)
        if belongs_interval_index is not None:
            current_interval = self.intervals[belongs_interval_index]

            if current_interval.is_one():
                self.intervals.pop(belongs_interval_index) 
            elif current_interval.small_offset == current_number:
                current_interval.small_offset += 1
            elif current_interval.big_offset == current_number:
                current_interval.big_offset -= 1
            else:
                self.intervals[belongs_interval_index:
                belongs_interval_index + 1] = [
                    Interval(
                        current_interval.big_offset,
                        current_number + 1,
                    ),
                    Interval(
                        current_number - 1,
                        current_interval.small_offset,
                    )
                ]


class ManagerTLP:

    def __init__(
        self,
        address: tuple[str, int] = None,
        *,
        available_ports: tuple[int, int] = (32768, 60999),
    ):
        self.sock = socket.socket(
            socket.AF_INET,
            socket.SOCK_DGRAM
        )
        if address is None:
            port = random.randint(*available_ports) 
            address = ("127.0.0.1", port)
        self.sock.bind(address)
        self.address = address

        self.sessions = []

        self.available_ports = available_ports


    def shipment_with_comfirmation(self, address, request, failed = 100) -> bool:

        response, response_address = b'', address
        attempts = 0
        sock.sendto(request, address)
        while len(response) == 0 or response_address != address:
            try: response, response_address = sock.recvfrom(1024, socket.MSG_PEEK)
            except socket.timeout:
                sock.sendto(request, address)
                if attempts == failed: break
                attempts += 1
        else: return True

        return False


    def send(self, address: tuple[str, int], fullfilename: str, data: bytes):

        size_data = len(data)
        if size_data < (1024 * 31): all_size_segment = (1024 * 32)
        else: all_size_segment = size_data

        max_number = (size_data // all_size_segment) + 1
        max_number_bytes = max_number.to_bytes(byteorder='big')
        size_max_number = len(max_number_bytes)

        buffer = []
        size_segment = all_size_segment - size_max_number
        for start_offset in range(0, size_data, size_segment):
            end_offset = start_offset + size_segment + 1
            buffer.append(data[start_offset:end_offset])

        request = b''.join(
            fullfilename.encode('utf-8')
            max_number_bytes,
            size_max_number.to_bytes(1, byteorder='big')
        )

        if self.shipment_with_comfirmation(address, request):
            session = SessionTLP(
                self.sock,
                address,
                fullfilename,
                buffer,
                max_number,
                all_size_segment
            )
            self.sessions.append(session)
        else: raise Exception()




class SessionTLP:

    def __init__(
        self, sock: socket.socket,
        address: tuple[str, int],
        fullfilename: str,
        buffer: list[bytes],
        max_number: int,
        all_size_segment: int
    ):
        self.sock = sock
        self.address = address
        self.fullfilename
        self.buffer = buffer
        self.max_number = max_number
        self.all_size_segment = all_size_segment
    



def log(**kwargs):
    for name, value in kwargs.items():
        print(f'\033[32m{name}:\033[0m {value} ')


class TypeData:
    message: str = '.message'


def get_socket() -> socket.socket:
    '''Create socket'''
    return socket.socket(
        socket.AF_INET,
        socket.SOCK_DGRAM
    )


def accept_bar(value: int, max: int) -> None:
    '''
    Creates a progress bar in the terminal based on the current value and the maximum value.
    '''
    k = int((value/max)*100)
    bar = '[' + ('▬'*(k//5)) + (' '*((100//5)-(k//5))) + ']'
    print('\r' + bar, str(k) + '%', f'{value}/{max}', end='')
    if max == value:
        print('\r' + bar, str(k) + '%', f'{value}/{max}', end='\n')



def connect(
    sock: socket.socket,
    address: tuple,
    max_number: int,
    fullfilename: str
) -> int:

    request = b''
    copy_max_number: int = max_number

    fullfilename: bytes = fullfilename.encode('utf-8')
    max_number: bytes = max_number.to_bytes(byteorder='big')
    size_max_number: bytes = len(max_number).to_bytes(1, byteorder='big')

    request = max_number + fullfilename + size_max_number
    sock.sendto(request, address)

    response = None

    while response is None:
        try: response = sock.recv(1024, socket.MSG_PEEK)
        except socket.timeout: sock.sendto(request, address) 

    return copy_max_number


def accept(sock: socket.socket) -> (str, int, tuple, Intevals):
    
    response = b''
    while response == b'':
        try: response, address = sock.recvfrom(1024*32)
        except socket.timeout: continue

    log(connect=address)

    size_max_number: int = response[-1]
    max_number: int = int.from_bytes(
        response[:size_max_number],
        byteorder = 'big'
    )
    fullfilename: int = response[size_max_number:-1].decode('utf-8')
    intervals = Intervals(max_number, 2)
    intervals.extension(10)
    data_intervals: bytes = intervals.to_bytes()
    sock.sendto(data_intervals, address)
    
    verification_response: bytes = b''
    size_response: int = len(response)
    while verification_response == b'' or size_response == len(verification_response):
        try:
            verification_response = sock.recv(1024*32, socket.MSG_PEEK)
        except socket.timeout: sock.sendto(data_intervals, address)
    return fullfilename, max_number, address, intervals


def send_file_data(sock: socket.socket, address: tuple, data: bytes, fullfilename: str) -> int:

    sock.settimeout(0.1)

    size_data = len(data)
    size_segment = (1024*32) - 2
    max_number = (size_data // size_segment) + 1
    max_number = connect(sock, address, max_number, fullfilename)

    intervals = Intervals(max_number, 2)

    while intervals.old_number != 0 and not intervals.belongs_to(max_number):
        try:
            response = sock.recv(1024)
        except: time.sleep(0.02)
        else:
            intervals.from_bytes(response)
            for segment_number in intervals.get_segments():
                top_offset = segment_number * size_segment
                bottom_offset = top_offset - size_segment

                segment: bytes = segment_number.to_bytes(
                    2, byteorder = 'big'
                ) + data[bottom_offset:top_offset]
                sock.sendto(segment, address)
            intervals.clear()
    else: ...

        
def accept_file_data(sock: socket.socket) -> tuple[str, bytes]:

    sock.settimeout(0.2)

    fullfilename, max_number, address, intervals = accept(sock)
    count_segments = 0
    buffer: list[bytes] = [b''] * (max_number + 1)

    while intervals.old_number != 0 or intervals:
        try: response = sock.recv(1024*32)
        except socket.timeout:
            if intervals:
                sock.sendto(intervals.to_bytes(), address)
            else:
                intervals.extension(10)
                sock.sendto(intervals.to_bytes(), address)
#           log(accept = count_segments, send = intervals)
        else:
            segment_number = int.from_bytes(response[:2], byteorder = 'big')
            intervals.remove(segment_number)
            buffer[segment_number] = response[2:]
            count_segments += 1
            accept_bar(count_segments, max_number)
#    else:
#        intervals = Intervals(max_number, 2)
#        intervals.extension()
#        sock.sendto(intervals.to_bytes(), address)
#        sock.recv(1024)


    return b''.join(buffer), fullfilename
                    























