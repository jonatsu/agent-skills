from seedlist.terminal import display_name


def available_names(names: tuple[str, ...]) -> tuple[str, ...]:
    """Return labels for available seeds."""
    return tuple(display_name(name) for name in names)
