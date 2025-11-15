import sys
import json
import os

CONFIG_FILE = "electron_configs.json"

def load_configs(filepath):
    """
    Load ground state electron configurations from a JSON file.

    Args:
    - filepath (str): Path to the JSON file containing electron configurations.

    Returns:
    - dict: A dictionary of electron configurations.

    Raises:
    - FileNotFoundError: If the JSON file is not found.
    - ValueError: If the JSON file is invalid.
    """
    try:
        with open(filepath, "r") as f:
            return json.load(f)
    except FileNotFoundError:
        raise FileNotFoundError(f"Configuration file '{filepath}' not found.")
    except json.JSONDecodeError as e:
        raise ValueError(f"Configuration file '{filepath}' contains invalid JSON: {e}")
    except PermissionError:
        raise PermissionError(f"Permission denied to read '{filepath}'.")
    except Exception as e:
        raise RuntimeError(f"Unexpected error reading '{filepath}': {e}")

def get_group(n, subshell):
    """
    Determine the grouping number of an orbital according to Slater's rules.

    Args:
    - n (int): The principal quantum number of the orbital.
    - subshell (str): The type of the orbital (s, p, d, f, etc.).

    Returns:
    - int: An integer representing the grouping number of the orbital.
    """
    if (n, subshell) == (1, 's'):
        return 1
    elif n == 2 and subshell in ['s', 'p']:
        return 2
    elif n == 3 and subshell in ['s', 'p']:
        return 3
    elif n == 3 and subshell == 'd':
        return 4
    elif n == 4 and subshell in ['s', 'p']:
        return 5
    elif n == 4 and subshell == 'd':
        return 6
    elif n == 4 and subshell == 'f':
        return 7
    elif n == 5 and subshell in ['s', 'p']:
        return 8
    elif n == 5 and subshell == 'd':
        return 9
    elif n == 5 and subshell == 'f':
        return 10
    elif n == 6 and subshell in ['s', 'p']:
        return 11
    elif n == 6 and subshell == 'd':
        return 12
    elif n == 6 and subshell == 'f':
        return 13
    elif n == 7 and subshell in ['s', 'p']:
        return 14
    elif n == 7 and subshell == 'd':
        return 15
    elif n == 7 and subshell == 'f':
        return 16
    else:
        return 99

def slaters_rules_orbital_grouping(e_config, target_n, target_subshell):
    """
    Apply Slater's rules to calculate the effective nuclear charge.

    Args:
    - e_config (list): The electron configuration of the atom.
    - target_n (int): The principal quantum number of the target orbital.
    - target_subshell (str): The type of the target orbital.

    Returns:
    - float: The effective nuclear charge.
    """
    Z = sum(e[2] for e in e_config)
    target_group = get_group(target_n, target_subshell)
    target_type = 'sp' if target_subshell in ['s', 'p'] else 'df'

    S = 0
    for n, subshell, num in e_config:
        group = get_group(n, subshell)
        is_same = (n == target_n and subshell == target_subshell)

        if target_type == 'sp':
            if is_same:
                S += 0.35 * (num - 1)
            elif group == target_group:
                S += 0.35 * num
            elif n == target_n - 1:
                S += 0.85 * num
            elif group < target_group:
                S += 1.00 * num
        else:  # target is d or f
            if is_same:
                S += 0.35 * (num - 1)
            elif group == target_group:
                S += 0.35 * num
            elif group < target_group:
                S += 1.00 * num

    Z_eff = Z - S
    return Z_eff

def validate_orbital_exists(name, config, n, subshell):
    """
    Validate if the specified orbital exists in the given atom's electron configuration.

    Args:
    - name (str): The name of the atom.
    - config (list): The electron configuration of the atom.
    - n (int): The principal quantum number of the orbital.
    - subshell (str): The type of the orbital.

    Raises:
    - ValueError: If the orbital does not exist.
    """
    if not any(level == n and shell == subshell for (level, shell, _) in config):
        # Provide helpful information about available orbitals
        available = [f"{level}{shell}" for level, shell, _ in config]
        raise ValueError(
            f"Orbital {n}{subshell} not found in configuration for {name.capitalize()}.\n"
            f"Available orbitals: {', '.join(available)}"
        )

