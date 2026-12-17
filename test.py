from sys import argv 

# 200, 199, 198, 195, 194 -> 198 - 195 max: 200, min: 194
# 195, 194, 193, 192, 185, 182, 181 -> 192 - 185, 185 - 182 max: 195, min: 181
log = lambda message, *arg: print(f'\033[32m{message}: \033[0m', *arg)


class Interval:

    BYTE_ORDER = 'big'

    def __init__(
        self,
        big_offset: int = 0,
        small_offset: int = 0,
        *,
        size_in_bytes: int = 2
    ):

        self.big_offset = big_offset
        self.small_offset = small_offset
        self.size_in_bytes = size_in_bytes


    def __str__(self):
        return f'[ \033[32m{self.big_offset} - {self.small_offset}\033[0m ]'


    def __bytes__(self) -> bytes:
        return (
            self.big_offset.to_bytes(
                self.size_in_bytes, 
                byteorder=self.BYTE_ORDER
            ) +
            self.small_offset.to_bytes(
                self.size_in_bytes, 
                byteorder=self.BYTE_ORDER
            )
        )


    def there_is(self, number: int) -> bool:
        return self.big_offset >= number >= self.small_offset


    def is_one(self) -> bool:
        return self.big_offset == self.small_offset


    def from_bytes(self, interval: bytes) -> None:
        self.big_offset = int.from_bytes(interval[:self.size_in_bytes])
        self.small_offset = int.from_bytes(interval[self.size_in_bytes:])


    def inc(self) -> None:
        self.big_offset += 1 


    def dec(self) -> None:
        self.small_offset -= 1


class Intervals:
    def __init__(self, old_number):
        self.old_number = old_number + 1
        self.intervals: list[Interval] = []


    def __str__(self):
        if self.intervals != []:
            return ''.join(interval.__str__() for interval in self.intervals)
        else: return '[None]'


    def belongs_to(self, current_number: int) -> int | None:
        for index, interval in enumerate(self.intervals):
            if interval.there_is(current_number):
                return index
        return None


    def add(self, current_number: int):
        if (self.old_number - 1) > current_number:
            self.intervals.append(
                Interval(self.old_number - 1, current_number + 1)
            )
            self.old_number = current_number

         
        elif self.old_number <= current_number \
        and (belongs_interval_index := self.belongs_to(current_number)) is not None:

            current_interval = self.intervals[belongs_interval_index]

            if current_interval.is_one():
                self.intervals.pop(belongs_interval_index) 
            elif current_interval.small_offset == current_number:
                current_interval.small_offset += 1
            elif current_interval.big_offset == current_number:
                current_interval.big_offset -= 1
            else:
                self.intervals[position:position + 1] = [
                    Interval(
                        current_interval.big_offset,
                        current_number + 1
                    ),
                    Interval(
                        current_number - 1,
                        current_interval.small_offset
                    )
                ]



#    def add_interval(self, current_number) -> list:
#        max_position = (len(self.interval) - 1)
#        current_position = max_position
#        while current_position > 0:
#            big_offset, small_offset = current_position - 1, current_position
#
#            if (self.interval[small_offset] - 1) == current_number:
#                self.interval[small_offset] = current_number
#                break
#            elif (self.interval[big_offset] + 1) == current_number:
#                next_small_offset = big_offset - 1
#            if (self.interval[next_small_offset] - current_number) == 1:
#                self.interval[next_small_offset:small_offset] = []
#                max_position -= 2
#            else:
#                self.interval[big_offset] = current_number
#                break
#            elif self.interval[big_offset] \ 
#                >= current_number >= \
#                self.interval[small_offset]:
#                break
#            elif self.interval[big_offset] > current_number:
#                self.interval[small_offset + 1:small_offset + 1] = \
#                [current_number]*2 max_position += 2
#                break
#
#            current_position -= 2
#
#        else:
#            if current_number > self.interval[0]:
#                self.interval[0:0] = [current_number]*2 max_position += 2
#                return self.interval


#if __name__ == '__main__':
#    response = get_segments_number(
#        [int(el) for el in argv[1:]], 
#        old_number=200
#    )
#    print(response)


