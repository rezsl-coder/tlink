

def log(**kwargs) -> None:
    greencolor = '\033[32m'
    endcolor = '\033[0m'
    print(*(f'{greencolor}{name}{endcolor} = {value}' for name, value in kwargs.items()))


x = 10
y = 20
log(x=x, y=y)
