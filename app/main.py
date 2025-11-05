import sys
import os
import shutil
import subprocess

# cmds_builtin=["echo", "exit", "type"]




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
    if cmds[0] in builtin_cmds.keys():
        builtin_cmds[cmds[0]](*cmds[1:])
    else: 
        exe = search_executable(cmds[0])
        if not exe:
            sys.stdout.write(f"{command}: command not found\n")
        else:
            subprocess.run(cmds)
                
def search_executable(cmd)->str|None:
    dirs = os.getenv("PATH", "").split(os.pathsep)
    for dir in dirs:
        p = os.path.join(dir, cmd)
        if shutil.which(p):
            return p
    return None


def cmd_type(cmd):
    if cmd in builtin_cmds.keys():
        print(f"{cmd} is a shell builtin")
        return
    else:
        exe = search_executable(cmd)
        if exe:
            print(f"{cmd} is {exe}")
            return
    sys.stdout.write(f"{cmd}: not found\n")   


builtin_cmds = {
    "exit": lambda exit_code: sys.exit(exit_code),
    "echo": lambda *args: print(" ".join(args)),
    "type": cmd_type,
    "pwd": lambda: print(os.getcwd())
}



if __name__ == "__main__":
    main()
