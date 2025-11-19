import sys
import os
import re
import shutil
import subprocess
import shlex
import readline

HISTORY_CACHE = []
HISTFILE = os.getenv("HISTFILE")
if HISTFILE:
    with open(HISTFILE,"r") as f:
        HISTORY_CACHE = f.readlines()+HISTORY_CACHE

class Command:
    def __init__(self, command:str):
        self.str_cmd = command
        cmds = shlex.split(command)
        self.cmds = cmds
        self.cmd = cmds[0]
        self.redirect_type , self.redirect_target = self._load_redirect(cmds)
        self.pipe_index = self._load_pipe(cmds) 
        self.options = self._load_options(cmds)

    def _load_redirect(self, cmds):
        redirect_type, redirect_target = None, None
        redirect_pattern = re.compile(r'^(?:\d)?(?:>>?|<)$')
        for i, token in enumerate(cmds):
            if redirect_pattern.match(token):
                redirect_type, redirect_target = token, cmds[i+1:]
                break
        return redirect_type, redirect_target
        
    def _load_pipe(self, cmds):
        pipe_pattern = re.compile(r'^\|$')
        for i, token in enumerate(cmds):
            if pipe_pattern.match(token):
                return i
        return -1

    def _load_options(self, cmds):
        options = []
        if len(cmds)>1:
            if self.pipe_index!=-1:
                options = cmds[1:self.pipe_index]
            elif self.redirect_type:
                options = cmds[1:-2] 
            else:
                options = cmds[1:]
        return options


def get_exes_starting_with(prefix:str):
    found = set()
    for p in get_path_dirs():
        if not p:
            continue
        try:
            for name in os.listdir(p):
                if not name.startswith(prefix):
                    continue
                full = os.path.join(p, name)
                if os.path.isfile(full) and os.access(full, os.X_OK):
                    found.add(name)
        except FileNotFoundError:
            continue
        except PermissionError:
            continue
    return sorted(found)

# Auto Completion
def completer(text:str, state:int) -> str| None:
    # built-in
    candidates = [cmd+" " for cmd in builtin_cmds if cmd.startswith(text)]
    if candidates:
        return candidates[state] if state < len(candidates) else None

    # exes
    exes  = [name for name in get_exes_starting_with(text)]
    if len(exes)==1:
        exes = [exes[0]+" "]
    return exes[state] if state < len(exes) else None


def main():
    # Set Tab auto completion
    readline.set_completer(completer)
    readline.parse_and_bind("tab: complete")

    # load command
    while True:
        try:
            raw_input = input_command()
            write_to_history_cache(raw_input)
            if raw_input:
                command = Command(raw_input)
            execute_cmd(command, None)
        except KeyboardInterrupt as e:
            exit(0)


def input_command():
    command = input("$ ")
    return command
    

def execute_cmd(command:Command, previous_proc_output:str):
    output = None
    if command.cmd in builtin_cmds.keys():
        output = builtin_cmds[command.cmd](*command.options)
        if command.pipe_index!=-1:
            execute_cmd(Command(" ".join(command.cmds[command.pipe_index+1:])), output)
        elif command.redirect_type:
            redirect(output, command, *command.redirect_target)
        elif output:
            print(output, end="")
    else: 
        execute_3rd_cmd(command, previous_proc_output)


def execute_3rd_cmd(command: Command, previous_proc_output: str):
    exe = search_executable(command.cmd)
    if not exe:
        sys.stdout.write(f"{command.cmd}: command not found\n")
    else:
        try:
            stdin_stream = None
            if previous_proc_output:
                r, w = os.pipe()
                os.write(w, previous_proc_output.encode())
                os.close(w)
                stdin_stream = os.fdopen(r, "r")

            p = subprocess.Popen(
                command.str_cmd, 
                shell=True, 
                stdin=stdin_stream, 
                stdout=subprocess.PIPE, 
                stderr=subprocess.STDOUT, 
                text=True
            )

            if p.stdout:
                for line in p.stdout:
                    print(line, end="")
            
            p.wait() 

        except FileNotFoundError as e:
            cmd_err = e.filename.split()
            print(f"{cmd_err[0]}: {' '.join(cmd_err[1:])}: {e.strerror}")



def get_path_dirs()->list[str]:
    dirs = os.getenv("PATH", "").split(os.pathsep)
    return dirs

def search_executable(exe)->str|None:
    dirs = get_path_dirs()
    for dir in dirs:
        p = os.path.join(dir, exe)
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

def cmd_history(arg=None):
    if arg == "-r":
        pass
    elif arg.isdigit():
        n = int(n)
    with open("./history", "r") as f:
        lines = f.readlines()
    n = min(n, len(lines))
    data = lines[len(lines)-n:]
    for i in range(n):
        print(f"    {i+len(lines)-n+1} {data[i]}", end="")

def cmd_history_cache(*args):
    global HISTORY_CACHE
    start_index = 0
    if len(args)==0:
        data = HISTORY_CACHE
        for i in range(len(data)):
            print(f"    {i+start_index+1} {data[i]}", end="")
    elif args[0].isdigit():
        n = int(args[0])
        lines = HISTORY_CACHE
        n = min(n, len(lines))
        data = lines[len(lines)-n:]
        start_index = len(lines)-n
        for i in range(len(data)):
            print(f"    {i+start_index+1} {data[i]}", end="")
    elif args[0]=="-r":
        with open(args[1], "r") as f:
            lines = f.readlines()
        HISTORY_CACHE+=lines
        data = HISTORY_CACHE
    elif args[0]=="-w":
        with open(args[1],"w") as f:
            f.writelines(HISTORY_CACHE)
    elif args[0]=="-a":
        with open(args[1],"a") as f:
            f.writelines(HISTORY_CACHE)
            HISTORY_CACHE=[]
 
    
def write_to_history_file(s: str):
    with open("./history", "a") as f:
        if s.endswith("\n"):
            f.write(s)
        else:
            f.write(s+"\n")

def write_to_history_cache(s: str):
    if s.endswith("\n"):
        HISTORY_CACHE.append(s)
    else:
        HISTORY_CACHE.append(s+"\n")


def redirect(content, command, des_path):
    output = content
    if "2" in command.redirect_type:
        print(output, end="")
        output=""
    if ">>" in command.redirect_type:
        with open(des_path,"a") as f:
                if output:
                    f.write(output)
    else:
        with open(des_path,"w") as f:
                if output:
                    f.write(output)


def cmd_echo(*args):
    if args: 
        if  args[0]=="-e":
            return bytes(" ".join(args[1:])+"\n", "utf-8").decode("unicode_escape")
        elif args[0]=="-n": 
            return " ".join(args[1:]) 
        else:
            return " ".join(args)+"\n"

    return ""

def cmd_exit(*_):
    if HISTFILE:
        with open(HISTFILE, "w") as f:
            f.writelines(HISTORY_CACHE)
    sys.exit(0)
    
builtin_cmds = {
    "exit": cmd_exit,
    "echo": cmd_echo,
    "type": cmd_type,
    "pwd": lambda: os.getcwd()+"\n",
    "cd": lambda path: cmd_cd(path),
    "history": cmd_history_cache,
}



if __name__ == "__main__":
    main()
