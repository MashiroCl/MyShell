import sys
import os
import re
import shutil
import subprocess
import shlex
import readline
import selectors

class Command:
    def __init__(self, command:str):
        self.str_cmd = command
        cmds = shlex.split(command)
        self.cmd = cmds[0]
        self.redirect_type , self.redirect_target = self._load_redirect(cmds)
        self.options = self._load_options(cmds)

    def _load_redirect(self, cmds):
        redirect_type, redirect_target = None, None
        redirect_pattern = re.compile(r'^(?:\d)?(?:>>?|<)$')
        for i, token in enumerate(cmds):
            if redirect_pattern.match(token):
                redirect_type, redirect_target = token, cmds[i+1:]
                break
        return redirect_type, redirect_target

    def _load_options(self, cmds):
        options = []
        if len(cmds)>1:
            if self.redirect_type:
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
            if raw_input:
                command = Command(raw_input)
            execute_cmd(command)
        except KeyboardInterrupt as e:
            exit(0)


def input_command():
    command = input("$ ")
    return command
    
def execute_cmd(command:Command):
    output = None
    if command.cmd in builtin_cmds.keys():
        output = builtin_cmds[command.cmd](*command.options)
        if command.redirect_type:
            redirect(output, command, *command.redirect_target)
        elif output:
            print(output, end="")
    else: 
        exe = search_executable(command.cmd)
        if not exe:
            sys.stdout.write(f"{command.cmd}: command not found\n")
        else:
            try:
                p = subprocess.Popen(command.str_cmd, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, bufsize=0) 
                returncode = p.poll()
                while returncode is None:
                    stdout_line = p.stdout.readline()
                    returncode = p.poll()
                    if stdout_line:
                        print(stdout_line, end="")
                    else:
                        stderr_line = p.stderr.readline()
                        if stderr_line:
                            print(stderr_line, end="")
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


def handle_echo(*args):
    res = ""
    if args: 
        if  args[0]=="-e":
            return bytes(" ".join(args[1:])+"\n", "utf-8").decode("unicode_escape")
        elif args[0]=="-n": 
            return " ".join(args[1:]) 
        else:
            return " ".join(args)+"\n"

    return lambda *args: bytes(" ".join(args[1:]), "utf-8").decode("unicode_escape") if args and args[0]=="-e" else " ".join(args),

    
builtin_cmds = {
    "exit": lambda *_: sys.exit(0),
    "echo": handle_echo,
    "type": cmd_type,
    "pwd": lambda: os.getcwd(),
    "cd": lambda path: cmd_cd(path),
}



if __name__ == "__main__":
    main()
