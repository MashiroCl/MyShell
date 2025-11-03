import sys


def main():
    # TODO: Uncomment the code below to pass the first stage
    sys.stdout.write("$ ")
    command = sys.stdin.readline().rstrip("\n")
    sys.stdout.write(f"{command}: command not found\n")
    # sys.stdout.flush()


if __name__ == "__main__":
    main()
