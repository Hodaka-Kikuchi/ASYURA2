from ...callback_runtime import *


def _split_dat(path):
    """Header lines, column-header tokens and data lines of a SPICE dat file.

    The header is every comment line before the first data line; comment
    lines after the data (e.g. SPICE's end-of-scan summary) are not kept.
    """
    with open(path, "r", encoding="utf-8") as f:
        lines = f.readlines()
    header, data = [], []
    columns = None
    for line in lines:
        s = line.strip()
        if not s:
            continue
        if s.startswith("#"):
            if not data:
                header.append(line if line.endswith("\n") else line + "\n")
                tokens = s.split()
                if "Pt." in tokens:
                    columns = tokens
            continue
        data.append(line if line.endswith("\n") else line + "\n")
    return header, columns, data


def _merge_files(paths, out_path):
    """Concatenate the data rows of all files unchanged, under the header of
    the first file.  All files must have the same columns."""
    header, columns, rows = _split_dat(paths[0])
    for p in paths[1:]:
        _, cols, data = _split_dat(p)
        if cols != columns:
            messagebox.showerror(
                "ASYURA",
                "Cannot merge: the column headers differ.\n\n"
                f"{os.path.basename(paths[0])}:\n{' '.join(columns or [])}\n\n"
                f"{os.path.basename(p)}:\n{' '.join(cols or [])}",
            )
            return False
        rows.extend(data)
    with open(out_path, "w", encoding="utf-8") as f:
        f.writelines(header)
        f.writelines(rows)
    return True


def _ask_output(first_path, title):
    return tk.filedialog.asksaveasfilename(
        title=title,
        initialdir=os.path.dirname(first_path),  # directory of the first file
        defaultextension=".dat", filetypes=[("DAT files", "*.dat")])


def mergefile(env):
    state = env.get('state')
    if not state.get('file_paths'):
        messagebox.showinfo("ASYURA", "Please select data file(s) to merge first.")
        return
    mf_path = _ask_output(state['file_paths'][0], "save as foreground merge data")
    if not mf_path:  # dialog cancelled
        return
    _merge_files(list(state['file_paths']), mf_path)


def mergefile_sb(env):
    state = env.get('state')
    if not state.get('sbfile_paths'):
        messagebox.showinfo("ASYURA", "Please select background file(s) to merge first.")
        return
    mf_path = _ask_output(state['sbfile_paths'][0], "save as background merge data")
    if not mf_path:  # dialog cancelled
        return
    _merge_files(list(state['sbfile_paths']), mf_path)
