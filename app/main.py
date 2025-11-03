import sys
import os
import shutil

cmds_builtin=["echo", "exit", "type"]

def main():
    command=""
    while True:
        command = input_command()
        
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
        cmd_type(cmds=cmds)
    elif cmds[0]=="exit":
           sys.exit(0)
    else:
        sys.stdout.write(f"{command}: command not found\n")


def cmd_type(cmds):
    if cmds[1] in cmds_builtin:
        print(f"{cmds[1]} is a shell builtin")
        return
    else:
        dirs = os.getenv("PATH", "").split(os.pathsep)
        for dir in dirs:
            p = os.path.join(dir, cmds[1])
            if shutil.which(p):
                print(f"{cmds[1]} is {p}")
                return
    sys.stdout.write(f"{cmds[1]}: not found\n")   

if __name__ == "__main__":
    main()
