import sys


def main():
    # TODO: Uncomment the code below to pass the first stage
    while True:
        input_command()
    # sys.stdout.flush()

def input_command():
    sys.stdout.write("$ ")
    command = sys.stdin.readline().rstrip("\n")
    sys.stdout.write(f"{command}: command not found\n")
 

if __name__ == "__main__":
    main()
