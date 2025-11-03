import sys

supported_cmds=["echo", "exit", "type"]

def main():
    command=""
    while True:
        command = input_command()
        if "exit" in command.lower():
           sys.exit(0)
        execute_cmd(command)
    # sys.stdout.flush()

def input_command():
    sys.stdout.write("$ ")
    command = sys.stdin.readline().rstrip("\n")
    return command
    
def execute_cmd(command):
    cmds = command.split()
    if cmds[0]=="echo":
        print(f"{command[5:]}")
    elif cmds[0]=="type":
        if cmds[1] in supported_cmds:
            print(f"{cmds[1]} is a shell builtin")
        else:
            sys.stdout.write(f"{command[5:]}: command not found\n")
    else:
        sys.stdout.write(f"{command}: command not found\n")


if __name__ == "__main__":
    main()
