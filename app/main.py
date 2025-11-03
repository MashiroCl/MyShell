import sys


def main():
    command=""
    while True:
        command = input_command()
        if command.strip()=="exit":
           # sys.stdout.write(f"0") 
           return 0 
        execute_cmd(command)
    # sys.stdout.flush()

def input_command():
    sys.stdout.write("$ ")
    command = sys.stdin.readline().rstrip("\n")
    return command
    
def execute_cmd(command):
    sys.stdout.write(f"{command}: command not found\n")

if __name__ == "__main__":
    main()