def parse_args(argv):
    """
    Parse and format command-line arguments.

    Args:
    - argv (list): A list of command-line arguments.

    Returns:
    - str: A string containing the element name.
    - int: An integer containing the shell number.
    - str: A string containing the orbital type.

    Raises:
    - ValueError: If the arguments are not provided correctly.
    """
    if len(argv) != 3:
        raise ValueError(
            "Invalid number of arguments.\n"
            "Usage: python program.py <element_name> <N> <L>\n"
            "Example: python program.py carbon 2 p"
        )
    
    element_name = argv[0].lower()
    
    try:
        N = int(argv[1])
    except ValueError:
        raise ValueError(
            f"Invalid principal quantum number: '{argv[1]}' is not an integer.\n"
            "N must be a positive integer (1, 2, 3, ...)"
        )
    
    if N <= 0:
        raise ValueError(
            f"Invalid principal quantum number: {N}\n"
            "N must be a positive integer (1, 2, 3, ...)"
        )
    
    if N > 7:
        raise ValueError(
            f"Principal quantum number {N} is too large.\n"
            "This program supports N values from 1 to 7."
        )
    
    L = argv[2].lower()
    valid_subshells = ['s', 'p', 'd', 'f']
    if L not in valid_subshells:
        raise ValueError(
            f"Invalid subshell: '{L}'\n"
            f"Valid subshells are: {', '.join(valid_subshells)}"
        )
    
    return element_name, N, L

def print_usage():
    """Print usage information for the program."""
    print("=" * 60)
    print("Slater's Rules - Effective Nuclear Charge Calculator")
    print("=" * 60)
    print("\nUsage: python program.py <element_name> <N> <L>")
    print("\nParameters:")
    print("  element_name : Name of the element (e.g., 'carbon', 'iron')")
    print("  N           : Principal quantum number (1, 2, 3, ...)")
    print("  L           : Orbital type (s, p, d, or f)")
    print("\nExamples:")
    print("  python program.py carbon 2 p")
    print("  python program.py iron 3 d")
    print("  python program.py sodium 3 s")
    print("=" * 60)

def main():
    """Main function with comprehensive error handling."""
    try:
        # Check if help is requested
        if len(sys.argv) > 1 and sys.argv[1] in ['-h', '--help', 'help']:
            print_usage()
            sys.exit(0)
        
        # Parse command line arguments
        try:
            element_name, N, L = parse_args(sys.argv[1:])
        except ValueError as e:
            print(f"\nError: {e}\n", file=sys.stderr)
            print("Run 'python program.py --help' for usage information.", file=sys.stderr)
            sys.exit(1)
        
        # Load configuration file
        try:
            configs = load_configs(CONFIG_FILE)
        except FileNotFoundError as e:
            print(f"\nError: {e}", file=sys.stderr)
            print(f"Please ensure '{CONFIG_FILE}' exists in the current directory.", file=sys.stderr)
            sys.exit(1)
        except (ValueError, PermissionError, RuntimeError) as e:
            print(f"\nError: {e}", file=sys.stderr)
            sys.exit(1)
        
        # Check if element exists in configuration
        if element_name not in configs:
            available_elements = sorted(configs.keys())
            print(f"\nError: Element '{element_name}' not found in configuration.", file=sys.stderr)
            print(f"Available elements include: {', '.join(available_elements[:10])}", file=sys.stderr)
            if len(available_elements) > 10:
                print(f"... and {len(available_elements) - 10} more.", file=sys.stderr)
            sys.exit(1)
        
        conf = configs[element_name]
        
        # Validate configuration structure
        try:
            if not isinstance(conf, list):
                raise ValueError(f"Invalid configuration format for {element_name}")
            for orbital in conf:
                if not ((isinstance(orbital, list) or isinstance(orbital, tuple)) and len(orbital) == 3):
                    raise ValueError(f"Invalid orbital format in configuration for {element_name}")
        except ValueError as e:
            print(f"\nError: {e}", file=sys.stderr)
            print("The configuration file may be corrupted.", file=sys.stderr)
            sys.exit(1)
        
        # Check if the orbital exists
        try:
            validate_orbital_exists(element_name, conf, N, L)
        except ValueError as e:
            print(f"\nError: {e}", file=sys.stderr)
            sys.exit(1)
        
        # Calculate effective nuclear charge
        try:
            zeff = slaters_rules_orbital_grouping(conf, N, L)
        except Exception as e:
            print(f"\nError calculating effective nuclear charge: {e}", file=sys.stderr)
            sys.exit(1)
        
        # Print result
        print(f"\nEffective nuclear charge for {N}{L} electron in {element_name.capitalize()}: {zeff:.2f}")
        
    except KeyboardInterrupt:
        print("\n\nCalculation interrupted by user.", file=sys.stderr)
        sys.exit(130)
    except Exception as e:
        print(f"\nUnexpected error: {e}", file=sys.stderr)
        print("Please report this issue with the full error details.", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()