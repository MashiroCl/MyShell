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

def cmd_cd(path):
    if path[0]=="~":
        home = os.getenv("HOME", "")
        path = os.path.join(home, path[2:])
    if not os.path.exists(path):
        print(f"cd: {path}: No such file or directory")
        return
    os.chdir(path)

builtin_cmds = {
    "exit": lambda *_: sys.exit(0),
    "echo": lambda *args: print(" ".join(args)),
    "type": cmd_type,
    "pwd": lambda: print(os.getcwd()),
    "cd": lambda path: cmd_cd(path),

}



if __name__ == "__main__":
    main()
