# Atom Visualiser with Slater's Rules

Interactive visualisation of atomic structure and effective nuclear charge using Slater's rules.

This repo contains:

- A **Pygame GUI** to visualise atoms, electrons in shells/subshells, and effective nuclear charge (Zeff) for individual electrons.
- A **command-line tool** to compute Zeff directly from Slater's rules.

---

## Requirements

- Python 3.8+
- [Pygame](https://www.pygame.org/) for the GUI (although the Slaters Rules program can run without!)

Install Pygame with:

```bash
pip install pygame
```

---

## Running the Atom Visualiser (GUI)

From a terminal in the project directory:

```bash
python atom_visualiser.py
```

## Usage

- **Element selection panel (left side)**  
  - Scrollable list of elements.
  - A search box `"Search element..."` at the top:
    - Start typing the element name (e.g. `iron`, `carbon`).
    - Or search by number (e.g. `65` will bring up `terbium`)
    - The list filters as you type.

- **Atom view (centre)**  
  - Nucleus drawn at the centre with atomic number **Z** inside.
  - Concentric circles representing shells (`n = 1, 2, 3, ...`).
  - Coloured electrons:
    - `s` orbitals - blue
    - `p` orbitals - green
    - `d` orbitals - orange
    - `f` orbitals - violet
  - Hover/selection glow when you point at or click items.

- **Info panel (right side)**  
  Shows contextual information depending on what you've clicked:

  1. **No element selected**  
     - Instructions for how to get started.

  2. **Element selected, nothing clicked**  
     - Name and atomic number (Z).
     - Ground-state electron configuration with superscript electron counts.
     - Prompt to click an electron or the nucleus.

  3. **Nucleus clicked**  
     - Displays *Nucleus Information*:
       - Symbol
       - Number of protons (Z)
       - Number of neutrons (mass number - Z)
       - Mass number

  4. **Electron clicked**  
     - Displays *Selected: nℓ* (e.g. `2p`).
     - Calculates **effective nuclear charge, Zeff**, for that orbital using
       `slaters_rules_orbital_grouping` from `slaters_rules.py`.
     - Shows:
       - `Zeff`
       - Shielding constant `σ = Z - Zeff`
       - A short hint encouraging you to click around and compare.

- **Legend (bottom-right)**  
  - Shows which colours correspond to which orbital type.

### Controls

- **Mouse**  
  - Click on an element name to build its atom.
  - Click on the nucleus to see nuclear data.
  - Click on an electron to see Zeff and shielding.
  - Use mouse wheel or the **▲ / ▼ scroll buttons** to scroll the element list.

- **Keyboard**  
  - Type to search elements while the window is focused.
  - `Backspace` - delete characters in the search box.
  - `Esc` - quit the application.

- **Window**  
  - The app supports resizing and fullscreen.

---

## Running the Slater's Rules CLI

You can also use the underlying Zeff calculator from the command line without the GUI (for if you're really hardcore or whatever).

From the project directory:

```bash
python slaters_rules.py <element_name> <N> <L>
```

- `<element_name>` - element name in lowercase (e.g. `carbon`, `iron`, `sodium`).
- `<N>` - principal quantum number, integer 1-7.
- `<L>` - subshell, one of `s`, `p`, `d`, `f`.

Example:

```bash
python slaters_rules.py carbon 2 p
```

This will:
- Load `electron_configs.json`
- Validate that `2p` exists in carbon's configuration
- Compute Zeff using Slater's rules
- Print the result, e.g.
  ```
  Effective nuclear charge for 2p electron in Carbon: 3.25
  ```

### Help and Error Handling

- Get help:

```bash
python slaters_rules.py -h
```

No seriously... get help.

- Helpful error messages are provided if:
  - Arguments are missing or malformed.
  - The configuration file is missing or invalid.
  - The element is not present in `electron_configs.json`.
  - The requested orbital doesn't exist for that element.

---

## Data Files

### `electron_configs.json`

- Must define a dictionary mapping element names to their configurations.
- Keys must match the names used elsewhere (lowercase names used in the CLI and visualiser).

Example entry:

```json
"oxygen": [
  [1, "s", 2],
  [2, "s", 2],
  [2, "p", 4]
]
```

### `element_data.json`

- Used **only** by the visualiser in `atom_visualiser.py`.
- Each entry should include:
  - `symbol` - chemical symbol (string)
  - `mass_number` - integer mass number of the most common or most stable isotope
  - `radioactive` - boolean flag

Example:

```json
"uranium": {
  "symbol": "U",
  "mass_number": 238,
  "radioactive": true
}
```

If the file is missing or contains invalid JSON, the visualiser will warn and continue
with an empty dataset (only very limited nucleus info will be available).

---

## License

This project is provided as-is for educational and demonstrative use of
Slater's rules, Pygame graphics, and basic scientific visualisation.
Feel free to modify and extend it for your own learning or teaching.
